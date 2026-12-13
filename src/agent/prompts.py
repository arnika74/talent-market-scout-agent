"""Prompt text for later model nodes.

These strings are not called yet. Search planning and the jobs-tool agent will
use them in the next stage. Clarification questions are currently deterministic
so the interrupt path can be tested without an API key.
"""

SEARCH_PLAN_SYSTEM_PROMPT = """You create a job-search plan for a talent market study.
Suggest alternative titles only when they are the same occupation as the requested role.
Do not invent unrelated titles. Return the SearchPlan schema exactly.
"""

SEARCH_AGENT_SYSTEM_PROMPT = """You search live job postings for a talent market study.
Call the jobs search tool when you need postings. Choose the title, location,
country code, page, and result limit yourself.
Stop calling the tool when the search plan has been covered or the tool returns an error.
Never invent job postings, salaries, or employers.
"""

MARKET_BRIEF_SYSTEM_PROMPT = """You write a market brief from computed statistics only.
Use the numbers you are given. Do not invent postings, salaries, or skill counts.
Every insight needs a confidence tag and a supporting posting count.
"""
