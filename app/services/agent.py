from langchain_core.language_models import BaseChatModel
from app.ai.agent import build_agent


def agent_answer(question: str, thread_id: int, llm: BaseChatModel) -> str:
    agent = build_agent(llm)

    result = agent.invoke(
        {"messages": [("human", question)]},
        config={"configurable": {"thread_id": thread_id}},
    )

    return result["messages"][-1].text
