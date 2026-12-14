# =====================================
# IMPORT LIBRARIES
# =====================================
import streamlit as st
from app_data import setup, get_data

# =====================================
# PAGE SETUP
# =====================================
setup("Key Findings")

df, seasons = get_data()

# =====================================
# OVERALL PERFORMANCE
# =====================================
st.header("Overall Performance")

before = df["fantasy_ppg_before"].mean()
after = df["fantasy_ppg_after"].mean()
change = after - before
pct_change = (change / before) * 100

a, b, c = st.columns(3)

a.metric("Before Signing", f"{before:.2f}")
b.metric("After Signing", f"{after:.2f}")
c.metric("Performance Change", f"{pct_change:.1f}%")

st.write(
    "On average, NFL players experienced a decline "
    "in fantasy points per game after signing a new contract."
)

# =====================================
# PERFORMANCE OUTCOMES
# =====================================
st.header("Performance Outcomes")

improved = (df["fantasy_ppg_change"] > 0).sum()
declined = (df["fantasy_ppg_change"] < 0).sum()

a, b = st.columns(2)

a.metric("Improved", f"{improved / len(df):.1%}")
b.metric("Declined", f"{declined / len(df):.1%}")

st.write(
    "More contracts were associated with declining "
    "performance than improving performance."
)

# =====================================
# KEY TAKEAWAYS
# =====================================
st.header("Key Takeaways")

st.markdown("""
- Average fantasy points per game decreased by 12.2%.
- 62.5% of contracts were associated with declining performance.
- All four positions experienced an average decline.
- Running backs experienced the largest average decline.
- Tight ends experienced the smallest average decline.
- Individual player outcomes varied considerably.
""")

# =====================================
# LIMITATIONS
# =====================================
st.header("Limitations")

st.markdown("""
- Injuries, age, playing time, and team changes may
  influence player performance.
- Fantasy points do not capture every aspect of
  player performance.
- Players must have two seasons of data before and
  after signing to be included.
- Some players appear in multiple contract records.
- The results demonstrate an association rather
  than a causal relationship.
""")

# =====================================
# CONCLUSION
# =====================================
st.header("Conclusion")

st.write(
    "Based on the contracts analyzed, NFL players "
    "generally experienced a decline in performance "
    "after signing a new contract. However, this does "
    "not establish that signing a contract causes "
    "performance to decline."
)