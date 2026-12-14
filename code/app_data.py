# =====================================
# IMPORT LIBRARIES
# =====================================
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
POSITIONS = ['QB', 'RB', 'WR', 'TE']
LABELS = dict(zip(['fantasy_ppg','passing_ypg','passing_tdpg','interceptions_pg','rushing_ypg','rushing_tdpg','receiving_ypg','receiving_tdpg','receptions_pg','completion_pct','yards_per_carry','catch_pct','yards_per_reception','games'], ['Fantasy points per game (PPR)','Passing yards per game','Passing TDs per game','Interceptions thrown per game','Rushing yards per game','Rushing TDs per game','Receiving yards per game','Receiving TDs per game','Receptions per game','Completion percentage','Yards per carry','Catch percentage','Yards per reception','Games per season']))
METRICS = {'QB':['passing_ypg','passing_tdpg','completion_pct','interceptions_pg','rushing_ypg','rushing_tdpg'], 'RB':['rushing_ypg','rushing_tdpg','yards_per_carry','receiving_ypg','receptions_pg'], 'WR':['receiving_ypg','receiving_tdpg','receptions_pg','catch_pct','yards_per_reception'], 'TE':['receiving_ypg','receiving_tdpg','receptions_pg','catch_pct','yards_per_reception']}

# =====================================
# LOAD DATA
# =====================================
@st.cache_data
def load_data():
    """Read both processed datasets from the pipeline."""
    return (pd.read_csv(ROOT / 'cache/NFL_Contract_Analysis.csv'), pd.read_csv(ROOT / 'cache/NFL_Contract_Seasons.csv'))

def get_data():
    """Show a useful error if the pipeline has not been run."""
    try:
        return load_data()
    except (OSError, pd.errors.ParserError) as exc:
        st.error(f'Unable to load data: {exc}. Run python code/analysis.py first.')
        st.stop()

def setup(title):
    """Configure the page and consistent heading."""
    st.set_page_config(page_title=title, page_icon='🏈', layout='wide')
    st.title(title)

def metric_options(position):
    """Return position-specific metrics plus shared metrics."""
    return METRICS[position] + ['fantasy_ppg','games']

def paired(df, metric):
    """Keep contracts with both before and after values."""
    return df.dropna(subset=[f'{metric}_before', f'{metric}_after']).copy()

def changes(df, metric, percent=False):
    """Calculate signed changes; positive means improvement."""
    col = f'{metric}_pct_change' if percent else f'{metric}_change'
    return df[col] * (-1 if metric == 'interceptions_pg' else 1)

def select_contract(df, key):
    """Select a player and a specific signing year."""
    name = st.selectbox('Player', sorted(df.player.unique()), key=key+'name')
    subset = df[df.player == name]
    cid = st.selectbox('Contract', subset.contract_id.tolist(), format_func=lambda i: str(int(subset.loc[subset.contract_id == i,'year_signed'].iloc[0])), key=key+'contract')
    return subset[subset.contract_id == cid].iloc[0]
