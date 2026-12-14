# =====================================
# IMPORT LIBRARIES
# =====================================
import streamlit as st
from app_data import setup, get_data

# =====================================
# HOMEPAGE
# =====================================
setup("Do NFL Players Perform Better After Getting Paid?")

df, seasons = get_data()

# =====================================
# RESEARCH QUESTION
# =====================================
st.markdown("### Research Question")

st.write(
    "How does NFL player performance change after "
    "signing a new contract?"
)

# =====================================
# DATASET OVERVIEW
# =====================================
a, b, c = st.columns(3)

a.metric("Contracts", len(df))
b.metric("Unique Players", df.gsis_id.nunique())
c.metric("Positions", df.position.nunique())

# =====================================
# PROJECT OVERVIEW
# =====================================
st.markdown("### Project Overview")

st.write(
    "This project examines how NFL player performance "
    "changes after signing a new contract across "
    "quarterbacks, running backs, wide receivers, "
    "and tight ends."
)

st.write(
    "Performance is compared across two regular seasons "
    "before and two regular seasons after signing. "
    "The contract signing season is excluded."
)

# =====================================
# DASHBOARD NAVIGATION
# =====================================
st.markdown("### Explore the Dashboard")

st.markdown("""
- **Data Overview:** Explore the dataset and its composition.
- **Performance Explorer:** Analyze overall performance,
  individual players, player comparisons, and rankings.
- **Key Findings:** Review the main results and limitations.
""")

st.caption(
    "Data source: nflreadr player statistics and contract data. "
    "This analysis identifies associations, not causation."
)