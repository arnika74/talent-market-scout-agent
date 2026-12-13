# Architecture

The Talent Market Scout is a LangGraph `StateGraph`, not a linear script. One typed state object moves through named nodes. Conditional edges make the workflow decisions. A `MemorySaver` checkpointer stores that state by `thread_id` so a clarification can pause and resume the same run.

## Graph

```mermaid
flowchart TD
    START --> intake_request
    intake_request -->|missing role or location| END1[END]
    intake_request --> check_request_clarity
    check_request_clarity -->|unclear and no interrupt yet| clarify_with_user
    clarify_with_user -->|interrupt then Command resume| check_request_clarity
    check_request_clarity -->|clear, or assumptions after one round| plan_search
    plan_search --> search_agent
    search_agent -->|model requested a tool and budget remains| execute_jobs_tool
    execute_jobs_tool --> search_agent
    search_agent -->|no tool call, or tool budget spent| deduplicate_and_normalize
    deduplicate_and_normalize --> check_posting_count
    check_posting_count -->|too few and retries under 2| broaden_search
    broaden_search --> search_agent
    check_posting_count -->|enough, or retries exhausted| analyse_market
    analyse_market --> generate_market_brief
    generate_market_brief --> validate_and_export
    validate_and_export --> END2[END]
```

`search_agent` and everything after `plan_search` except the retry counter are stubs in the current code. They record a run note and do not fetch or invent market data. The edges around them are real: with zero postings the graph broadens twice, then continues.

## State

`TalentScoutState` is a `TypedDict`.

| Field | Purpose |
| --- | --- |
| role, location, seniority, work_mode, currency | The hiring request. Clarification may replace a vague value. |
| clarification_required, clarification_questions, clarification_answers, clarification_rounds | Whether to pause, what to ask, what the user replied, and how many pauses have finished. |
| search_plan | Dict form of the Pydantic `SearchPlan`. |
| job_postings | Append-only raw postings from every search attempt. |
| unique_job_postings | Deduped set, replaced after each dedupe pass. |
| retry_count, maximum_retries, minimum_target_postings | Retry budget. Default target is 20. Default extra attempts is 2. |
| tool_call_count, maximum_tool_calls | Stops a tool-calling loop. Default cap is 6. |
| search_status | Status read by the posting-count edge and the UI. |
| api_errors | Append-only error strings. Keys are never stored here. |
| analysis_results | Computed demand, pay, and skills. |
| market_brief, markdown_report, json_report | Validated brief and its exports. |
| assumptions, run_notes | Explicit assumptions and a trace of node decisions. |
| messages | Model and tool messages, merged with `add_messages`. |

API keys live only in `Settings`, loaded from the environment.

## Human in the loop

`check_request_clarity` asks when the role is a generic title such as "Engineer", the location is a state or country such as "Texas", or seniority or work mode is missing. It asks at most three questions.

`clarify_with_user` calls `interrupt()` with those questions. LangGraph checkpoints the state and returns control to the caller. The first lines of the node do not finish. The caller keeps the same `thread_id` and later invokes `Command(resume=answers)`. LangGraph restarts `clarify_with_user` from the top. `interrupt()` then returns the answers instead of pausing. The node writes `clarification_answers` and sets `clarification_rounds` to 1.

The edge from that node goes back to `check_request_clarity`, which applies the answers. If gaps remain, it records assumptions and does not ask again. A clear request never enters `clarify_with_user`.

`MemorySaver` keeps checkpoints in process memory. It is the right checkpointer for this assessment and the wrong one for a server that restarts. The Streamlit session must keep both the saver instance and the thread id.

## Failure modes

- Missing role or location ends the graph at intake.
- A vague answer does not cause another interrupt. The brief must show the assumption.
- The jobs tool currently returns an error and an empty posting list. The retry edge still stops after two extra attempts.
- A model that keeps requesting tools is cut off at `maximum_tool_calls`.
- Salary periods will not be mixed, and missing salaries will not be filled in, once analysis exists.
- Structured output will be a Pydantic `MarketBrief`. Confidence is High at 15 or more consistent postings, Medium at 5 to 14, and Low below 5.

## Later work

Bind the search model to the Adzuna tool with `bind_tools()`, implement the HTTP client, dedupe and analyse real postings in batches above 200, generate the brief with structured output, and drive pause and resume from Streamlit.
