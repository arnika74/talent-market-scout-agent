
from src.analysis.analyzer import prepare_job_batches
from src.analysis.analyzer import analyze_job_batch


def test_prepare_job_batches():

    sample_jobs = [
        {"title": f"Job {i}"}
        for i in range(25)
    ]

    batches = prepare_job_batches(
        sample_jobs,
        batch_size=10
    )

    print("Total jobs:", len(sample_jobs))
    print("Total batches:", len(batches))
    print("Batch sizes:", [len(batch) for batch in batches])

    assert len(batches) == 3
    assert [len(batch) for batch in batches] == [10, 10, 5]


if __name__ == "__main__":
    test_prepare_job_batches()



def test_qwen_job_analysis():

    sample_jobs = [
        {
            "title": "Data Analyst",
            "company": "ABC Technologies",
            "location": "Bangalore",
            "description": (
                "Looking for a Data Analyst with Python, "
                "SQL, Excel and Power BI experience. "
                "Candidates should have 2 years of experience."
            ),
            "salary_min": 500000,
            "salary_max": 800000,
            "skills": ["Python", "SQL", "Excel", "Power BI"]
        },
        {
            "title": "Junior Data Analyst",
            "company": "XYZ Solutions",
            "location": "Bangalore",
            "description": (
                "Requires SQL, Python, Excel and data "
                "visualization skills. Freshers can apply."
            ),
            "salary_min": None,
            "salary_max": None,
            "skills": ["SQL", "Python", "Excel"]
        }
    ]

    result = analyze_job_batch(sample_jobs)

    print("\nQWEN ANALYSIS RESULT:")
    print(result["analysis"])

    assert result["batch_size"] == 2
    assert isinstance(result["analysis"], str)
    assert len(result["analysis"]) > 0


if __name__ == "__main__":
    test_prepare_job_batches()
    test_qwen_job_analysis()
