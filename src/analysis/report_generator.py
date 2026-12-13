
import json

from main import get_llm
from src.schemas.brief import MarketBrief


def extract_json(response_text: str) -> dict:
    """
    Extract JSON from the Qwen response.
    Handles responses wrapped in Markdown code fences.
    """

    cleaned = response_text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "", 1)
        cleaned = cleaned.replace("```", "").strip()

    start = cleaned.find("{")

    if start == -1:
        raise ValueError("No JSON object found in Qwen response.")

    decoder = json.JSONDecoder()
    result, _ = decoder.raw_decode(cleaned[start:])

    return result


def generate_market_brief(state: dict) -> MarketBrief:
    """
    Generate one consolidated, Pydantic-validated
    market brief from job postings and batch analyses.
    """

    llm = get_llm()

    jobs = state.get("unique_postings", [])
    market_analysis = state.get("market_analysis", {})

    if not jobs:
        raise ValueError("Cannot generate a market brief without jobs.")

    batch_analyses = market_analysis.get(
        "batch_analyses", []
    )

    # Prepare compact job information
    job_information = []

    for job in jobs:
        job_information.append({
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "location": job.get("location", ""),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "currency": job.get("currency", "INR"),
            "skills": job.get("skills", [])
        })

    # Collect successful batch findings
    batch_findings = []

    for batch in batch_analyses:
        if batch.get("status") == "success":
            batch_findings.append(
                batch.get("analysis", "")
            )

    context = {
        "hiring_request": {
            "role": state.get("role", ""),
            "location": state.get("location", ""),
            "seniority": state.get("seniority"),
            "work_mode": state.get("work_mode"),
            "currency": state.get("currency", "INR")
        },
        "total_postings": len(jobs),
        "job_information": job_information,
        "batch_findings": batch_findings
    }

    prompt = f"""
You are an experienced recruitment market research analyst.

Create one consolidated talent market brief using the
following evidence:

{json.dumps(context, ensure_ascii=False)}

Return one valid JSON object matching this structure:

{{
    "summary": "A specific 2-3 sentence summary of hiring demand for the requested role and location, based on the supplied job postings.",
    "insights": [
        {{
            "finding": "Specific market finding",
            "confidence": "High",
            "postings_count": 0,
            "evidence": "Supporting job posting evidence",
            "reasoning": "Why this finding is supported"
        }}
    ],
    "recommendations": {{
        "suggested_job_title": "A suitable job title closely matching the requested role",
        "salary_min": null,
        "salary_max": null,
        "salary_currency": "INR",
        "salary_period": "Not available",
        "top_skills": []
    }},
    "hiring_outlook": "Competitive",
    "hiring_outlook_reason": "Explanation",
    "run_notes": {{
        "questions_asked": [],
        "answers_received": {{}},
        "postings_analysed": 0,
        "assumptions": [],
        "limitations": []
    }}
}}


Important rules:

1. Use only the supplied job data and batch findings.
2. Never invent salaries, skills or experience requirements.
3. Use null for unavailable salary values.
4. Confidence must reflect the quality and amount of evidence.
5. postings_count must not exceed the number of supplied postings.
6. Use only these hiring outlook values:
   Favourable, Competitive, Hard to fill.
7. Mention missing salary data and other limitations.
8. Include the actual total number of postings analysed.
9. Keep the report concise.
10. Return valid JSON only, without Markdown code fences.
11. Generate no more than 2 market insights.
12. Keep each field to one or two concise sentences.
13. Keep assumptions and limitations short.
14. Always complete the JSON object, including all closing braces.
15. Every insight MUST contain all five fields:
    finding, confidence, postings_count, evidence, reasoning.
16. Never omit any required field.
17. Each insight must be supported by the supplied job postings.
18. If evidence is insufficient, use confidence "Low",
    postings_count 0, and explicitly state that evidence is insufficient.

SUMMARY REQUIREMENTS:
- Write a meaningful summary in 2-3 sentences.
- Mention the requested job role and target location.
- Describe actual hiring demand based on the supplied job postings.
- Mention important skills or hiring patterns found in the data.
- Never use generic phrases such as "Market summary".
- Do not invent trends, statistics, or facts.
- If evidence is limited, clearly mention that limitation.

RECOMMENDATION REQUIREMENTS:
- The suggested job title must closely match the originally requested role.
- Do not recommend an unrelated or overly narrow job title.
- Use job titles found in the supplied postings when relevant.
- For example, if the requested role is Data Analyst, recommend Data Analyst or a closely related title.
- Do not change the requested role just because some postings have different titles.

SKILLS REQUIREMENTS:
- Identify the most frequently occurring skills from the supplied job postings.
- Use the skills explicitly present in the job posting data.
- Return up to 5 relevant skills.
- Do not return an empty list if the supplied postings contain identifiable skills.
- Do not invent skills that are not supported by the supplied data.
- If skills are unavailable, return an empty list.


"""

    # response = llm.invoke(prompt)

    # report_data = extract_json(response.content)

    response = llm.invoke(prompt)

    print("\n========== RAW QWEN RESPONSE ==========")
    print(response.content)
    print("\n========== RESPONSE LENGTH ==========")
    print(len(response.content))
    print("\n========== RESPONSE END ==========")
    print(repr(response.content[-300:]))

    report_data = extract_json(response.content)

    # Add actual execution details from graph state
    run_notes = report_data.setdefault("run_notes", {})

    run_notes["questions_asked"] = state.get(
        "clarification_questions", []
    )

    run_notes["answers_received"] = state.get(
        "clarification_answers", {}
    )

    run_notes["postings_analysed"] = len(jobs)

    run_notes["assumptions"] = list(
        dict.fromkeys(
            run_notes.get("assumptions", [])
            + state.get("search_notes", [])
        )
    )

    run_notes["limitations"] = list(
        dict.fromkeys(
            run_notes.get("limitations", [])
            + state.get("fetch_errors", [])
        )
    )

    # Validate the complete report
    # Ensure every insight contains all required fields.
    
    # Normalize insight fields before Pydantic validation.
    for insight in report_data.get("insights", []):

        # Convert evidence lists into strings.
        if isinstance(insight.get("evidence"), list):
            insight["evidence"] = "; ".join(
                str(item) for item in insight["evidence"]
            )

        # Convert reasoning lists into strings if necessary.
        if isinstance(insight.get("reasoning"), list):
            insight["reasoning"] = "; ".join(
                str(item) for item in insight["reasoning"]
            )

        # Fill missing required fields without inventing evidence.
        missing_fields = [
            field for field in [
                "postings_count",
                "evidence",
                "reasoning"
            ]
            if field not in insight or insight[field] is None
        ]

        if missing_fields:
            insight["confidence"] = "Low"

            if "postings_count" in missing_fields:
                insight["postings_count"] = 0

            if "evidence" in missing_fields:
                insight["evidence"] = (
                    "Insufficient supporting evidence."
                )

            if "reasoning" in missing_fields:
                insight["reasoning"] = (
                    "Insufficient information to verify this finding."
                )


    validated_report = MarketBrief.model_validate(report_data)

    return validated_report


def market_brief_to_markdown(
    brief: MarketBrief
) -> str:
    """
    Convert the validated market brief into Markdown.
    """

    data = brief.model_dump()

    recommendations = data["recommendations"]
    run_notes = data["run_notes"]

    salary = (
        f'{recommendations["salary_min"]} - '
        f'{recommendations["salary_max"]} '
        f'{recommendations["salary_currency"]}'
        if recommendations["salary_min"] is not None
        and recommendations["salary_max"] is not None
        else "Salary data unavailable"
    )

    lines = [
        "# Talent Market Brief",
        "",
        "## Market Summary",
        data["summary"],
        "",
        "## Key Market Insights"
    ]

    for insight in data["insights"]:
        lines.extend([
            "",
            f'### {insight["finding"]}',
            f'- Confidence: {insight["confidence"]}',
            f'- Postings: {insight["postings_count"]}',
            f'- Evidence: {insight["evidence"]}',
            f'- Reasoning: {insight["reasoning"]}'
        ])

    lines.extend([
        "",
        "## Hiring Recommendations",
        f'- Suggested title: {recommendations["suggested_job_title"]}',
        f'- Salary range: {salary}',
        f'- Salary period: {recommendations["salary_period"]}',
        f'- Top skills: {", ".join(recommendations["top_skills"])}',
        "",
        "## Hiring Outlook",
        f'**{data["hiring_outlook"]}**',
        data["hiring_outlook_reason"],
        "",
        "## Run Notes",
        f'- Postings analysed: {run_notes["postings_analysed"]}',
        "",
        "### Questions Asked"
    ])

    lines.extend(
        f'- {question}'
        for question in run_notes["questions_asked"]
    )

    lines.extend([
        "",
        "### Answers Received",
    ])

    lines.extend(
        f'- {question}: {answer}'
        for question, answer in run_notes["answers_received"].items()
    )

    lines.append("")
    lines.append("### Assumptions")

    lines.extend(
        f'- {item}'
        for item in run_notes["assumptions"]
    )

    lines.extend([
        "",
        "### Limitations"
    ])

    lines.extend(
        f'- {item}'
        for item in run_notes["limitations"]
    )

    return "\n".join(lines)
