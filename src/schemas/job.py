"""Normalized job posting kept as evidence for the market brief."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SalaryPeriod = Literal["hour", "day", "week", "month", "year", "unknown"]


class JobPosting(BaseModel):
    """One job posting after normalization.

    Missing salary, company, description, or date is allowed. Those gaps are
    preserved as None so later analysis can report insufficient evidence
    instead of inventing values.
    """

    job_id: str | None = None
    title: str = ""
    company: str | None = None
    location: str | None = None
    description: str = ""
    date_posted: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: SalaryPeriod = "unknown"
    source_url: str | None = None
    api_source: str = "adzuna"
    # Stable key used when the API does not provide an id.
    dedupe_key: str = ""
    raw: dict = Field(default_factory=dict)
