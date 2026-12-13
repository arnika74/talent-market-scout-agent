# Sample Runs

This folder contains two example executions of the Talent Market Scout Agent.

## 1. Clear Request

Input: Data Analyst, Bangalore.

This request contains sufficient role and location information, so the workflow proceeds directly to search planning and job analysis without clarification.

## 2. Ambiguous Request

Input: Engineer, Texas.

This request is ambiguous because the engineering specialization is not specified. The agent pauses to collect clarification from the user, resumes after receiving the answer, and continues the workflow.

Each sample includes the original input, clarification questions and answers, and the final JSON and Markdown market brief.