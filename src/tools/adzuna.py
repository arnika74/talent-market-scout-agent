
import os
import requests
from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv()

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")

BASE_URL = "https://api.adzuna.com/v1/api/jobs"


def search_jobs(
    role: str,
    location: str,
    page: int = 1,
    results_per_page: int = 20
) -> dict:
    """
    Fetch real job postings from Adzuna for India.
    """

    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        raise ValueError("Adzuna credentials are missing.")

    if not role.strip() or not location.strip():
        raise ValueError("Role and location cannot be empty.")

    if page < 1:
        raise ValueError("Page must be 1 or greater.")

    results_per_page = max(1, min(results_per_page, 50))

    url = f"{BASE_URL}/in/search/{page}"

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": role,
        "where": location,
        "results_per_page": results_per_page,
        "content-type": "application/json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        jobs = []

        for item in data.get("results", []):
            company = item.get("company") or {}
            job_location = item.get("location") or {}

            job = {
                "job_id": str(item.get("id", "")),
                "title": item.get("title", ""),
                "company": company.get("display_name", "Unknown"),
                "location": job_location.get("display_name", ""),
                "description": item.get("description", ""),
                "salary_min": item.get("salary_min"),
                "salary_max": item.get("salary_max"),
                "currency": "INR",
                "salary_period": None,
                "posted_date": item.get("created"),
                "job_url": item.get("redirect_url", ""),
                "skills": [],
                "salary_is_predicted": item.get("salary_is_predicted")
            }

            jobs.append(job)

        return {
            "total_count": data.get("count", 0),
            "returned_count": len(jobs),
            "jobs": jobs
        }

    except requests.exceptions.Timeout:
        raise RuntimeError("Adzuna API request timed out.")

    except requests.exceptions.HTTPError as error:
        raise RuntimeError(
            f"Adzuna API returned HTTP error: {error}"
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Could not connect to Adzuna: {error}"
        )

    except ValueError as error:
        raise RuntimeError(
            f"Invalid response from Adzuna: {error}"
        )


@tool
def adzuna_job_search(
    role: str,
    location: str,
    page: int = 1,
    results_per_page: int = 20
) -> dict:
    """
    Search real job postings using the Adzuna jobs API.

    Args:
        role: Job title or keyword to search for.
        location: City or location to search in.
        page: Search results page number.
        results_per_page: Number of job postings to retrieve.

    Returns:
        A dictionary containing matching job postings.
    """
    return search_jobs(
        role=role,
        location=location,
        page=page,
        results_per_page=results_per_page
    )


if __name__ == "__main__":
    results = search_jobs(
        role="Data Analyst",
        location="Bangalore",
        results_per_page=10
    )

    print("\nTOTAL MATCHING JOBS:", results["total_count"])
    print("JOBS RETURNED:", results["returned_count"])

    for index, job in enumerate(results["jobs"], start=1):
        print(f"\n--- JOB {index} ---")
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary_min"], "-", job["salary_max"])
        print("URL:", job["job_url"])
