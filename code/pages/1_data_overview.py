# =====================================
# DATA OVERVIEW
# =====================================
import streamlit as st
import plotly.express as px
from app_data import setup, get_data

setup('Data Overview')
df, seasons = get_data()
st.write('Regular-season statistics: 2016–2025. Contract signing years: 2018–2023.')
st.markdown('''### Methodology
- Match contracts to player statistics using player IDs.
- Retain QB, RB, WR and TE contracts with positive annual value.
- Exclude known draft-year contracts and retain the highest annual value per player and signing year.
- Require observations in both seasons before and both seasons after signing.
- Calculate per-game metrics, efficiency metrics and before/after changes.''')
a,b = st.columns(2)
with a:
    st.plotly_chart(px.histogram(df, x='position', title='Contracts by position', labels={'position':'Position'}, color_discrete_sequence=['#2563EB']).update_yaxes(title='Number of contracts').update_layout(bargap=0.15), use_container_width=True)
with b:
    st.plotly_chart(px.bar(df.groupby('year_signed').size().reset_index(name='Contracts'), x='year_signed', y='Contracts', title='Contracts by signing year', labels={'year_signed':'Signing Year'}, color_discrete_sequence=['#2563EB']).update_xaxes(tickmode='array', tickvals=list(range(2018, 2024))).update_layout(bargap=0.12), use_container_width=True)
st.plotly_chart(px.box(df, x='position', y='apy', title='Annual contract value by position', labels={'apy':'Average Annual Contract Value ($M)', 'position':'Position'}, color_discrete_sequence=['#2563EB']), use_container_width=True)
st.download_button('Download analysis data', df.to_csv(index=False), 'NFL_Contract_Analysis.csv', 'text/csv')
