from typing import Annotated

from pydantic import BaseModel, StringConstraints


class BaseModelRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
        ),
    ]


class ChatRequest(BaseModelRequest):
    pass


class AgentRequest(BaseModelRequest):
    thread_id: int


class ChatResponse(BaseModel):
    answer: str
