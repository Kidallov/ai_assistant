from langchain_core.language_models import BaseChatModel
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

from app.ai.prompts import AGENT_PROMPT
from app.ai.tool import search_base

memory_saver = InMemorySaver()


def build_agent(llm: BaseChatModel):
    return create_agent(
        model=llm,
        tools=[search_base],
        system_prompt=AGENT_PROMPT,
        checkpointer=memory_saver,
    )
