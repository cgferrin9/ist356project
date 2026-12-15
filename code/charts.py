## IMPORT LIBRARIES

import pandas as pd
import plotly.express as px
from app_data import LABELS, paired, changes


## BEFORE AND AFTER CHART

def before_after(df, metric, group=None):
    """Compare paired before and after averages."""
    df = paired(df, metric)
    cols = [f'{metric}_before', f'{metric}_after']
    data = df.groupby(group)[cols].mean().reset_index() if group else pd.DataFrame([df[cols].mean()])
    data = data.melt(id_vars=[group] if group else [], value_vars=cols, var_name='Period', value_name='Performance')
    data['Period'] = data.Period.map(dict(zip(cols, ['Before', 'After'])))
    fig = px.bar(data, x=group or 'Period', y='Performance', color='Period', barmode='group' if group else 'overlay',
                  color_discrete_map={'Before': '#94a3b8', 'After': '#2563eb'}, labels={'Performance': LABELS[metric]}, 
                  title='Before vs. After', text_auto='.2f')
    fig.update_traces(marker_opacity=1, opacity=1, textposition='outside', cliponaxis=False)
    fig.update_layout(bargap=0.15, bargroupgap=0.05, showlegend=bool(group), height=400, xaxis_title=None)
    return fig


## PERFORMANCE DISTRIBUTION CHART

def distribution(df, metric, percent):
    """Show the distribution of improvement-oriented changes."""
    data = df.assign(Change=changes(df, metric, percent)).dropna(subset=['Change'])
    fig = px.histogram(data, x='Change', nbins=25, color_discrete_sequence=['#2563EB'], title='Distribution of performance changes', labels={'Change': 'Improvement (%)' if percent else 'Improvement (absolute)'})
    fig.update_layout(bargap=0.04)
    fig.add_vline(x=0, line_dash='dash')
    return fig


## PERFORMANCE OUTCOMES PIE CHART

def improvement_pie(df, metric):
    """Count improved, declined and unchanged contracts."""
    values = changes(df, metric).dropna()
    data = pd.DataFrame({'Outcome': ['Improved', 'Declined', 'Unchanged'], 'Contracts': [(values > 0).sum(), (values < 0).sum(), (values == 0).sum()]})
    return px.pie(data, names='Outcome', values='Contracts', hole=.5, color='Outcome', color_discrete_map={'Improved': '#16a34a', 'Declined': '#dc2626', 'Unchanged': '#94a3b8'}, title='Performance outcomes')


## SEASON-BY-SEASON PERFORMANCE CHART

def trends(seasons, metric, group=None):
    """Plot mean performance by relative season, omitting signing year."""
    keys = ([group] if group else []) + ['relative_year']
    data = seasons.groupby(keys, as_index=False)[metric].mean()
    fig = px.line(data, x='relative_year', y=metric, 
                  color=group, color_discrete_sequence=['#2563EB', '#64748B', '#0D9488'], 
                  markers=True, labels={'relative_year': 'Years relative to signing', metric: LABELS[metric]},
                    title='Season-by-season performance')
    fig.add_vline(x=0, line_dash='dash', annotation_text='Signing year')
    fig.update_xaxes(tickvals=[-2, -1, 0, 1, 2])
    return fig


## PERFORMANCE RANKINGS CHART

def ranking_chart(df):
    """Plot ranked contract outcomes."""
    fig = px.bar(df.iloc[::-1], x='Improvement', y='Contract', orientation='h', color=df.iloc[::-1]['Improvement'].gt(0).map({True: 'Improved', False: 'Declined'}), color_discrete_map={'Improved': '#16A34A', 'Declined': '#DC2626'}, title='Ranked performance changes')
    fig.update_layout(showlegend=False, bargap=0.18, height=max(300, 100 + 34 * len(df)))
    return fig