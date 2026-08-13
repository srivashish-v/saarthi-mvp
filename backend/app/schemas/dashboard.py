from typing import Any

from pydantic import BaseModel, Field


class DashboardResponse(BaseModel):
    profile: dict[str, Any]
    resume: dict[str, Any]
    coding_assessment: dict[str, Any]
    interview: dict[str, Any]
    skelly: dict[str, Any]
    roadmap: dict[str, Any]
    next_action: dict[str, Any]
    chat: dict[str, Any]


class DashboardErrorResponse(BaseModel):
    detail: str