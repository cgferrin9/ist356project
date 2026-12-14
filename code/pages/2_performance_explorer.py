## IMPORT LIBRARIES

import pandas as pd
import streamlit as st
import plotly.express as px
from app_data import setup, get_data, POSITIONS, LABELS, metric_options, paired, changes, select_contract
from charts import before_after, distribution, improvement_pie, trends, ranking_chart


## SHARED FILTERS

setup('Interactive Performance Explorer')
df, seasons = get_data()
position = st.selectbox('Position', POSITIONS)

st.caption('Positive values indicate improved performance. For quarterbacks, fewer interceptions thrown indicates improvement.')


## FORMAT PERFORMANCE CHANGES

def show_change(value, metric):
    """Format a change without replacing undefined values with zero."""
    unit = ' percentage points' if metric in ['completion_pct', 'catch_pct'] else ''
    return 'N/A' if pd.isna(value) else f'{value:+.2f}{unit}'


## FILTER BY SIGNING YEAR

def year_filter(data, key):
    """Filter contracts by signing year."""
    year = st.selectbox('Signing year', ['All years'] + sorted(data.year_signed.unique().tolist()), key=key)
    return data if year == 'All years' else data[data.year_signed == year]


## DISPLAY CONTRACT DETAILS

def contract_details(row):
    """Display contract information in a compact table."""
    return {'Player':row.player,'Team':row.team,'Signing year':int(row.year_signed),'Contract length (years)':row.years,'Total value ($M)':row.value,'Annual value ($M)':row.apy,'Guaranteed ($M)':row.guaranteed,'Salary cap share (%)':row.apy_cap_pct*100}


## CREATE FOUR INTERACTIVE TABS

overall, individual, comparison, rankings = st.tabs(['Overall Performance','Individual Player Performance','Player Comparison','Performance Rankings'])


## OVERALL PERFORMANCE TAB

with overall:

    ## Select performance metric and signing year
    metric = st.selectbox('Performance metric', metric_options(position), format_func=LABELS.get, key='overall_metric')
    data = paired(df[df.position == position], metric)
    selected = year_filter(data,'overall_year')

    if not selected.empty:

        ## Display average performance metrics
        a,b,c = st.columns(3)
        a.metric('Average before', f'{selected[f"{metric}_before"].mean():.2f}')
        b.metric('Average after', f'{selected[f"{metric}_after"].mean():.2f}')
        c.metric('Mean contract improvement', show_change(changes(selected,metric).mean(), metric))

        st.caption(f'{len(selected)} paired contracts; {changes(selected,metric).notna().sum()} defined changes.')

        ## Display before and after performance
        st.plotly_chart(before_after(selected,metric), use_container_width=True)

        ## Display performance outcomes and distribution
        a,b = st.columns(2)
        with a: st.plotly_chart(improvement_pie(selected,metric), use_container_width=True)
        with b: st.plotly_chart(distribution(selected,metric,False), use_container_width=True)

        ## Display season-by-season performance
        st.plotly_chart(trends(seasons[seasons.contract_id.isin(selected.contract_id)],metric), use_container_width=True)

    else: st.info('No matching contracts.')


## INDIVIDUAL PLAYER PERFORMANCE TAB

with individual:

    ## Select player contract and performance metric
    row = select_contract(df[df.position == position], 'individual_')
    individual_metric = st.selectbox('Performance metric', metric_options(position), format_func=LABELS.get, key='individual_metric')
    individual_data = paired(df[df.position == position], individual_metric)

    ## Check for complete performance observations
    if row.contract_id not in individual_data.contract_id.values:
        st.info('No complete observations for this metric.')

    else:
        selected = individual_data[individual_data.contract_id == row.contract_id]
        st.subheader(row.player)

        ## Display individual performance metrics
        a,b,c,e = st.columns(4)
        a.metric('Before',f'{row[f"{individual_metric}_before"]:.2f}')
        b.metric('After',f'{row[f"{individual_metric}_after"]:.2f}')
        c.metric('Improvement',f"{changes(selected,individual_metric).iloc[0]:+.2f}" + (" percentage points" if individual_metric in ["completion_pct", "catch_pct"] else ""))

        pct = changes(selected, individual_metric, True).iloc[0]
        e.metric('Percentage improvement', 'N/A' if pd.isna(pct) else f'{pct:+.2f}%')

        ## Display contract details
        st.dataframe(pd.DataFrame([contract_details(row)]), hide_index=True, use_container_width=True)

        ## Display before and after performance
        st.plotly_chart(before_after(selected,individual_metric), use_container_width=True)

        ## Compare individual performance with positional average
        benchmark = pd.DataFrame({'Group':[row.player,'Position average'],'Improvement':[changes(selected,individual_metric).iloc[0],changes(individual_data,individual_metric).mean()]})

        st.plotly_chart(px.bar(benchmark,x='Group',y='Improvement',title='Compared with positional average',text_auto='.2f', color_discrete_sequence=['#2563EB']).update_traces(marker_opacity=1, textposition='outside', cliponaxis=False).update_layout(bargap=0.18, xaxis_title=None, height=350), use_container_width=True)

        ## Display individual season-by-season performance
        st.plotly_chart(trends(seasons[seasons.contract_id == row.contract_id],individual_metric), use_container_width=True)


## PLAYER COMPARISON TAB

with comparison:

    ## Select performance metric
    metric = st.selectbox('Performance metric', metric_options(position), format_func=LABELS.get, key='comparison_metric')
    data = paired(df[df.position == position], metric)

    ## Select two contracts to compare
    a,b = st.columns(2)
    with a: first = select_contract(data,'first_')
    with b: second = select_contract(data,'second_')

    ## Prevent comparison of the same contract
    if first.contract_id == second.contract_id:
        st.info('Choose two different contracts to compare.')

    else:

        ## Prepare selected contracts for comparison
        selected = data[data.contract_id.isin([first.contract_id,second.contract_id])].copy()
        selected['Contract'] = selected.player + ' (' + selected.year_signed.astype(int).astype(str) + ')'
        selected['Improvement'] = changes(selected,metric)
        selected['Percentage improvement (%)'] = changes(selected,metric,True)

        ## Display contract details
        st.dataframe(pd.DataFrame([contract_details(first),contract_details(second)]).T, use_container_width=True)

        ## Compare before and after performance
        st.plotly_chart(before_after(selected,metric,'Contract'), use_container_width=True)

        ## Display absolute and percentage improvements
        st.dataframe(selected[['Contract', 'Improvement', 'Percentage improvement (%)']], hide_index=True, use_container_width=True)

        ## Visualize performance improvement comparison
        st.plotly_chart(px.bar(selected,x='Contract',y='Improvement',title='Performance improvement comparison',text_auto='.2f', color_discrete_sequence=['#2563EB']).update_traces(marker_opacity=1, textposition='outside', cliponaxis=False).update_layout(bargap=0.18, xaxis_title=None, height=350), use_container_width=True)

        ## Compare season-by-season performance
        trend_data = seasons.merge(selected[['contract_id','Contract']],on='contract_id')
        st.plotly_chart(trends(trend_data,metric,'Contract'), use_container_width=True)


## PERFORMANCE RANKINGS TAB

with rankings:

    ## Select performance metric and signing year
    metric = st.selectbox('Performance metric', metric_options(position), format_func=LABELS.get, key='rankings_metric')
    data = paired(df[df.position == position], metric)
    selected = year_filter(data,'rank_year').copy()

    ## Select ranking direction and number of contracts
    direction = st.radio('Ranking',['Most improved','Most declined'],horizontal=True)
    limit = st.selectbox('Number of contracts',[5,10,20],index=1)

    ## Calculate performance improvements
    selected['Improvement'] = changes(selected,metric)

    ## Filter improved or declined contracts
    selected = selected[selected.Improvement > 0] if direction == 'Most improved' else selected[selected.Improvement < 0]

    ## Sort and select the highest-ranked contracts
    selected = selected.sort_values('Improvement',ascending=direction == 'Most declined').head(limit).copy()

    ## Create contract labels
    selected['Contract'] = selected.player + ' (' + selected.year_signed.astype(int).astype(str) + ')'

    ## Display performance rankings
    if selected.empty: st.info('No matching contracts.')

    else:
        st.plotly_chart(ranking_chart(selected), use_container_width=True)

        ## Display ranked contract data
        st.dataframe(selected[['player','year_signed',f'{metric}_before',f'{metric}_after','Improvement']],hide_index=True,use_container_width=True)

        st.caption('Rankings are by contract, so a player may appear more than once.')