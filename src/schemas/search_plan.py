"""Search plan produced before any jobs API call."""

from __future__ import annotations

from pydantic import BaseModel, Field


class SearchPlan(BaseModel):
    """What the agent will ask the jobs API to retrieve.

    Title variations must stay related to the requested role. The broadening
    strategy describes how later retries may widen the query. It is not itself
    a license to invent unrelated titles.
    """

    primary_job_title: str
    alternative_job_titles: list[str] = Field(default_factory=list)
    location: str
    country_code: str
    seniority: str = ""
    work_mode: str = ""
    date_range_days: int = Field(default=30, ge=1)
    target_postings: int = Field(default=20, ge=1)
    search_keywords: list[str] = Field(default_factory=list)
    broadening_strategy: list[str] = Field(default_factory=list)
