from langchain.chat_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from sqlalchemy.orm import Session

from app.ai.prompts import SYSTEM_PROMPT
from app.services.knowledge import get_context


def answer(db: Session, question: str, llm: BaseChatModel) -> str:
    context = get_context(db, question)

    if not context:
        return "В базе нет данной информации"

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Контекст: {context}\nВопрос человека: {question}."),
        ]
    )

    chain = prompt | llm

    return chain.invoke({"context": context, "question": question}).text
