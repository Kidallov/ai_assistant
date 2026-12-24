from langchain.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from sqlalchemy.orm import Session
from collections.abc import Iterator
from app.ai.prompts import SYSTEM_PROMPT
from app.schemas.ask import ChatResponse
from app.services.knowledge import get_context


def answer(db: Session, question: str, llm: BaseChatModel) -> ChatResponse:
    context = get_context(db, question)

    if not context:
        return ChatResponse(
            answer="В базе нет данной информации",
            source_ids=[],
            needs_human_support=True,
        )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Контекст: {context}\nВопрос человека: {question}."),
        ]
    )

    # Заставляем модель вернуть ответ по строгой схеме
    llm = llm.with_structured_output(ChatResponse)

    chain = prompt | llm

    return chain.invoke({"context": context, "question": question})


def answer_stream(
    db: Session,
    question: str,
    llm: BaseChatModel,
) -> Iterator[str]:
    context = get_context(db, question)

    if not context:
        yield ChatResponse(
            answer="В базе нет данной информации",
            source_ids=[],
            needs_human_support=True,
        ).model_dump_json()
        return

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Контекст: {context}\nВопрос человека: {question}."),
        ]
    )

    chain = prompt | llm

    for chunk in chain.stream({"context": context, "question": question}):
        if chunk.text:
            yield chunk.text
