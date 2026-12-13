"""Deterministic clarification questions. No model calls."""

from src.agent.nodes import build_clarification_questions
from src.agent.state import initial_state


def test_clear_data_analyst_request_has_no_questions():
    state = initial_state(
        role="Data Analyst",
        location="Bangalore",
        seniority="Mid-level",
        work_mode="On-site",
        currency="INR",
    )
    assert build_clarification_questions(state) == []


def test_engineer_in_texas_asks_discipline_place_and_seniority():
    state = initial_state(role="Engineer", location="Texas")
    questions = build_clarification_questions(state)
    assert questions == [
        "What engineering discipline are you hiring for?",
        "Do you mean the entire state of Texas or a particular city?",
        "What seniority level are you targeting?",
    ]


def test_questions_are_capped_at_three():
    state = initial_state(role="Analyst", location="India")
    questions = build_clarification_questions(state)
    assert len(questions) == 3
    assert all(isinstance(item, str) and item for item in questions)
