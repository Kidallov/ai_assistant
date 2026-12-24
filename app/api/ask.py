from typing import Annotated
from fastapi.sse import EventSourceResponse, ServerSentEvent
from fastapi import APIRouter, Depends
from langchain_core.language_models import BaseChatModel
from sqlalchemy.orm import Session
from app.ai.llm import get_llm
from app.ai.workflow import build_workflow
from app.db.session import get_db
from app.schemas.ask import (
    ChatRequest,
    ChatResponse,
    AgentRequest,
    AgentResponse,
    WorkflowResponse,
)
from app.services.chat import answer, answer_stream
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
) -> AgentResponse:
    """Возвращает ответ агента с учетом истории диалога"""

    return agent_answer(payload.question, payload.thread_id, llm)


@router.post("/workflow")
def ask_agent_agent(
    payload: AgentRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    db: Annotated[Session, Depends(get_db)],
):
    workflow = build_workflow(db, llm)
    print(workflow.get_graph().draw_mermaid())
    result = workflow.invoke({"question": payload.question})
    return WorkflowResponse(answer=result["answer"], category=result["category"])


@router.post("/ask/stream", response_class=EventSourceResponse)
def ask_stream(
    payload: ChatRequest,
    llm: Annotated[BaseChatModel, Depends(get_llm)],
    db: Annotated[Session, Depends(get_db)],
):
    for text in answer_stream(db, payload.question, llm):
        yield ServerSentEvent(raw_data=text)

    yield ServerSentEvent(event="done", raw_data="done")
