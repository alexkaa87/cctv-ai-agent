import os
import asyncio
import logging
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
import uvicorn
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# 1. Logging & Config
logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai_client = AsyncOpenAI(api_key=OPENAI_API_KEY)

# 2. Tool Definition for Booking (US Context)
tools = [
    {
        "type": "function",
        "function": {
            "name": "save_cctv_lead",
            "description": "Saves a client request for a free on-site security assessment once key info is collected.",
            "parameters": {
                "type": "object",
                "properties": {
                    "client_name": {"type": "string", "description": "Client's full name"},
                    "phone_number": {"type": "string", "description": "US Phone number (e.g., 555-123-4567)"},
                    "property_type": {
                        "type": "string", 
                        "description": "Property type (e.g., Single Family Home, Commercial Warehouse, Retail Store, Office)"
                    },
                    "preferred_time": {"type": "string", "description": "Preferred date and time for the estimate"}
                },
                "required": ["client_name", "phone_number", "property_type", "preferred_time"]
            }
        }
    }
]

def save_lead_to_file(client_name: str, phone_number: str, property_type: str, preferred_time: str) -> str:
    lead = {
        "name": client_name,
        "phone": phone_number,
        "property": property_type,
        "time": preferred_time
    }
    with open("cctv_leads.json", "a", encoding="utf-8") as f:
        f.write(json.dumps(lead, ensure_ascii=False) + "\n")
    return f"Free Assessment booked for {client_name} ({property_type}) at {preferred_time}."

# 3. System Prompt tailored for US Sales Pipeline
SYSTEM_PROMPT = """
You are a professional sales engineer for a premium US security and CCTV installation company.

Your Goals:
1. Briefly consult the customer on security cameras (IP cameras, night vision, mobile app integration, commercial/residential setups).
2. Qualify their project (Is it for a home, office, warehouse, retail store, etc.?).
3. Guide the conversation toward booking a FREE ON-SITE ASSESSMENT & ESTIMATE.

To finalize the booking, you must collect 4 pieces of information:
- Customer's Name
- Phone Number (for technician confirmation)
- Property Type (House, Store, Warehouse, Office, etc.)
- Preferred Date & Time for the site visit

Once you have all 4 items, you MUST immediately invoke the `save_cctv_lead` function.
Maintain a polite, professional, and efficient American business tone. Keep responses concise.
"""

# 4. Telegram Handlers
@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    welcome_text = (
        "Hello! 👋 I'm your AI Security Specialist.\n\n"
        "I can help you design a surveillance system for your property and schedule "
        "a FREE on-site assessment with an experienced technician.\n\n"
        "What type of property are you looking to secure today (e.g., Home, Office, Warehouse)?"
    )
    await message.answer(welcome_text)

# Словарь для хранения истории чатов по user_id
user_histories = {}

@dp.message()
async def handle_ai_dialog(message: types.Message):
    user_id = message.from_user.id
    
    # 1. Если истории для этого юзера нет, создаем с системным промптом
    if user_id not in user_histories:
        user_histories[user_id] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
    
    # 2. Добавляем новое сообщение пользователя в историю
    user_histories[user_id].append({"role": "user", "content": message.text})
    
    # 3. Отправляем ВСЮ историю сообщений в OpenAI
    response = await ai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=user_histories[user_id],
        tools=tools,
        tool_choice="auto"
    )
    
    response_message = response.choices[0].message
    
    # 4. Проверяем вызов функции (Function Calling)
    if response_message.tool_calls:
        for tool_call in response_message.tool_calls:
            if tool_call.function.name == "save_cctv_lead":
                args = json.loads(tool_call.function.arguments)
                result_status = save_lead_to_file(
                    client_name=args["client_name"],
                    phone_number=args["phone_number"],
                    property_type=args["property_type"],
                    preferred_time=args["preferred_time"]
                )
                await message.answer(
                    f"✅ Thanks, {args['client_name']}!\n"
                    f"{result_status}\n"
                    f"Our local technician will call you at {args['phone_number']} to confirm."
                )
                # Очищаем историю после успешной записи
                user_histories[user_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
                return

    # 5. Сохраняем ответ бота в историю и отправляем пользователю
    user_histories[user_id].append({"role": "assistant", "content": response_message.content})
    await message.answer(response_message.content)
    
# 5. FastAPI Lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    polling_task = asyncio.create_task(dp.start_polling(bot))
    logging.info("CCTV US AI Agent Started!")
    yield
    polling_task.cancel()

app = FastAPI(title="CCTV AI Agent API (US)", lifespan=lifespan)

@app.get("/")
async def root():
    return {"status": "ok", "service": "US Security Systems AI Lead Generator"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)