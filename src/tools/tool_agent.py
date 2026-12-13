
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage
)

from src.tools.adzuna import adzuna_job_search
from main import get_llm


def create_tool_agent():
    llm = get_llm()

    tools = [adzuna_job_search]

    llm_with_tools = llm.bind_tools(tools)

    return llm_with_tools, tools


def run_tool_agent(role: str, location: str):
    """
    Runs the LLM and executes any tool calls it requests.
    """

    llm_with_tools, tools = create_tool_agent()

    # Create a lookup table for available tools.
    tool_map = {
        tool.name: tool for tool in tools
    }

    messages = [
        SystemMessage(
            content=(
                "You are a job market research assistant. "
                "Use the Adzuna tool to fetch real job postings. "
                "Never invent job data. "
                "If the user asks to search for jobs, call the tool."
            )
        ),
        HumanMessage(
            content=(
                f"Find job postings for {role} in {location}. "
                "Retrieve up to 10 postings."
            )
        )
    ]

    # Ask Qwen to decide whether to call the tool.
    response = llm_with_tools.invoke(messages)

    # Allow a maximum of 3 tool-calling rounds.
    for attempt in range(3):

        if not response.tool_calls:
            break

        # Add Qwen's tool-call message to conversation history.
        messages.append(response)

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"\nExecuting tool: {tool_name}")
            print("Arguments:", tool_args)

            if tool_name not in tool_map:
                raise ValueError(
                    f"Unknown tool requested: {tool_name}"
                )

            # Execute the requested tool.
            tool_result = tool_map[tool_name].invoke(tool_args)

            print(
                "Jobs returned:",
                tool_result.get("returned_count", 0)
            )

            # Send actual API results back to Qwen.
            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"]
                )
            )

        # Ask Qwen to process the tool results.
        response = llm_with_tools.invoke(messages)

    print("\nFINAL LLM RESPONSE:")
    print(response.content)

    return response


if __name__ == "__main__":

    run_tool_agent(
        role="Data Analyst",
        location="Bangalore"
    )
