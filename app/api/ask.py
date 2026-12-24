from typing import Annotated
from fastapi import APIRouter, Depends
from langchain_core.language_models import BaseChatModel
from sqlalchemy.orm import Session
from app.ai.llm import get_llm
from app.db.session import get_db
from app.schemas.ask import ChatRequest, ChatResponse
from app.services.agent import build_agent
from app.services.chat import answer
from app.services.agent import agent_answer

router = APIRouter()


@router.post("/ask")
def ask(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    db: Annotated[Session, Depends(get_db)],
) -> ChatResponse:
    return ChatResponse(answer=answer(db, payload.question, llm))


@router.post("/agent")
def ask_agent(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
) -> ChatResponse:
    """Ищет документы векторным поиском по запросу пользователя"""

    return ChatResponse(answer=agent_answer(payload.question, llm))
