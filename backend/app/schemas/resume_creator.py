from typing import Any

from pydantic import BaseModel, Field


class ResumeCreatorStartRequest(BaseModel):
    target_role: str | None = Field(default=None, max_length=255)


class ResumeCreatorMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)


class ResumeCreatorFinalizeRequest(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    template_name: str | None = Field(default="classic", max_length=100)


class ResumeCreatorResponse(BaseModel):
    session_id: str
    status: str
    assistant_message: str | None = None
    structured_data: dict[str, Any]
    missing_information: list[Any]
    readiness_score: float | None = None
    readiness_analysis: dict[str, Any] | None = None
    next_action: str
    resume_id: str | None = None
