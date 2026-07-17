# 🤖 Jarvis AI Assistant

A production-ready personal AI assistant with multi-model support, voice interaction, desktop automation, and computer vision.

## ✨ Features
- 🎙️ Real-time voice translation preserving speaker's voice & emotion
- 🧠 Multi-model AI routing (OpenAI, Claude, Gemini, Ollama/Llama)
- 🌐 Web search for up-to-date information
- 🖥️ Desktop application control & automation
- 👁️ Screen content understanding via computer vision
- 📄 Document reading (PDF, Word, Excel, PowerPoint)
- 💾 Persistent memory (preferences, projects, conversations)
- 🔒 Privacy-first with confirmation for sensitive actions
- 🔌 Plugin system for extensibility
- 📵 Offline-first with Ollama local models

## 🏗️ Architecture

```
jarvis-ai-assistant/
├── backend/          # FastAPI Python backend
│   ├── core/         # AI model routing, memory, orchestration
│   ├── services/     # Voice, vision, document, automation services
│   ├── api/          # REST & WebSocket endpoints
│   ├── plugins/      # Plugin system
│   └── tests/        # Unit & integration tests
├── frontend/         # Flutter desktop/mobile app
│   └── lib/
│       ├── screens/
│       ├── widgets/
│       └── services/
├── docker/           # Docker & docker-compose configs
└── docs/             # Architecture & API documentation
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Flutter 3.x
- Docker & Docker Compose
- Ollama (for local models)
- PostgreSQL 15+
- Redis 7+

### 1. Clone & Setup
```bash
git clone https://github.com/swintermoon360-githun/jarvis-ai-assistant.git
cd jarvis-ai-assistant
cp .env.example .env  # Fill in your API keys
```

### 2. Start with Docker
```bash
docker-compose up -d
```

### 3. Run Backend (Dev)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 4. Run Flutter Frontend
```bash
cd frontend
flutter pub get
flutter run -d linux  # or windows/macos
```

## 🔑 Environment Variables
See `.env.example` for all required configuration.

## 📖 Documentation
See [docs/](./docs/) for full architecture and API documentation.

## 📜 License
MIT
