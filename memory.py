import os
import json
import redis
from datetime import datetime

HISTORY_TTL = 60 * 60 * 24  # 24 hours
MAX_TURNS = 50


class ConversationMemory:

    def __init__(self):
        self.r = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", 6379)),
            decode_responses=True,
        )
        try:
            self.r.ping()
            print("✅ Redis connected")
        except Exception as e:
            print(f"⚠️  Redis connection failed: {e}")

    def _key(self, user_id: str) -> str:
        # Sanitize phone numbers for Redis key
        safe = user_id.replace("+", "").replace(":", "_").replace(" ", "_")
        return f"chat:{safe}"

    def get_history(self, user_id: str) -> list:
        key = self._key(user_id)
        raw = self.r.get(key)
        if not raw:
            return []
        return json.loads(raw)

    def add_message(self, user_id: str, role: str, content: str):
        key = self._key(user_id)
        history = self.get_history(user_id)
        history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })
        # Keep only last MAX_TURNS entries
        if len(history) > MAX_TURNS * 2:
            history = history[-(MAX_TURNS * 2):]
        self.r.setex(key, HISTORY_TTL, json.dumps(history))

    def get_turn_count(self, user_id: str) -> int:
        history = self.get_history(user_id)
        return len([h for h in history if h["role"] == "user"])

    def clear(self, user_id: str):
        self.r.delete(self._key(user_id))

    def get_stats(self) -> dict:
        keys = self.r.keys("chat:*")
        total_users = len(keys)
        total_turns = 0
        for key in keys:
            raw = self.r.get(key)
            if raw:
                history = json.loads(raw)
                total_turns += len([h for h in history if h["role"] == "user"])
        return {
            "active_conversations": total_users,
            "total_turns": total_turns,
        }
