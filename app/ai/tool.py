from typing import Annotated

from langchain.tools import ToolRuntime, tool
from pydantic import StringConstraints
from app.db.session import SessionLocal
from app.repositories.support_tickets import save_ticket
from app.services.knowledge import get_context

TicketDescription = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=400,
    ),
]


@tool
def search_base(question: str):
    """
    Получить контекст для вопроса из базы данных.
    """
    with SessionLocal() as db:
        context = get_context(db, question)
    return context


@tool(response_format="content_and_artifact")
def create_support_ticket(
    description: TicketDescription, runtime: ToolRuntime
) -> tuple[str, int]:
    """
    Создает тикет в службу поддержки при возникновении проблемы или запроса от пользователя.
    """
    thread_id = runtime.config.get("configurable", {}).get("thread_id")

    if thread_id is None:
        raise ValueError("Необходимо указать thread_id")

    with SessionLocal.begin() as db:
        ticket_id = save_ticket(db, int(thread_id), description)

    return "Обраение успешно создано", ticket_id
