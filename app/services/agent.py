from langchain_core.language_models import BaseChatModel
from app.ai.agent import build_agent


def agent_answer(question: str, llm: BaseChatModel) -> str:
    agent = build_agent(llm)

    result = agent.invoke({"messages": [("human", question)]})

    return result["messages"][-1].text
