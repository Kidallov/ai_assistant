from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy.orm import Session

from app.ai.prompts import SYSTEM_PROMPT
from app.services.knowledge import get_context


def answer(db: Session, question: str, llm: ChatGoogleGenerativeAI) -> str:
    context = get_context(db, question)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Контекст: {context}\nВопрос человека: {question}."),
        ]
    )

    chain = prompt | llm

    return chain.invoke({"context": context, "question": question}).text
