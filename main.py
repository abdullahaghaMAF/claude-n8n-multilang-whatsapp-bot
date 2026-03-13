from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

from bot import MultiLangBot
from memory import ConversationMemory

app = FastAPI(title="Multi-Language Support Bot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

bot = MultiLangBot()
memory = ConversationMemory()


class MessageInput(BaseModel):
    user_id: str          # phone number or any unique ID
    message: str
    user_name: Optional[str] = "User"


class ClearInput(BaseModel):
    user_id: str


@app.get("/")
def root():
    return {"status": "ok", "message": "Multi-Language Support Bot is running"}


@app.post("/message")
def handle_message(body: MessageInput):
    """
    Receive a message, detect language, respond in same language.
    Called by n8n after receiving the Twilio webhook.
    """
    try:
        # Load conversation history from Redis
        history = memory.get_history(body.user_id)

        # Process with Claude
        result = bot.respond(
            user_id=body.user_id,
            message=body.message,
            history=history,
            user_name=body.user_name,
        )

        # Save updated history to Redis
        memory.add_message(body.user_id, "user", body.message)
        memory.add_message(body.user_id, "assistant", result["reply"])

        return {
            "user_id": body.user_id,
            "reply": result["reply"],
            "detected_language": result["detected_language"],
            "language_code": result["language_code"],
            "sentiment": result["sentiment"],
            "turn_count": memory.get_turn_count(body.user_id),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/conversation/{user_id}")
def clear_conversation(user_id: str):
    """Clear conversation history for a user."""
    memory.clear(user_id)
    return {"message": f"Conversation cleared for {user_id}"}


@app.get("/conversation/{user_id}")
def get_conversation(user_id: str):
    """Get conversation history for a user."""
    history = memory.get_history(user_id)
    return {
        "user_id": user_id,
        "turn_count": memory.get_turn_count(user_id),
        "history": history,
    }


@app.get("/stats")
def get_stats():
    """Get bot usage stats."""
    return memory.get_stats()
