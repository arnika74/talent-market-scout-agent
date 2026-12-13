# Talent Market Scout Agent

AI agent that turns a hiring request into an evidence-backed talent market brief. This repository is a Joveo technical assessment built around an explicit LangGraph workflow.

## What works in this stage

- Typed graph state and a compiled `StateGraph`.
- Conditional edges for an invalid request, clarification, tool calls, and search retries.
- A real `interrupt()` pause and `Command(resume=...)` resume on the same `thread_id`, using `MemorySaver`.
- Deterministic clarification for vague requests such as "Engineer" in "Texas". At most one interrupt. Remaining gaps become explicit assumptions.
- Pydantic contracts for a job posting, a search plan, and the market brief.
- Pytest coverage for the graph skeleton.

## What is not implemented yet

- Live Adzuna HTTP calls. The tool is registered and returns an error. It does not invent postings.
- The LLM search agent, title variations, market analysis, structured brief generation, and export.
- The Streamlit research form.

No sample market report is included. A report will be added only after a real API run.

## Stack

Python 3.13, LangGraph 1.1.2, langgraph-prebuilt 1.0.8, LangChain 1.2.12, LangChain Core 1.2.18, Pydantic 2.11, Streamlit 1.52. Versions are pinned in `requirements.txt`. `langgraph-prebuilt` 1.0.10 cannot import `ToolNode` with LangGraph 1.1.2, so 1.0.8 is the tested pin. `MemorySaver` in this release is the backwards-compatible name of `InMemorySaver`. Checkpoints live in the current process and disappear when it stops.

## Layout

```text
app/streamlit_app.py          placeholder UI
src/config.py                 environment settings, no keys in graph state
src/agent/                    state, nodes, routing, graph, prompts
src/tools/                    Adzuna tool shell
src/services/                 analysis services, not implemented yet
src/schemas/                  Pydantic models
tests/                        graph, clarification, and routing tests
docs/architecture.md          graph and state write-up
```

## Setup

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Fill in `.env` when you are ready to call a model or Adzuna. Do not commit `.env`.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Run

```powershell
.\.venv\Scripts\python.exe run.py
```

That command exits with a message. The UI is not ready.

## AI-assisted development

This project is being built with assistance from Cursor Grok 4.7. The graph design, package pins, and tests were reviewed against LangGraph 1.1.2 on this machine.
