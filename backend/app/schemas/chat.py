from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
    )

    context: str = Field(
        default="general",
        max_length=50,
    )


class ChatMessageResponse(BaseModel):
    message: str
    context: str
    suggestions: list[str] = []


class ChatHistoryMessage(BaseModel):
    id: UUID
    role: str
    content: str
    context: str
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    messages: list[ChatHistoryMessage]