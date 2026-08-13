from pydantic import BaseModel, Field


class RoleSelectionRequest(BaseModel):
    target_role: str = Field(
        min_length=2,
        max_length=255
    )