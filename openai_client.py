from openai import OpenAI

from .config import get_settings


def get_openai_client() -> OpenAI:
    settings = get_settings()
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is missing. Add it to your .env file.")
    return OpenAI(api_key=settings.openai_api_key)
