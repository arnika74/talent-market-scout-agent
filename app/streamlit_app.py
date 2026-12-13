"""Placeholder page. The research form is added in a later stage."""

from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Talent Market Scout", layout="wide")
st.title("Talent Market Scout")
st.info(
    "The research interface is not implemented yet. "
    "The LangGraph workflow, clarification interrupt, and retry routing exist "
    "and are covered by pytest. Live job search and the market brief come next."
)
