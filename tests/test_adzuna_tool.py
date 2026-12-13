from src.tools.adzuna import adzuna_job_search


def test_adzuna_tool():
    result = adzuna_job_search.invoke({
        "role": "Data Analyst",
        "location": "Bangalore",
        "page": 1,
        "results_per_page": 5
    })

    print("\nTool execution successful!")
    print("Total matching jobs:", result["total_count"])
    print("Jobs returned:", result["returned_count"])

    assert isinstance(result, dict)
    assert "jobs" in result


if __name__ == "__main__":
    test_adzuna_tool()