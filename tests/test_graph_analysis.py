from src.graph.workflow import agent


def test_graph_with_market_analysis():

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
            "thread_id": "analysis-test-001"
        }
    }
)

    print("\nWORKFLOW SUMMARY")
    print("Status:", result.get("status"))
    print("Role:", result.get("role"))
    print("Location:", result.get("location"))
    print("Jobs fetched:", len(result.get("unique_postings", [])))

    market_analysis = result.get("market_analysis", {})

    print("Analysis status:", market_analysis.get("status"))
    print("Total analysed:", market_analysis.get("total_jobs"))
    print("Successful batches:", market_analysis.get("successful_batches"))

    assert len(result.get("unique_postings", [])) > 0
    assert market_analysis.get("successful_batches", 0) > 0


if __name__ == "__main__":
    test_graph_with_market_analysis()