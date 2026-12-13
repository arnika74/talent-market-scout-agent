
from src.graph.workflow import agent


def test_complete_workflow():

    print("\nStarting complete Talent Market Scout workflow...")

    result = agent.invoke(
        {
            "role": "Data Analyst",
            "location": "Bangalore",
            "seniority": "Entry-level",
            "work_mode": "onsite",
            "currency": "INR"
        },
        config={
            "configurable": {
                "thread_id": "complete-workflow-test-001"
            }
        }
    )

    print("\n========== WORKFLOW RESULT ==========")

    print("\nSTATUS:")
    print(result.get("status"))
    
    print("\nERRORS:")
    print(result.get("errors", []))

    print("\nTOTAL UNIQUE POSTINGS:")
    print(len(result.get("unique_postings", [])))

    print("\nANALYSIS STATUS:")
    print(result.get("market_analysis", {}).get("status"))

    print("\nMARKET BRIEF:")
    print(result.get("market_brief", {}))

    print("\nMARKDOWN REPORT:")
    print(result.get("market_brief_markdown", ""))

    assert result.get("status") == "report_generated"
    assert result.get("market_brief")
    assert result.get("market_brief_markdown")
    assert result["market_brief"]["summary"]

    print("\nCOMPLETE WORKFLOW TEST PASSED!")


if __name__ == "__main__":
    test_complete_workflow()
