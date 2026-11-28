
from pydantic import BaseModel, Field


# Request Model
class BusinessRequest(BaseModel):

    business_problem: str = Field(
        min_length=10,
        max_length=2000
    )

    industry: str | None = None


# Response Model
class BusinessResponse(BaseModel):

    message: str
    business_problem: str
    industry: str | None
    status: str


# LLM Business Analysis Model
class BusinessAnalysis(BaseModel):

    possible_causes: list[str]
    recommendations: list[str]
    expected_outcomes: list[str]
    additional_information_needed: list[str]
