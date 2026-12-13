
from src.graph.workflow import agent


def test_graph_job_search():

    initial_state = {
        "role": "Data Analyst",
        "location": "Bangalore",
        "seniority": None,
        "work_mode": None,
        "currency": "INR",
        "errors": [],
        "clarification_questions": [],
        "clarification_answers": {},
        "postings": [],
        "unique_postings": [],
        "fetch_attempts": 0,
        "fetch_errors": [],
        "analysis_batches": []
    }

    config = {
        "configurable": {
            "thread_id": "job-search-test-001"
        }
    }

    result = agent.invoke(
        initial_state,
        config=config
    )

    print("\nGRAPH STATUS:", result.get("status"))
    print("ROLE:", result.get("role"))
    print("LOCATION:", result.get("location"))
    print("TOTAL FETCHED:", len(result.get("postings", [])))
    print("UNIQUE JOBS:", len(result.get("unique_postings", [])))

    assert result.get("status") == "jobs_fetched"
    assert len(result.get("unique_postings", [])) > 0


if __name__ == "__main__":
    test_graph_job_search()
