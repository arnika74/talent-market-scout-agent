"""Environment-backed settings.

API keys stay here. They are never copied into LangGraph state.
"""

from __future__ import annotations

import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

DEFAULT_MINIMUM_TARGET_POSTINGS = 20
DEFAULT_MAXIMUM_RETRIES = 2
DEFAULT_MAXIMUM_TOOL_CALLS = 6
DEFAULT_ANALYSIS_BATCH_SIZE = 40


class Settings(BaseModel):
    """Runtime configuration loaded from the environment."""

    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5"
    adzuna_app_id: str = ""
    adzuna_app_key: str = ""
    minimum_target_postings: int = Field(default=DEFAULT_MINIMUM_TARGET_POSTINGS, ge=1)
    maximum_search_retries: int = Field(default=DEFAULT_MAXIMUM_RETRIES, ge=0)
    maximum_tool_calls: int = Field(default=DEFAULT_MAXIMUM_TOOL_CALLS, ge=1)
    analysis_batch_size: int = Field(default=DEFAULT_ANALYSIS_BATCH_SIZE, ge=1)

    @property
    def adzuna_configured(self) -> bool:
        return bool(self.adzuna_app_id and self.adzuna_app_key)

    @property
    def llm_configured(self) -> bool:
        if self.llm_provider == "anthropic":
            return bool(self.anthropic_api_key)
        return bool(self.openai_api_key)


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    return int(raw)


def load_settings() -> Settings:
    """Load settings from the process environment and an optional .env file."""
    load_dotenv()
    provider = os.getenv("LLM_PROVIDER", "openai").strip().lower() or "openai"
    if provider not in {"openai", "anthropic"}:
        provider = "openai"
    return Settings(
        llm_provider=provider,  # type: ignore[arg-type]
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini",
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5").strip()
        or "claude-sonnet-4-5",
        adzuna_app_id=os.getenv("ADZUNA_APP_ID", "").strip(),
        adzuna_app_key=os.getenv("ADZUNA_APP_KEY", "").strip(),
        minimum_target_postings=_int_env(
            "MINIMUM_TARGET_POSTINGS", DEFAULT_MINIMUM_TARGET_POSTINGS
        ),
        maximum_search_retries=_int_env(
            "MAXIMUM_SEARCH_RETRIES", DEFAULT_MAXIMUM_RETRIES
        ),
        maximum_tool_calls=_int_env("MAXIMUM_TOOL_CALLS", DEFAULT_MAXIMUM_TOOL_CALLS),
        analysis_batch_size=_int_env(
            "ANALYSIS_BATCH_SIZE", DEFAULT_ANALYSIS_BATCH_SIZE
        ),
    )
