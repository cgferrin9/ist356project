"""Unit tests for NFL data cleaning and analysis functions."""

# =====================================
# IMPORT LIBRARIES
# =====================================
import pandas as pd
import pytest

from acquire import load_player_stats, load_contracts
from clean import clean_player_stats, clean_contracts
from analysis import (
    prepare_player_stats,
    prepare_contracts,
    filter_eligible_contracts,
    calculate_performance_changes,
    PER_GAME_METRICS,
    EFFICIENCY_METRICS,
)


# =====================================
# DATA CLEANING TESTS
# =====================================
def test_player_positions():
    """Check that only the four selected positions remain."""

    df = clean_player_stats(load_player_stats())

    assert not df.empty
    assert df["position"].isin(["QB", "RB", "WR", "TE"]).all()


def test_contract_cleaning():
    """Check that invalid and duplicate contracts are removed."""

    df = clean_contracts(load_contracts())

    assert not df.empty
    assert df["gsis_id"].notna().all()
    assert df["apy"].gt(0).all()
    assert df["year_signed"].between(2018, 2023).all()
    assert df.duplicated().sum() == 0


# =====================================
# PERFORMANCE METRIC TEST
# =====================================
def test_per_game_calculations():
    """Check that per-game statistics are calculated correctly."""

    df = pd.DataFrame({
        column: [100]
        for column in PER_GAME_METRICS.values()
    })

    for numerator, denominator, scale in EFFICIENCY_METRICS.values():
        df[numerator] = 100
        df[denominator] = 100

    df["games"] = 10
    df["passing_yards"] = 2500
    df["fantasy_points_ppr"] = 200

    result = prepare_player_stats(df)

    assert result["passing_ypg"].iloc[0] == pytest.approx(250)
    assert result["fantasy_ppg"].iloc[0] == pytest.approx(20)


# =====================================
# CONTRACT PREPARATION TEST
# =====================================
def test_prepare_contracts():
    """Check that the highest-value contract per year is kept."""

    df = pd.DataFrame({
        "gsis_id": ["A", "A", "B"],
        "year_signed": [2020, 2020, 2020],
        "draft_year": [2015, 2015, 2020],
        "apy": [10, 20, 5],
    })

    result = prepare_contracts(df)

    assert len(result) == 1
    assert result["apy"].iloc[0] == 20


# =====================================
# ELIGIBILITY TEST
# =====================================
def test_eligible_contracts():
    """Check that contracts have all four required seasons."""

    df = pd.DataFrame({
        "contract_id": [1, 1, 1, 1, 2, 2],
        "relative_year": [-2, -1, 1, 2, -1, 1],
    })

    result = filter_eligible_contracts(df)

    assert len(result) == 4
    assert result["contract_id"].unique().tolist() == [1]


# =====================================
# PERFORMANCE CHANGE TEST
# =====================================
def test_performance_change():
    """Check absolute and percentage performance changes."""

    df = pd.DataFrame({
        "contract_id": [1, 1, 1, 1],
        "period": ["Before", "Before", "After", "After"],
        "games": [10, 10, 10, 10],
    })

    for metric in PER_GAME_METRICS:
        df[metric] = [10, 10, 15, 15]

    for numerator, denominator, scale in EFFICIENCY_METRICS.values():
        df[numerator] = 100
        df[denominator] = 100

    result = calculate_performance_changes(df)

    assert result["fantasy_ppg_before"].iloc[0] == pytest.approx(10)
    assert result["fantasy_ppg_after"].iloc[0] == pytest.approx(15)
    assert result["fantasy_ppg_change"].iloc[0] == pytest.approx(5)
    assert result["fantasy_ppg_pct_change"].iloc[0] == pytest.approx(50)