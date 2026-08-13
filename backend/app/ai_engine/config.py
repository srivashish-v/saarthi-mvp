import os


class AIConfig:
    PRIMARY_PROVIDER = os.getenv("AI_PRIMARY_PROVIDER", "groq")
    FALLBACK_PROVIDER = os.getenv("AI_FALLBACK_PROVIDER", "openrouter")

    PRIMARY_MODEL = os.getenv("AI_PRIMARY_MODEL", "")
    FALLBACK_MODEL = os.getenv("AI_FALLBACK_MODEL", "")


settings = AIConfig()