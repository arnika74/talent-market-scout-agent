
from src.graph.state import AgentState
from src.schemas.brief import HiringRequest
from langgraph.types import interrupt
from src.tools.adzuna import adzuna_job_search
from src.analysis.analyzer import analyze_all_jobs
from src.analysis.report_generator import (
    generate_market_brief,
    market_brief_to_markdown
)
from src.analysis.report_saver import save_market_report

# -----------------------------------------
# NODE 1: INTAKE HIRING REQUEST
# -----------------------------------------

def intake_node(state: AgentState) -> dict:
    """
    Validate the hiring request and determine
    whether it contains the required information.
    """

    try:
        request = HiringRequest(
            role=state.get("role", ""),
            location=state.get("location", ""),
            seniority=state.get("seniority"),
            work_mode=state.get("work_mode"),
            currency=state.get("currency", "INR")
        )

        role = request.role.strip()
        location = request.location.strip()

        # Generic job titles need clarification.
        vague_roles = {
            "engineer",
            "developer",
            "analyst",
            "manager",
            "designer"
        }

        # Broad locations need clarification.
        broad_locations = {
            "texas",
            "california",
            "india",
            "united states",
            "usa",
            "uk"
        }

        is_clear = (
            role.lower() not in vague_roles
            and location.lower() not in broad_locations
        )

        return {
            "role": role,
            "location": location,
            "seniority": request.seniority,
            "work_mode": request.work_mode,
            "currency": request.currency,
            "request_is_clear": is_clear,
            "status": "request_validated",
            "errors": []
        }

    except Exception as error:

        return {
            "request_is_clear": False,
            "status": "invalid_request",
            "errors": [str(error)]
        }


# -----------------------------------------
# NODE 2: CLARIFICATION
# -----------------------------------------

def clarification_node(state: AgentState) -> dict:
    """
    Pause the graph, collect user answers,
    and update the hiring request.
    """

    questions = state.get("clarification_questions", [])

    # Pause execution and wait for the user's response.
    user_response = interrupt({
        "message": "Please clarify your hiring request.",
        "questions": questions,
        "role": state.get("role"),
        "location": state.get("location")
    })

    # Validate the response format.
    if not isinstance(user_response, dict):
        raise ValueError(
            "Clarification response must be a dictionary."
        )

    updated_role = str(
        user_response.get("role", state.get("role", ""))
    ).strip()

    updated_location = str(
        user_response.get("location", state.get("location", ""))
    ).strip()

    if not updated_role or not updated_location:
        raise ValueError(
            "Both role and location are required."
        )

    vague_roles = {
        "engineer",
        "developer",
        "analyst",
        "manager",
        "designer"
    }

    broad_locations = {
        "texas",
        "california",
        "india",
        "united states",
        "usa",
        "uk"
    }

    # Check whether the user's answers resolved ambiguity.
    still_unclear = (
        updated_role.lower() in vague_roles
        or updated_location.lower() in broad_locations
    )

    if still_unclear:
        raise ValueError(
            "The response is still ambiguous. "
            "Please provide a specific job title and city."
        )

    answers = {
        "role": updated_role,
        "location": updated_location
    }

    return {
        "role": updated_role,
        "location": updated_location,
        "clarification_answers": answers,
        "request_is_clear": True,
        "status": "clarification_completed"
    }



# -----------------------------------------
# NODE 3: PLAN SEARCH
# -----------------------------------------

def plan_search_node(state: AgentState) -> dict:
    """
    Prepare job title variations and search settings.
    """

    role = state["role"]

    # Basic title variations.
    title_variations = [role]

    title_mapping = {
        "data analyst": [
            "Data Analyst",
            "Business Data Analyst",
            "Junior Data Analyst",
            "Reporting Analyst"
        ],

        "software engineer": [
            "Software Engineer",
            "Software Developer",
            "Application Developer",
            "Software Development Engineer"
        ],

        "python developer": [
            "Python Developer",
            "Python Software Engineer",
            "Backend Python Developer"
        ]
    }

    mapped_titles = title_mapping.get(
        role.lower(),
        title_variations
    )

    # Remove duplicate titles.
    search_titles = list(dict.fromkeys(mapped_titles))

    search_notes = [
        f"Searching for {role} positions.",
        f"Target location: {state['location']}.",
        "Using a 30-day posting date range.",
        "Target: 50 relevant postings."
    ]

    return {
        "search_titles": search_titles,
        "date_range_days": 30,
        "target_postings": 50,
        "min_postings": 10,
        "fetch_attempts": 0,
        "search_notes": search_notes,
        "status": "search_planned"
    }



def deduplicate_jobs(jobs: list[dict]) -> list[dict]:
    """
    Remove duplicate job postings using job ID,
    URL, or a combination of title, company and location.
    """

    unique_jobs = []
    seen = set()

    for job in jobs:

        job_id = job.get("job_id")
        job_url = job.get("job_url")

        if job_id:
            key = ("id", str(job_id))

        elif job_url:
            key = ("url", job_url.strip().lower())

        else:
            key = (
                "details",
                job.get("title", "").strip().lower(),
                job.get("company", "").strip().lower(),
                job.get("location", "").strip().lower()
            )

        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    return unique_jobs



def job_search_node(state: AgentState) -> dict:
    """
    Fetch jobs and broaden the search when necessary.
    Maximum: 3 total attempts (1 initial + 2 retries).
    """

    all_jobs = list(state.get("postings", []))
    fetch_errors = list(state.get("fetch_errors", []))
    search_notes = list(state.get("search_notes", []))

    search_titles = state.get("search_titles", [])
    role = state.get("role", "")
    location = state.get("location", "")

    attempt = state.get("fetch_attempts", 0)

    if not search_titles:
        search_titles = [role]

    # First attempt: requested city and planned titles.
    if attempt == 0:
        search_location = location
        titles_to_search = search_titles
        search_notes.append(
            f"Attempt 1: Searching planned titles in {location}."
        )

    # Second attempt: broaden location to all of India.
    elif attempt == 1:
        search_location = ""
        titles_to_search = search_titles
        search_notes.append(
            "Attempt 2: Broadened location to all of India."
        )

    # Third attempt: broader role keyword across India.
    else:
        search_location = ""
        titles_to_search = [role]
        search_notes.append(
            "Attempt 3: Searching the original role across India."
        )

    for title in titles_to_search:
        try:
            result = adzuna_job_search.invoke({
                "role": title,
                "location": search_location,
                "page": 1,
                "results_per_page": 20
            })

            all_jobs.extend(result.get("jobs", []))

        except Exception as error:
            fetch_errors.append(
                f"Search failed for '{title}': {str(error)}"
            )

    unique_jobs = deduplicate_jobs(all_jobs)

    return {
        "postings": all_jobs,
        "unique_postings": unique_jobs,
        "fetch_attempts": attempt + 1,
        "fetch_errors": fetch_errors,
        "search_notes": search_notes,
        "status": "jobs_fetched"
    }

def market_analysis_node(state: AgentState) -> dict:
    """
    Analyse fetched job postings using the local Qwen model.
    """

    jobs = state.get("unique_postings", [])

    if not jobs:
        return {
            "market_analysis": {
                "status": "no_jobs_available",
                "total_jobs": 0,
                "batch_analyses": []
            },
            "analysis_batches": [],
            "status": "analysis_skipped"
        }

    analysis_result = analyze_all_jobs(jobs)

    return {
        "market_analysis": analysis_result,
        "analysis_batches": analysis_result.get("batch_analyses", []),
        "status": "analysis_completed"
    }

def market_brief_node(state: AgentState) -> dict:
    try:
        brief = generate_market_brief(state)

        markdown_report = market_brief_to_markdown(brief)

        # Save both JSON and Markdown reports
        save_result = save_market_report(
            brief.model_dump(),
            markdown_report
        )

        return {
            "market_brief": brief.model_dump(),
            "market_brief_markdown": markdown_report,
            "report_file_paths": save_result,
            "status": "report_generated"
        }

    except Exception as error:
        return {
            "market_brief": {},
            "market_brief_markdown": "",
            "report_file_paths": {},
            "status": "report_generation_failed",
            "errors": state.get("errors", []) + [str(error)]
        }

