from typing import Annotated

from pydantic import BaseModel, StringConstraints, Field

from app.ai.workflow import Category


class BaseModelRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=400),
    ]


class ChatRequest(BaseModelRequest):
    pass


class AgentRequest(BaseModelRequest):
    thread_id: int = Field(strict=True, gt=0, le=2_147_483_647)


class ChatResponse(BaseModel):
    answer: str = Field(description="Итоговый ответ пользователю на русском языке.")

    source_ids: list[int] = Field(
        description=(
            "ID фрагментов базы знаний, использованных при ответе. "
            "Пустой список, если ответ не требует базы знаний."
        )
    )

    needs_human_support: bool = Field(
        description=(
            "True, если для решения вопроса требуется помощь специалиста "
            "или пользователь явно попросил связаться с поддержкой. "
            "False, если вопрос решен или пользователь просто общается."
        )
    )


class AgentDraft(BaseModel):
    answer: str = Field(description="Ответ пользователю на русском языке.")


class AgentResponse(BaseModel):
    answer: str
    ticket_id: int | None = None


class WorkflowResponse(BaseModel):
    category: Category
    answer: str
