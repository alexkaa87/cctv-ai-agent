# 🛡️ CCTV Agent AI — Automated Security Lead Generator

An intelligent conversational AI agent and asynchronous microservice designed for US-based security and CCTV installation companies. The system automates lead qualification, handles multi-turn client inquiries, and schedules **Free On-Site Assessments** using OpenAI Function Calling and FastAPI.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi)
![Aiogram](https://img.shields.io/badge/Aiogram-3.x-blue?logo=telegram)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai)

---

## 🌟 Key Features

* **Natural Business Dialogue:** Tailored for native US English sales flows (commercial & residential security setups).
* **Contextual Memory & Reasoning:** Features an in-memory session handler that tracks complex multi-turn dialogs, clarifying conflicting details (e.g., distinguishing between store and residential installations).
* **OpenAI Function Calling:** Dynamically identifies when all mandatory lead details are provided (`Name`, `Phone`, `Property Type`, `Preferred Assessment Time`) and executes structured JSON data extraction.
* **Unified Event Loop Architecture:** Runs FastAPI backend routes and `aiogram 3.x` Telegram long-polling concurrently on a single lifespan event loop.
* **Production Containerization:** Ships with an optimized `Dockerfile` ready for zero-downtime deployment on cloud platforms (Render, Railway, AWS, or VPS).

---

## 🛠 Tech Stack

* **Core Language:** Python 3.11
* **Web Framework:** FastAPI, Uvicorn
* **Bot Framework:** Aiogram 3.x
* **AI Engine:** OpenAI ChatCompletions API (gpt-4o-mini) with Native Function Calling
* **Environment Management:** python-dotenv, pydantic
* **DevOps & Infrastructure:** Docker, Git, Render.com

---

## 📁 Project Structure

.
├── main.py              # FastAPI app, Aiogram handlers & OpenAI function calling logic
├── Dockerfile           # Multi-stage Python 3.11 runtime container setup
├── requirements.txt     # Locked production dependencies
├── .env.example         # Template for environment variables
├── .gitignore           # Ignores sensitive keys, venv, and local JSON leads
└── README.md            # Technical documentation

---

## 🚀 Quick Start (Local Setup)

### 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/cctv-ai-agent.git
cd cctv-ai-agent

### 2. Set up virtual environment & install dependencies
python -m venv .venv

# On Windows:
.venv\Scripts\activate

# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt

### 3. Configure Environment Variables
Create a .env file in the project root:
BOT_TOKEN=1234567890:YOUR_TELEGRAM_BOT_TOKEN
OPENAI_API_KEY=sk-proj-YOUR_OPENAI_API_KEY

### 4. Launch the Application
python main.py

The FastAPI server will start on http://localhost:8000 while simultaneously initiating the Telegram bot polling.

---

## 🐳 Docker Deployment

Build and run the container locally:

# Build the Docker image
docker build -t cctv-ai-agent .

# Run the container with environment file
docker run -d -p 8000:8000 --env-file .env --name cctv-agent-container cctv-ai-agent

---

## ☁️ Continuous Deployment to Render.com

1. Push your repository to GitHub.
2. Log in to Render.com and create a new Web Service.
3. Link your GitHub repository (cctv-ai-agent).
4. Select Docker as the Runtime environment.
5. Add your production secrets under Environment Variables:
   * BOT_TOKEN
   * OPENAI_API_KEY
6. Click Deploy. Render will automatically build the container and maintain 24/7 uptime.

---

## 📝 License

Distributed under the MIT License. See LICENSE for more information.