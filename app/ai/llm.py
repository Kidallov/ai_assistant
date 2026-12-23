from langchain_core.language_models import BaseChatModel
from langchain.chat_models import init_chat_model
from app.settings import settings


def get_llm() -> BaseChatModel:
    llm = init_chat_model(
        model=settings.chat_model,
        model_provider=settings.chat_model_provider,
        api_key=settings.chat_model_api_key,
        thinking_level="low",
        timeout=30,
        max_retries=1,
    )

    return llm
