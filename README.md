# Multi-Language WhatsApp Support Bot

AI-powered WhatsApp bot that auto-detects the user's language and responds in kind. Built with Claude (Anthropic), n8n, Redis, Twilio, and FastAPI.

## Features
- Auto language detection (15+ languages)
- Responds in the same language as the user
- Conversation memory per user via Redis (24hr TTL)
- Sentiment detection per message
- n8n visual workflow orchestration
- Twilio WhatsApp Business API

## Tech Stack
| Layer | Technology |
|-------|-----------|
| AI Model | Claude claude-opus-4-6 (Anthropic) |
| Orchestration | n8n (visual workflow) |
| Memory | Redis (conversation history) |
| Messaging | Twilio WhatsApp Business API |
| Backend | FastAPI + Python |

## n8n Workflow
```
Twilio Webhook → n8n → POST /message (FastAPI) → Claude → Redis
                 n8n ← JSON response
                 n8n → Twilio API → WhatsApp reply
```

## Setup

### Backend
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # fill in your keys
python -m uvicorn main:app --reload --port 8000
```

### Redis
Make sure Redis is running on localhost:6379

### n8n
```bash
n8n start
```
Import the workflow JSON from n8n_workflow.json

### Twilio
Set webhook URL to: `https://your-ngrok-url/webhook/twilio`
(n8n webhook endpoint)
