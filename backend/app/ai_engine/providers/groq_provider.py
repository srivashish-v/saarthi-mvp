import os
import json
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from app.ai_engine.base import AIProvider

load_dotenv()


class GroqProvider(AIProvider):

    def __init__(self, model: str | None = None):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")

        self.client = Groq(api_key=api_key)

        self.model = model or os.getenv(
            "AI_PRIMARY_MODEL",
            "llama-3.1-8b-instant",
        )

    def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        response = self.client.chat.completions.create(**kwargs)

        return response.choices[0].message.content or ""

    def generate_json(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:

        text = self.generate(
            prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        text = text.strip()

        if text.startswith("```json"):
            text = text[7:].strip()

        if text.endswith("```"):
            text = text[:-3].strip()

        return json.loads(text)

    def health_check(self) -> bool:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": "Reply with exactly: OK",
                    }
                ],
                temperature=0,
                max_tokens=5,
            )

            return bool(response.choices)

        except Exception:
            return False