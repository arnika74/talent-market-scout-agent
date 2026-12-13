# Talent Market Scout Agent — Technical Write-up

## 1. Architecture

The Talent Market Scout Agent is implemented using LangGraph StateGraph with a shared typed AgentState. The graph separates the hiring research process into independent nodes: request intake, clarification, search planning, job search, market analysis, market brief generation and report saving.

LangGraph was selected because it provides explicit workflow control, conditional routing, state management and human-in-the-loop execution. The shared state maintains the hiring request, clarification details, search configuration, collected postings, analysis results and final reports.

## 2. Human-in-the-Loop

The agent checks whether the hiring request contains enough information to proceed. If the role or location is ambiguous, it uses LangGraph's interrupt mechanism to pause execution and ask clarification questions.

The workflow uses a checkpointer to preserve its state. Once the user provides answers, execution resumes using Command(resume=...) with the same thread ID. The agent then continues to search planning and job collection without restarting the entire workflow.

## 3. Failure Modes and Limitations

- Job availability and search results depend on the Adzuna API.
- API rate limits, network failures and incomplete responses can affect job collection.
- Some postings do not contain salary information or detailed skill requirements.
- LLM-generated findings can be incomplete or inconsistent with the collected evidence.
- Local model inference can be slow on hardware with limited memory.
- Broad job titles and locations may require clarification or broader search attempts.

## 4. What I Would Build Next

With additional development time, I would improve evidence-level validation to ensure that every generated insight is traceable to relevant job postings. I would also add stronger structured-output retries, support additional job data sources, introduce a user-friendly interface and improve search relevance and salary analysis.