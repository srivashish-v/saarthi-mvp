from typing import Any

from app.ai_engine.base import AIProvider


class MockProvider(AIProvider):

    def generate(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:

        return f"Mock response for: {prompt}"

    def generate_json(
        self,
        prompt: str,
        *,
        system_prompt: str | None = None,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:

        return {
            "provider": "mock",
            "prompt": prompt,
            "status": "success",
        }

    def health_check(self) -> bool:
        return True