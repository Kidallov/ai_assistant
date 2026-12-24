from typing import Annotated
from fastapi import APIRouter, Depends
from langchain_core.language_models import BaseChatModel
from sqlalchemy.orm import Session
from app.ai.llm import get_llm
from app.db.session import get_db
from app.schemas.ask import ChatRequest, ChatResponse, AgentRequest
from app.services.chat import answer
from app.services.agent import agent_answer

router = APIRouter()


@router.post("/ask")
def ask(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:

    response = answer(db, payload.question, llm)

    # Выполнение какого-то действия, если нужна помощь
    if response.needs_human_support:
        # print("HELP!")
        ...

    return response


@router.post("/agent")
def ask_agent(
    payload: AgentRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
) -> ChatResponse:
    """Ищет документы векторным поиском по запросу пользователя"""

    return ChatResponse(answer=agent_answer(payload.question, payload.thread_id, llm))
