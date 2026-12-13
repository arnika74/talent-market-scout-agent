
# from langgraph.graph import StateGraph, START, END
# from langgraph.checkpoint.memory import MemorySaver

# from src.graph.state import AgentState
# from src.graph.nodes import (
#     intake_node,
#     clarification_node,
#     plan_search_node,
#     job_search_node,
#     market_analysis_node
# )
# from src.graph.edges import route_request, route_job_search


# def build_graph():

#     graph = StateGraph(AgentState)

#     # Register all nodes
#     graph.add_node("intake_node", intake_node)
#     graph.add_node("clarification_node", clarification_node)
#     graph.add_node("plan_search_node", plan_search_node)
#     graph.add_node("job_search_node", job_search_node)
#     graph.add_node("market_analysis_node", market_analysis_node)

#     # Starting point
#     graph.add_edge(START, "intake_node")

#     # Decide whether clarification is required
#     graph.add_conditional_edges(
#         "intake_node",
#         route_request,
#         {
#             "clarify": "clarification_node",
#             "plan": "plan_search_node",
#             "invalid": END
#         }
#     )

#     # Continue after clarification
#     graph.add_edge("clarification_node", "plan_search_node")

#     # Search real jobs after planning
#     graph.add_edge("plan_search_node", "job_search_node")

#     # Retry job search if insufficient postings
#     graph.add_conditional_edges(
#         "job_search_node",
#         route_job_search,
#         {
#             "retry": "job_search_node",
#             "continue": "market_analysis_node"
#         }
#     )

#     # Complete market analysis
#     graph.add_edge("market_analysis_node", END)

#     # Enable checkpointing for human-in-the-loop
#     memory = MemorySaver()

#     app = graph.compile(checkpointer=memory)

#     return app


# agent = build_graph()



from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from src.graph.state import AgentState
from src.graph.nodes import (
    intake_node,
    clarification_node,
    plan_search_node,
    job_search_node,
    market_analysis_node,
    market_brief_node
)
from src.graph.edges import route_request, route_job_search


def build_graph():

    graph = StateGraph(AgentState)

    # Register all nodes
    graph.add_node("intake_node", intake_node)
    graph.add_node("clarification_node", clarification_node)
    graph.add_node("plan_search_node", plan_search_node)
    graph.add_node("job_search_node", job_search_node)
    graph.add_node("market_analysis_node", market_analysis_node)
    graph.add_node("market_brief_node", market_brief_node)

    # Starting point
    graph.add_edge(START, "intake_node")

    # Route based on request clarity
    graph.add_conditional_edges(
        "intake_node",
        route_request,
        {
            "clarify": "clarification_node",
            "plan": "plan_search_node",
            "invalid": END
        }
    )

    # Clarification flow
    graph.add_edge("clarification_node", "plan_search_node")

    # Search flow
    graph.add_edge("plan_search_node", "job_search_node")

    # Retry if insufficient job postings
    graph.add_conditional_edges(
        "job_search_node",
        route_job_search,
        {
            "retry": "job_search_node",
            "continue": "market_analysis_node"
        }
    )

    # Analysis and report generation
    graph.add_edge("market_analysis_node", "market_brief_node")
    graph.add_edge("market_brief_node", END)

    # Checkpointer for human-in-the-loop workflow
    memory = MemorySaver()

    app = graph.compile(checkpointer=memory)

    return app


agent = build_graph()
