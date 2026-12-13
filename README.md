# Talent Market Scout Agent

An AI-powered hiring market research agent built using LangGraph, LangChain, Python, Qwen 2.5 and the Adzuna Jobs API.

## Overview

Talent Market Scout Agent helps users understand the hiring market for a specific job role and location. It collects real job postings, analyses hiring patterns and generates a structured market brief.

The agent uses a graph-based workflow with human-in-the-loop clarification to handle incomplete or ambiguous hiring requests.

## Key Features

- Accepts hiring requests with role, location, seniority and work mode.
- Identifies unclear requests and asks clarification questions.
- Uses LangGraph interrupts and resume functionality for human interaction.
- Fetches real job postings using the Adzuna API.
- Deduplicates job postings.
- Broadens search criteria when insufficient postings are found.
- Analyses job postings in batches using Qwen 2.5.
- Generates structured market insights using Pydantic.
- Produces JSON and Markdown market reports.
- Saves generated reports in the outputs directory.

## Architecture

The workflow consists of the following stages:

1. Request Intake
2. Request Clarification
3. Search Planning
4. Job Search
5. Job Deduplication and Retry
6. Batch Market Analysis
7. Market Brief Generation
8. Report Saving

The workflow is implemented using LangGraph StateGraph and a typed AgentState.

## Technology Stack

- Python
- LangGraph
- LangChain
- Qwen 2.5 3B
- Ollama
- Adzuna Jobs API
- Pydantic
- Streamlit (if the interface is included)

## Project Structure

```text
Talent Market Scout Agent/
├── src/
│   ├── analysis/
│   ├── graph/
│   └── tools/
├── tests/
├── outputs/
├── samples/
├── main.py
├── run_graph.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone YOUR_PUBLIC_GITHUB_REPOSITORY_URL
cd "Talent Market Scout Agent"
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama

Download Ollama from https://ollama.com/

Pull the model:

```bash
ollama pull qwen2.5:3b
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and enter your Adzuna API credentials.

### 6. Run the application

```bash
python run_graph.py
```

## Running Tests

Run the test suite using:

```bash
python -m pytest -q
```

Individual workflow tests can also be executed using:

```bash
python -m tests.test_complete_workflow
```

## Output

The agent generates:

- `outputs/market_brief.json`
- `outputs/market_brief.md`

## Known Limitations

- Job search results depend on the availability and coverage of the Adzuna API.
- Local LLM response quality depends on the selected model.
- Salary information may be unavailable in some job postings.
- Market findings are based on the collected postings and should not be treated as a complete representation of the entire hiring market.
- Search and analysis may take time depending on the number of job postings and local hardware resources.

## Future Improvements

- Add a user-friendly interface.
- Improve evidence validation and report accuracy.
- Add more job data sources.
- Support configurable search filters and analysis parameters.
- Improve LLM response validation and retry handling.

## Author

Developed as part of the Joveo AI Enablement Intern Technical Assessment.