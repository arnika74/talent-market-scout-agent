
from typing import Optional, Literal
from pydantic import BaseModel, Field, ConfigDict


# -----------------------------------------
# 1. Hiring Request Schema
# -----------------------------------------

class HiringRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    role: str = Field(
        min_length=2,
        description="Job role to recruit for"
    )

    location: str = Field(
        min_length=2,
        description="City, state or country"
    )

    seniority: Optional[str] = Field(
        default=None,
        description="Experience level"
    )

    work_mode: Optional[
        Literal["remote", "hybrid", "onsite"]
    ] = None

    currency: str = Field(
        default="INR",
        description="Preferred salary currency"
    )


# -----------------------------------------
# 2. Job Posting Schema
# -----------------------------------------

class JobPosting(BaseModel):

    model_config = ConfigDict(extra="ignore")

    job_id: str
    title: str
    company: str
    location: str

    description: str = ""

    salary_min: Optional[float] = None
    salary_max: Optional[float] = None

    salary_currency: Optional[str] = None
    salary_period: Optional[str] = None

    posted_date: Optional[str] = None
    job_url: Optional[str] = None

    skills: list[str] = Field(default_factory=list)


# -----------------------------------------
# 3. Market Insight Schema
# -----------------------------------------

class MarketInsight(BaseModel):

    finding: str

    confidence: Literal[
        "High",
        "Medium",
        "Low"
    ]

    postings_count: int = Field(ge=0)

    evidence: str

    reasoning: str


# -----------------------------------------
# 4. Recommendations Schema
# -----------------------------------------

class Recommendations(BaseModel):

    suggested_job_title: str

    salary_min: Optional[float] = None
    salary_max: Optional[float] = None

    salary_currency: str

    salary_period: str

    top_skills: list[str] = Field(
        default_factory=list
    )


# -----------------------------------------
# 5. Run Notes Schema
# -----------------------------------------

class RunNotes(BaseModel):

    questions_asked: list[str] = Field(
        default_factory=list
    )

    answers_received: dict[str, str] = Field(
        default_factory=dict
    )

    postings_analysed: int = Field(ge=0)

    assumptions: list[str] = Field(
        default_factory=list
    )

    limitations: list[str] = Field(
        default_factory=list
    )


# -----------------------------------------
# 6. Final Market Brief Schema
# -----------------------------------------

class MarketBrief(BaseModel):

    summary: str

    insights: list[MarketInsight]

    recommendations: Recommendations

    hiring_outlook: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]

    hiring_outlook_reason: str

    run_notes: RunNotes
