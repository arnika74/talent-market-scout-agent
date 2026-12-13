
from langgraph.types import Command

from src.graph.workflow import agent


def run_agent():

    print("\n" + "=" * 55)
    print("TALENT MARKET SCOUT - HUMAN IN THE LOOP")
    print("=" * 55)

    role = input("\nEnter job role: ").strip()
    location = input("Enter location: ").strip()

    # Unique execution identifier.
    config = {
        "configurable": {
            "thread_id": "talent-scout-test-001"
        }
    }

    initial_state = {
        "role": role,
        "location": location,
        "seniority": None,
        "work_mode": None,
        "currency": "INR",
        "errors": [],
        "clarification_questions": [],
        "clarification_answers": {},
        "postings": [],
        "unique_postings": [],
        "analysis_batches": []
    }

    print("\nStarting agent...")

    # First execution.
    result = agent.invoke(
        initial_state,
        config=config
    )

    # Check whether the graph paused.
    if "__interrupt__" in result:

        interrupt_data = result["__interrupt__"][0].value

        print("\nAGENT NEEDS CLARIFICATION")
        print("-" * 40)

        for index, question in enumerate(
            interrupt_data["questions"],
            start=1
        ):
            print(f"{index}. {question}")

        print("\nPlease provide your answers.")

        updated_role = input(
            "Specific job role: "
        ).strip()

        updated_location = input(
            "Specific city/location: "
        ).strip()

        # Resume the same execution.
        result = agent.invoke(
            Command(
                resume={
                    "role": updated_role,
                    "location": updated_location
                }
            ),
            config=config
        )

    print("\n" + "=" * 55)
    print("FINAL WORKFLOW RESULT")
    print("=" * 55)

    print("\nRole:", result.get("role"))
    print("Location:", result.get("location"))

    print("\nStatus:", result.get("status"))

    print("\nSearch titles:")

    for title in result.get("search_titles", []):
        print("-", title)

    print("\nTarget postings:", result.get("target_postings"))

    print("\nClarification answers:")
    print(result.get("clarification_answers", {}))


if __name__ == "__main__":
    run_agent()
