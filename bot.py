import os
import json
import anthropic

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are a helpful, friendly multilingual customer support assistant.

Your behavior:
1. ALWAYS detect the language of the user's message first
2. ALWAYS respond in the EXACT SAME language the user wrote in
3. Be warm, professional, and concise
4. If the user switches language mid-conversation, switch with them immediately
5. Handle common support topics: orders, refunds, account issues, product questions, billing

You must ALWAYS return a valid JSON response in this exact format:
{
  "reply": "Your response to the user in their language",
  "detected_language": "Full language name in English, e.g. Arabic, French, Spanish",
  "language_code": "ISO 639-1 code, e.g. ar, fr, es, en",
  "sentiment": "positive | neutral | negative"
}

Do not include anything outside the JSON. No preamble, no markdown backticks."""

SUPPORTED_LANGUAGES = [
    "English", "Arabic", "French", "Spanish", "German",
    "Italian", "Portuguese", "Dutch", "Turkish", "Hindi",
    "Chinese", "Japanese", "Korean", "Russian", "Urdu"
]


class MultiLangBot:

    def respond(self, user_id: str, message: str, history: list, user_name: str) -> dict:
        """Detect language and respond using Claude."""

        # Build messages with history (max last 10 turns for context)
        messages = []
        for turn in history[-10:]:
            messages.append({
                "role": turn["role"],
                "content": turn["content"],
            })

        # Add current user message
        messages.append({"role": "user", "content": message})

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages,
        )

        raw = response.content[0].text.strip()

        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        result = json.loads(raw)

        return {
            "reply": result.get("reply", "I'm sorry, I couldn't process that."),
            "detected_language": result.get("detected_language", "Unknown"),
            "language_code": result.get("language_code", "??"),
            "sentiment": result.get("sentiment", "neutral"),
        }
