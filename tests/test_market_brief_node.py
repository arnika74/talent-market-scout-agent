from pathlib import Path

from src.graph.nodes import market_brief_node


def test_market_brief_node():

    sample_state = {
        "role": "Data Analyst",
        "location": "Bangalore",
        "seniority": "Entry-level",
        "work_mode": "onsite",
        "currency": "INR",
        "unique_postings": [
            {
                "job_id": "test-1",
                "title": "Data Analyst",
                "company": "Test Company",
                "location": "Bangalore",
                "description": "SQL, Python and Excel",
                "salary_min": 300000,
                "salary_max": 500000,
                "skills": ["SQL", "Python", "Excel"]
            }
        ],
        "market_analysis": {
            "total_jobs": 1,
            "total_batches": 1,
            "successful_batches": 1,
            "batch_analyses": [
                {
                    "common_skills": ["SQL", "Python", "Excel"],
                    "status": "completed"
                }
            ]
        },
        "search_notes": [],
        "fetch_errors": [],
        "clarification_questions": [],
        "clarification_answers": {}
    }

    result = market_brief_node(sample_state)

    print("\nNODE STATUS:", result["status"])
    print("SAVED FILES:", result.get("report_file_paths"))

    assert result["status"] == "report_generated"
    assert result["market_brief"]
    assert result["market_brief_markdown"]

    paths = result["report_file_paths"]

    assert Path(paths["json_path"]).exists()
    assert Path(paths["markdown_path"]).exists()

    print("\nMARKET BRIEF NODE TEST PASSED!")


if __name__ == "__main__":
    test_market_brief_node()