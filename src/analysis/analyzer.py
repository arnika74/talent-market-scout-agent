
import json

from main import get_llm


def prepare_job_batches(
    jobs: list[dict],
    batch_size: int = 10
) -> list[list[dict]]:
    """
    Divide job postings into smaller batches.
    """

    if batch_size < 1:
        raise ValueError("Batch size must be at least 1.")

    return [
        jobs[index:index + batch_size]
        for index in range(0, len(jobs), batch_size)
    ]


def analyze_job_batch(jobs: list[dict]) -> dict:
    """
    Analyse a batch of job postings using Qwen.
    """

    llm = get_llm()

    job_information = []

    for job in jobs:
        job_information.append({
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "location": job.get("location", ""),
            "description": job.get("description", "")[:300],
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "skills": job.get("skills", [])
        })

    job_data = json.dumps(
        job_information,
        ensure_ascii=False
    )

    prompt = f"""
You are a job market research analyst.

Analyse the following job postings:
{job_data}

Return concise JSON with these keys:
{{
    "common_titles": [],
    "top_skills": [],
    "experience_requirements": [],
    "salary_observations": [],
    "hiring_demand": "",
    "data_limitations": []
}}

Rules:
- Use only the supplied job data.
- Never invent skills, salaries or experience.
- Mention missing information.
- Keep findings short.
- Return valid JSON only.
"""

    response = llm.invoke(prompt)

    return {
        "batch_size": len(jobs),
        "analysis": response.content
    }


def analyze_all_jobs(jobs: list[dict]) -> dict:
    """
    Analyse all job postings in batches.
    """

    if not jobs:
        return {
            "total_jobs": 0,
            "total_batches": 0,
            "successful_batches": 0,
            "batch_analyses": [],
            "status": "no_jobs_available"
        }

    batches = prepare_job_batches(
        jobs,
        batch_size=10
    )

    batch_analyses = []

    for batch_number, batch in enumerate(
        batches,
        start=1
    ):

        print(
            f"\nAnalysing batch "
            f"{batch_number}/{len(batches)}..."
        )

        try:
            result = analyze_job_batch(batch)

            batch_analyses.append({
                "batch_number": batch_number,
                "batch_size": len(batch),
                "analysis": result["analysis"],
                "status": "success"
            })

        except Exception as error:
            batch_analyses.append({
                "batch_number": batch_number,
                "batch_size": len(batch),
                "analysis": "",
                "status": "failed",
                "error": str(error)
            })

    successful_batches = sum(
        1
        for batch in batch_analyses
        if batch["status"] == "success"
    )

    return {
        "total_jobs": len(jobs),
        "total_batches": len(batches),
        "successful_batches": successful_batches,
        "batch_analyses": batch_analyses,
        "status": (
            "completed"
            if successful_batches == len(batches)
            else "partially_completed"
        )
    }
