"""Pydantic contracts for postings, search plans, and the market brief."""

from src.schemas.job import JobPosting
from src.schemas.market_brief import MarketBrief
from src.schemas.search_plan import SearchPlan

__all__ = ["JobPosting", "MarketBrief", "SearchPlan"]
