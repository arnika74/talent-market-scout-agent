"""Validated market brief exported as JSON and Markdown.

Confidence thresholds, applied by the analyser when it is implemented:

- High: the finding is supported by at least 15 unique postings and the
  underlying signal is consistent (for salary, one currency and one period).
- Medium: the finding is supported by 5 to 14 unique postings, or by 15 or
  more postings whose evidence is mixed.
- Low: fewer than 5 supporting postings. The finding is directional only.

Every insight carries both a confidence tag and a supporting posting count.
"""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Confidence = Literal["High", "Medium", "Low"]
HiringOutlookLabel = Literal["Favourable", "Competitive", "Hard to fill"]


class Insight(BaseModel):
    """One evidence-backed observation."""

    finding: str = Field(min_length=1)
    confidence: Confidence
    supporting_postings: int = Field(ge=0)
    evidence: str = Field(min_length=1)


class Recommendations(BaseModel):
    """Practical hiring suggestions derived from the brief."""

    suggested_job_title: str = Field(min_length=1)
    suggested_salary_band: str = Field(min_length=1)
    top_skills: list[str] = Field(default_factory=list)


class HiringOutlook(BaseModel):
    """Exactly one market classification plus a one-line reason."""

    classification: HiringOutlookLabel
    reason: str = Field(min_length=1)


class BriefRunNotes(BaseModel):
    """Trace of how this brief was produced."""

    questions_asked: list[str] = Field(default_factory=list)
    answers_received: dict[str, str] = Field(default_factory=dict)
    total_postings_fetched: int = Field(ge=0)
    unique_postings_analysed: int = Field(ge=0)
    retries: int = Field(ge=0)
    assumptions: list[str] = Field(default_factory=list)
    data_limitations: list[str] = Field(default_factory=list)


class MarketBrief(BaseModel):
    """Final structured report. Generated with Pydantic, not free-form JSON parsing."""

    summary: str = Field(min_length=1)
    insights: list[Insight] = Field(min_length=1)
    recommendations: Recommendations
    hiring_outlook: HiringOutlook
    run_notes: BriefRunNotes

    @field_validator("summary")
    @classmethod
    def summary_has_two_or_three_sentences(cls, value: str) -> str:
        sentences = [part for part in re.split(r"[.!?]+", value.strip()) if part.strip()]
        if len(sentences) < 2 or len(sentences) > 3:
            raise ValueError("summary must contain two or three sentences")
        return value.strip()
