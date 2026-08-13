from pydantic import BaseModel, Field


class CareerPlanRequest(BaseModel):
    goal: str = Field(min_length=5, max_length=2000)
    target_date: str = Field(min_length=2, max_length=50)
    priority_areas: list[str] = Field(min_length=1)
    additional_context: str | None = Field(
        default=None,
        max_length=3000,
    )