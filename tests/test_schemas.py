
from pydantic import ValidationError

from src.schemas.brief import (
    HiringRequest,
    JobPosting,
    MarketBrief,
)


def test_hiring_request():

    request = HiringRequest(
        role="Data Analyst",
        location="Bangalore",
        seniority="2-4 years",
        currency="INR"
    )

    assert request.role == "Data Analyst"
    assert request.location == "Bangalore"

    print("Hiring request validation passed!")


def test_job_posting():

    job = JobPosting(
        job_id="JOB001",
        title="Data Analyst",
        company="ABC Technologies",
        location="Bangalore",
        salary_min=500000,
        salary_max=800000,
        salary_currency="INR",
        salary_period="yearly",
        skills=["Python", "SQL", "Excel"]
    )

    assert job.company == "ABC Technologies"

    print("Job posting validation passed!")


def test_invalid_hiring_outlook():

    try:
        MarketBrief(
            summary="Sample market summary",
            insights=[],
            recommendations={
                "suggested_job_title": "Data Analyst",
                "salary_currency": "INR",
                "salary_period": "yearly",
                "top_skills": ["Python"]
            },
            hiring_outlook="Very Easy",
            hiring_outlook_reason="Sample reason",
            run_notes={
                "postings_analysed": 0
            }
        )

        assert False, "Invalid outlook should be rejected"

    except ValidationError:
        print("Invalid hiring outlook correctly rejected!")


if __name__ == "__main__":

    test_hiring_request()

    test_job_posting()

    test_invalid_hiring_outlook()

    print("\nAll schema tests passed!")
