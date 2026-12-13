"""Graph nodes.

Clarification is implemented with a deterministic check and a real interrupt().
Search, dedupe, analysis, and export nodes are stubs. They record that fact in
run_notes and do not invent postings or statistics.
"""

from __future__ import annotations

from typing import Any

from langgraph.prebuilt import ToolNode
from langgraph.types import interrupt

from src.agent.state import TalentScoutState
from src.tools.tool_registry import get_tools

# Single-word titles that are too broad to search well.
GENERIC_ROLES = {
    "engineer",
    "engineering",
    "developer",
    "dev",
    "programmer",
    "manager",
    "analyst",
    "designer",
    "consultant",
    "specialist",
    "executive",
    "lead",
    "architect",
    "scientist",
    "researcher",
    "intern",
    "associate",
}

US_STATES = {
    "alabama",
    "alaska",
    "arizona",
    "arkansas",
    "california",
    "colorado",
    "connecticut",
    "delaware",
    "florida",
    "georgia",
    "hawaii",
    "idaho",
    "illinois",
    "indiana",
    "iowa",
    "kansas",
    "kentucky",
    "louisiana",
    "maine",
    "maryland",
    "massachusetts",
    "michigan",
    "minnesota",
    "mississippi",
    "missouri",
    "montana",
    "nebraska",
    "nevada",
    "new hampshire",
    "new jersey",
    "new mexico",
    "new york",
    "north carolina",
    "north dakota",
    "ohio",
    "oklahoma",
    "oregon",
    "pennsylvania",
    "rhode island",
    "south carolina",
    "south dakota",
    "tennessee",
    "texas",
    "utah",
    "vermont",
    "virginia",
    "washington",
    "west virginia",
    "wisconsin",
    "wyoming",
}

BROAD_PLACES = US_STATES | {
    "india",
    "usa",
    "us",
    "u.s.",
    "u.s.a.",
    "united states",
    "united states of america",
    "uk",
    "u.k.",
    "united kingdom",
    "england",
    "scotland",
    "wales",
    "canada",
    "australia",
    "europe",
    "germany",
    "france",
    "remote",
    "anywhere",
    "worldwide",
    "global",
}

_jobs_tool_node = ToolNode(get_tools())


def _clean(value: object) -> str:
    return " ".join(str(value or "").split())


def _is_generic_role(role: str) -> bool:
    return role.strip().lower() in GENERIC_ROLES


def _is_broad_location(location: str) -> bool:
    return location.strip().lower() in BROAD_PLACES


def _role_question(role: str) -> str:
    token = role.strip().lower()
    if token in {"engineer", "engineering"}:
        return "What engineering discipline are you hiring for?"
    if token == "analyst":
        return "What kind of analyst are you hiring for? For example, data, business, or financial."
    if token == "manager":
        return "What kind of manager are you hiring for?"
    if token == "designer":
        return "What design discipline are you hiring for?"
    if token == "developer":
        return "What kind of developer are you hiring for?"
    if not token:
        return "What role are you hiring for?"
    return f"What specific {token} role are you hiring for?"


def _location_question(location: str) -> str:
    cleaned = _clean(location)
    if cleaned.lower() in US_STATES:
        return f"Do you mean the entire state of {cleaned.title()} or a particular city?"
    if not cleaned:
        return "Which city or metro area should the search cover?"
    return f"Do you mean all of {cleaned}, or a particular city?"


def build_clarification_questions(state: TalentScoutState) -> list[str]:
    """Return one to three questions for gaps that would make the search vague."""
    questions: list[str] = []
    role = _clean(state.get("role"))
    location = _clean(state.get("location"))
    seniority = _clean(state.get("seniority"))
    work_mode = _clean(state.get("work_mode"))

    if not role or _is_generic_role(role):
        questions.append(_role_question(role))
    if not location or _is_broad_location(location):
        questions.append(_location_question(location))
    if not seniority:
        questions.append("What seniority level are you targeting?")
    if not work_mode and len(questions) < 3:
        questions.append("What work mode do you need: on-site, hybrid, or remote?")
    return questions[:3]


def _normalize_answers(answers: object) -> dict[str, str]:
    if isinstance(answers, dict):
        normalized: dict[str, str] = {}
        for key, value in answers.items():
            text = _clean(value)
            if text:
                normalized[str(key)] = text
        return normalized
    text = _clean(answers)
    if not text:
        return {}
    return {"raw": text}


def apply_clarification_answers(state: TalentScoutState) -> dict[str, str]:
    """Map resume answers onto hiring-request fields."""
    answers = state.get("clarification_answers") or {}
    if not isinstance(answers, dict):
        return {}

    updates: dict[str, str] = {}
    for field in ("role", "location", "seniority", "work_mode", "currency"):
        if _clean(answers.get(field)):
            updates[field] = _clean(answers[field])

    for question, answer in answers.items():
        if question in {"role", "location", "seniority", "work_mode", "currency", "raw"}:
            continue
        text = _clean(answer)
        if not text:
            continue
        lowered = question.lower()
        if any(token in lowered for token in ("discipline", "hiring for", "role", "developer", "analyst", "manager", "designer")):
            updates.setdefault("role", text)
        elif any(token in lowered for token in ("city", "location", "state", "area")):
            updates.setdefault("location", text)
        elif "seniority" in lowered:
            updates.setdefault("seniority", text)
        elif any(token in lowered for token in ("work mode", "remote", "on-site", "hybrid")):
            updates.setdefault("work_mode", text)
        elif "currency" in lowered:
            updates.setdefault("currency", text)
    if "raw" in answers and "role" not in updates and _is_generic_role(_clean(state.get("role"))):
        updates["role"] = _clean(answers["raw"])
    return updates


def _assumptions_for_gaps(state: TalentScoutState) -> tuple[dict[str, str], list[str]]:
    """Fill only the gaps we can default safely, and say so."""
    updates: dict[str, str] = {}
    assumptions: list[str] = []
    role = _clean(state.get("role"))
    location = _clean(state.get("location"))
    seniority = _clean(state.get("seniority"))
    work_mode = _clean(state.get("work_mode"))

    if not role or _is_generic_role(role):
        assumptions.append(
            f"Role '{role or 'missing'}' stayed broad because clarification did not name a discipline."
        )
    if not location or _is_broad_location(location):
        assumptions.append(
            f"Location '{location or 'missing'}' is still a wide area. The search will use it as given."
        )
    if not seniority:
        updates["seniority"] = "Mid-level"
        assumptions.append("Seniority was not provided. Assumed Mid-level.")
    if not work_mode:
        updates["work_mode"] = "Not specified"
        assumptions.append("Work mode was not provided. Left unspecified.")
    return updates, assumptions


def intake_request(state: TalentScoutState) -> dict[str, Any]:
    """Reject a request that has no role or no location."""
    role = _clean(state.get("role"))
    location = _clean(state.get("location"))
    missing = [name for name, value in (("role", role), ("location", location)) if not value]
    if missing:
        return {
            "search_status": "invalid_request",
            "run_notes": [
                "intake_request: missing " + ", ".join(missing) + ". Research stopped."
            ],
        }
    return {
        "role": role,
        "location": location,
        "seniority": _clean(state.get("seniority")),
        "work_mode": _clean(state.get("work_mode")),
        "currency": _clean(state.get("currency")),
        "search_status": "accepted",
        "run_notes": ["intake_request: hiring request accepted."],
    }


def check_request_clarity(state: TalentScoutState) -> dict[str, Any]:
    """Decide whether the request is specific enough to search.

    After one interrupt, remaining gaps become explicit assumptions. The graph
    does not interrupt again.
    """
    applied = apply_clarification_answers(state)
    merged: TalentScoutState = {**state, **applied}
    questions = build_clarification_questions(merged)
    rounds = int(state.get("clarification_rounds") or 0)

    if questions and rounds >= 1:
        defaults, assumptions = _assumptions_for_gaps(merged)
        return {
            **applied,
            **defaults,
            "clarification_required": False,
            "clarification_questions": questions,
            "assumptions": assumptions,
            "run_notes": [
                "check_request_clarity: clarification was incomplete. "
                "Continuing with explicit assumptions."
            ],
        }
    if questions:
        return {
            **applied,
            "clarification_required": True,
            "clarification_questions": questions,
            "run_notes": [
                f"check_request_clarity: {len(questions)} clarification question(s)."
            ],
        }
    return {
        **applied,
        "clarification_required": False,
        "clarification_questions": [],
        "run_notes": ["check_request_clarity: request is specific enough to search."],
    }


def clarify_with_user(state: TalentScoutState) -> dict[str, Any]:
    """Pause the graph until the same thread is resumed with Command(resume=...).

    On the first visit, interrupt() raises and nothing below it runs.
    On resume, the node starts again and interrupt() returns the user's answers.
    """
    questions = list(state.get("clarification_questions") or [])
    if not questions:
        return {
            "clarification_required": False,
            "run_notes": ["clarify_with_user: no questions to ask."],
        }

    answers = interrupt({"type": "clarification", "questions": questions})
    return {
        "clarification_answers": _normalize_answers(answers),
        "clarification_rounds": int(state.get("clarification_rounds") or 0) + 1,
        "run_notes": ["clarify_with_user: resumed with the user's answers."],
    }


def plan_search(state: TalentScoutState) -> dict[str, Any]:
    """Store a placeholder plan. LLM title variations are not implemented yet."""
    role = _clean(state.get("role"))
    location = _clean(state.get("location"))
    plan = {
        "primary_job_title": role,
        "alternative_job_titles": [],
        "location": location,
        "country_code": "",
        "seniority": _clean(state.get("seniority")),
        "work_mode": _clean(state.get("work_mode")),
        "date_range_days": 30,
        "target_postings": int(state.get("minimum_target_postings") or 20),
        "search_keywords": [role] if role else [],
        "broadening_strategy": [
            "Add closely related titles for this role.",
            "Widen location only if the first query is a city and still returns too little.",
        ],
        "status": "skeleton",
    }
    return {
        "search_plan": plan,
        "run_notes": [
            "plan_search: stored a skeleton plan. The model has not chosen title variations yet."
        ],
    }


def search_agent(state: TalentScoutState) -> dict[str, Any]:
    """Model node placeholder. It does not call the jobs tool and invents nothing."""
    return {
        "search_status": "search_skipped_skeleton",
        "run_notes": [
            "search_agent: LLM tool loop is not implemented yet. No live postings were fetched."
        ],
    }


def execute_jobs_tool(state: TalentScoutState) -> dict[str, Any]:
    """Run the tool calls from the last model message and count the round."""
    result = _jobs_tool_node.invoke(state)
    if not isinstance(result, dict):
        result = {"messages": result}
    result["tool_call_count"] = int(state.get("tool_call_count") or 0) + 1
    notes = list(result.get("run_notes") or [])
    notes.append("execute_jobs_tool: ran the requested tool calls.")
    result["run_notes"] = notes
    return result


def deduplicate_and_normalize(state: TalentScoutState) -> dict[str, Any]:
    """Copy accumulated postings forward. Real dedupe is not implemented yet."""
    postings = list(state.get("job_postings") or [])
    return {
        "unique_job_postings": postings,
        "run_notes": [
            "deduplicate_and_normalize: skeleton copy. "
            f"{len(postings)} posting(s) passed through without dedupe."
        ],
    }


def check_posting_count(state: TalentScoutState) -> dict[str, Any]:
    """Record whether the unique set is large enough to analyse."""
    count = len(state.get("unique_job_postings") or [])
    target = int(state.get("minimum_target_postings") or 20)
    retries = int(state.get("retry_count") or 0)
    maximum = int(state.get("maximum_retries") or 0)
    if count >= target:
        status = "enough_postings"
    elif retries < maximum:
        status = "needs_broadening"
    else:
        status = "retries_exhausted"
    return {
        "search_status": status,
        "run_notes": [
            f"check_posting_count: {count} unique posting(s), "
            f"retry_count={retries}, target={target}, status={status}."
        ],
    }


def broaden_search(state: TalentScoutState) -> dict[str, Any]:
    """Consume one retry. The plan is not expanded until the search stage."""
    retry_count = int(state.get("retry_count") or 0) + 1
    return {
        "retry_count": retry_count,
        "run_notes": [
            f"broaden_search: retry {retry_count} of {state.get('maximum_retries')}. "
            "The search plan was not expanded yet."
        ],
    }


def analyse_market(state: TalentScoutState) -> dict[str, Any]:
    """Analysis placeholder. It does not compute demand, pay, or skills."""
    return {
        "analysis_results": {
            "status": "not_implemented",
            "unique_postings": len(state.get("unique_job_postings") or []),
        },
        "run_notes": ["analyse_market: not implemented yet. No statistics were calculated."],
    }


def generate_market_brief(state: TalentScoutState) -> dict[str, Any]:
    """Structured-output placeholder. It does not write a brief."""
    del state
    return {
        "run_notes": [
            "generate_market_brief: not implemented yet. No market brief was generated."
        ]
    }


def validate_and_export(state: TalentScoutState) -> dict[str, Any]:
    """Export placeholder. It does not emit JSON or Markdown evidence."""
    del state
    return {
        "markdown_report": "",
        "json_report": "",
        "run_notes": [
            "validate_and_export: not implemented yet. No report was exported."
        ],
    }
