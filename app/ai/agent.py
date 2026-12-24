from langchain_core.language_models import BaseChatModel
from langchain.agents.structured_output import ToolStrategy
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent

from app.ai.prompts import AGENT_PROMPT
from app.ai.tool import search_base, create_support_ticket
from app.schemas.ask import AgentDraft

memory_saver = InMemorySaver()


def build_agent(llm: BaseChatModel):
    return create_agent(
        model=llm,
        tools=[search_base, create_support_ticket],
        system_prompt=AGENT_PROMPT,
        checkpointer=memory_saver,
        response_format=ToolStrategy(AgentDraft),
    )
