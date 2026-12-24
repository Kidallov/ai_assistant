from typing import Annotated

from pydantic import BaseModel, StringConstraints, Field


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
    source_ids: list[int] = Field(description="ID используемых документов")
    needs_human_support: bool = Field(description="Требуется ли помощь поддержки")
