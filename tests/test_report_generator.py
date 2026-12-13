
from src.analysis.report_generator import (
    generate_market_brief,
    market_brief_to_markdown
)


def test_report_generation():

    # Sample graph state with two job postings
    sample_state = {
        "role": "Data Analyst",
        "location": "Bangalore",
        "seniority": "Entry-level",
        "work_mode": "onsite",
        "currency": "INR",

        "unique_postings": [
            {
                "job_id": "JOB001",
                "title": "Junior Data Analyst",
                "company": "Company A",
                "location": "Bangalore",
                "salary_min": 300000,
                "salary_max": 500000,
                "currency": "INR",
                "skills": ["Python", "SQL", "Excel"],
                "description": "Entry-level data analyst role."
            },
            {
                "job_id": "JOB002",
                "title": "Data Analyst",
                "company": "Company B",
                "location": "Bangalore",
                "salary_min": 400000,
                "salary_max": 600000,
                "currency": "INR",
                "skills": ["Python", "SQL", "Power BI"],
                "description": "Data analysis and reporting role."
            }
        ],

        "market_analysis": {
            "batch_analyses": [
                {
                    "batch_number": 1,
                    "batch_size": 2,
                    "status": "success",
                    "analysis": (
                        '{"common_titles":["Data Analyst"],'
                        '"top_skills":["Python","SQL"],'
                        '"experience_requirements":["Entry-level"],'
                        '"salary_observations":["Salary varies"],'
                        '"hiring_demand":"Moderate",'
                        '"data_limitations":[]}'
                    )
                }
            ]
        },

        "clarification_questions": [],
        "clarification_answers": {},
        "search_notes": [],
        "fetch_errors": []
    }

    print("\nGenerating consolidated market brief...")

    brief = generate_market_brief(sample_state)

    print("\nVALIDATED MARKET BRIEF:")
    print(brief.model_dump_json(indent=2))

    markdown_report = market_brief_to_markdown(brief)

    print("\nMARKDOWN REPORT:")
    print(markdown_report)

    assert brief.summary
    assert len(brief.insights) > 0
    assert brief.recommendations.suggested_job_title
    assert brief.hiring_outlook in [
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]

    assert brief.run_notes.postings_analysed == 2

    assert markdown_report.startswith(
        "# Talent Market Brief"
    )

    print("\nREPORT GENERATION TEST PASSED!")


if __name__ == "__main__":
    test_report_generation()
