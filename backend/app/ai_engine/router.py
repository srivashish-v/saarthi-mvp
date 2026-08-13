from app.ai_engine.base import AIProvider


class AIEngine:
    """
    Central AI interface for SAARTHI.

    Application code should communicate with this class,
    never directly with an individual AI provider.
    """

    def __init__(
        self,
        primary: AIProvider,
        fallback: AIProvider | None = None,
    ):
        self.primary = primary
        self.fallback = fallback

    def generate(self, prompt: str, **kwargs) -> str:
        try:
            return self.primary.generate(prompt, **kwargs)
        except Exception as primary_error:

            if self.fallback is None:
                raise primary_error

            try:
                return self.fallback.generate(prompt, **kwargs)
            except Exception:
                raise primary_error

    def generate_json(self, prompt: str, **kwargs) -> dict:
        try:
            return self.primary.generate_json(prompt, **kwargs)
        except Exception as primary_error:

            if self.fallback is None:
                raise primary_error

            try:
                return self.fallback.generate_json(prompt, **kwargs)
            except Exception:
                raise primary_error

    def health_check(self) -> bool:
        if self.primary.health_check():
            return True

        if self.fallback:
            return self.fallback.health_check()

        return False