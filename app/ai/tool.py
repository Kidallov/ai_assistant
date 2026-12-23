from langchain_core.tools import tool
from app.db.session import SessionLocal
from app.services.knowledge import get_context


@tool
def search_base(question: str):
    """
    Получить контекст для вопроса из базы данных.
    """
    with SessionLocal() as db:
        context = get_context(db, question)
    return context
