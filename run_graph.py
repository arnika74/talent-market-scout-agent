
from src.graph.workflow import agent


def run_agent(role, location, seniority=None):

    print("\n" + "=" * 55)
    print("TALENT MARKET SCOUT AGENT")
    print("=" * 55)

    # Initial graph state
    initial_state = {
        "role": role,
        "location": location,
        "seniority": seniority,
        "currency": "INR",
        "work_mode": None,
        "errors": [],
        "clarification_questions": [],
        "clarification_answers": {},
        "postings": [],
        "unique_postings": [],
        "analysis_batches": [],
    }

    print(f"\nHiring Role: {role}")
    print(f"Location: {location}")

    # Execute the graph
    result = agent.invoke(initial_state)

    print("\nWORKFLOW STATUS:")
    print(result.get("status"))

    print("\nREQUEST CLEAR:")
    print(result.get("request_is_clear"))

    if result.get("clarification_questions"):
        print("\nCLARIFICATION QUESTIONS:")

        for question in result["clarification_questions"]:
            print("-", question)

    if result.get("search_titles"):
        print("\nSEARCH PLAN:")

        for title in result["search_titles"]:
            print("-", title)

        print("\nTARGET POSTINGS:")
        print(result.get("target_postings"))

    if result.get("errors"):
        print("\nERRORS:")
        print(result["errors"])


if __name__ == "__main__":

    # Test 1: Clear request
    run_agent(
        role="Data Analyst",
        location="Bangalore",
        seniority="2-4 years"
    )

    # Test 2: Ambiguous request
    run_agent(
        role="Engineer",
        location="Texas"
    )
