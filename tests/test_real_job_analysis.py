
from src.graph.workflow import agent
from src.analysis.analyzer import analyze_all_jobs


def test_real_job_analysis():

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
            "thread_id": "real-analysis-test-001"
        }
    }

    print("\nFetching real Adzuna postings...")

    result = agent.invoke(
        initial_state,
        config=config
    )

    jobs = result.get("unique_postings", [])

    print("Unique jobs fetched:", len(jobs))

    assert len(jobs) > 0

    print("\nStarting Qwen analysis...")

    analysis = analyze_all_jobs(jobs[:10])

    print("\nANALYSIS SUMMARY")
    print("Total jobs:", analysis["total_jobs"])
    print("Total batches:", analysis["total_batches"])
    print("Successful batches:", analysis["successful_batches"])
    print("Analysis status:", analysis["status"])

    assert analysis["total_jobs"] == min(10, len(jobs))
    assert analysis["total_batches"] > 0
    assert analysis["successful_batches"] > 0


if __name__ == "__main__":
    test_real_job_analysis()
