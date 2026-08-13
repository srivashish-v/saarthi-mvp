from pydantic import BaseModel, Field


class StartCodingAssessmentRequest(BaseModel):
    language: str = Field(
        default="python",
        min_length=1,
        max_length=50,
    )


class SubmitCodingAssessmentRequest(BaseModel):
    code: str = Field(
        min_length=1,
    )


class CodingAssessmentResponse(BaseModel):
    assessment_id: str
    status: str
    language: str
    problem_title: str
    problem_statement: str
    difficulty: str | None = None
    input_format: str | None = None
    output_format: str | None = None
    constraints: list = []
    examples: list = []


class CodingResultResponse(BaseModel):
    assessment_id: str
    status: str
    score: float | None
    evaluation: dict | None