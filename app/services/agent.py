from langchain_core.language_models import BaseChatModel
from app.ai.agent import build_agent
from app.schemas.ask import AgentResponse
from langchain_core.messages import HumanMessage, ToolMessage


def agent_answer(question: str, thread_id: int, llm: BaseChatModel) -> AgentResponse:
    agent = build_agent(llm)

    result = agent.invoke(
        {"messages": [("human", question)]},
        config={"configurable": {"thread_id": str(thread_id)}},
    )

    for message in reversed(result["messages"]):
        if isinstance(message, HumanMessage):
            break

        if (
            isinstance(message, ToolMessage)
            and message.name == "create_support_ticket"
            and message.status == "success"
        ):
            ticket_id = message.artifact

            if type(ticket_id) is int and ticket_id > 0:
                return AgentResponse(
                    answer=f"Создано обращение №{ticket_id}.",
                    ticket_id=ticket_id,
                )

    return AgentResponse(answer=result["structured_response"].answer)
