from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel

from app.ai.prompts import AGENT_PROMPT
from app.ai.tool import search_base


def build_agent(llm: BaseChatModel):
    return create_agent(
        model=llm,
        tools=[search_base],
        system_prompt=AGENT_PROMPT,
    )


def agent_answer(question: str, llm: BaseChatModel) -> str:
    agent = build_agent(llm)

    result = agent.invoke({"messages": [("human", question)]})

    return result["messages"][-1].text
