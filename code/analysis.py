# =====================================
# IMPORT LIBRARIES
# =====================================

import pandas as pd
from acquire import load_player_stats, load_contracts
from clean import clean_player_stats, clean_contracts


# =====================================
# DEFINE PERFORMANCE METRICS
# =====================================

# Metrics calculated per game
PER_GAME_METRICS = {
    "fantasy_ppg": "fantasy_points_ppr",
    "passing_ypg": "passing_yards",
    "passing_tdpg": "passing_tds",
    "interceptions_pg": "passing_interceptions",
    "rushing_ypg": "rushing_yards",
    "rushing_tdpg": "rushing_tds",
    "receiving_ypg": "receiving_yards",
    "receiving_tdpg": "receiving_tds",
    "receptions_pg": "receptions"
}

# Efficiency metrics
EFFICIENCY_METRICS = {
    "completion_pct": ("completions", "attempts", 100),
    "yards_per_carry": ("rushing_yards", "carries", 1),
    "catch_pct": ("receptions", "targets", 100),
    "yards_per_reception": ("receiving_yards", "receptions", 1)
}

# All performance metrics
METRICS = (
    list(PER_GAME_METRICS)
    + list(EFFICIENCY_METRICS)
    + ["games"]
)


# =====================================
# PREPARE PLAYER STATISTICS
# =====================================

def prepare_player_stats(df):
    """Calculate player performance and efficiency metrics."""

    df = df.copy()

    # Remove records with no games played
    df = df[df["games"] > 0].copy()

    # Calculate per-game performance metrics
    for metric, column in PER_GAME_METRICS.items():
        df[metric] = df[column] / df["games"]

    # Calculate efficiency metrics
    for metric, (numerator, denominator, scale) in (
        EFFICIENCY_METRICS.items()
    ):
        df[metric] = (
            df[numerator]
            / df[denominator].where(df[denominator] > 0)
        ) * scale

    return df


# =====================================
# PREPARE CONTRACT DATA
# =====================================

def prepare_contracts(df):
    """Prepare contracts for before-and-after analysis."""

    df = df.copy()

    # Exclude likely rookie contracts
    df = df[
        df["draft_year"].isna()
        | (df["year_signed"] > df["draft_year"])
    ]

    # Sort contracts by annual value
    df = df.sort_values("apy", ascending=False)

    # Keep the highest-value contract per player per year
    df = df.drop_duplicates(
        subset=["gsis_id", "year_signed"]
    )

    # Create unique contract identifiers
    df = df.reset_index(drop=True)
    df["contract_id"] = df.index + 1

    return df


# =====================================
# MERGE DATASETS
# =====================================

def merge_datasets(player_stats, contracts):
    """Merge contract records with player performance."""

    # Merge using unique player identifiers
    df = contracts.merge(
        player_stats,
        left_on="gsis_id",
        right_on="player_id",
        how="inner",
        suffixes=("_contract", "_stats")
    )

    # Calculate season relative to contract signing
    df["relative_year"] = df["season"] - df["year_signed"]

    # Keep two seasons before and after signing
    df = df[df["relative_year"].isin([-2, -1, 1, 2])].copy()

    # Classify seasons as before or after signing
    df["period"] = df["relative_year"].apply(
        lambda x: "Before" if x < 0 else "After"
    )

    return df.reset_index(drop=True)


# =====================================
# FILTER ELIGIBLE CONTRACTS
# =====================================

def filter_eligible_contracts(df):
    """Keep contracts with all four required seasons."""

    # Count available seasons for each contract
    season_counts = df.groupby("contract_id")[
        "relative_year"
    ].nunique()

    # Identify contracts with all four seasons
    eligible_ids = season_counts[
        season_counts == 4
    ].index

    # Keep eligible contracts
    df = df[df["contract_id"].isin(eligible_ids)]

    return df.reset_index(drop=True)


# =====================================
# CALCULATE PERFORMANCE CHANGES
# =====================================

def calculate_performance_changes(df):
    """Compare performance before and after signing."""

    # Group observations by contract and period
    grouped = df.groupby(["contract_id", "period"])

    # Calculate average seasonal performance
    performance = grouped[
        list(PER_GAME_METRICS) + ["games"]
    ].mean()

    # Calculate efficiency using combined two-season totals
    for metric, (numerator, denominator, scale) in (
        EFFICIENCY_METRICS.items()
    ):
        numerator_total = grouped[numerator].sum(min_count=1)
        denominator_total = grouped[denominator].sum(min_count=1)

        performance[metric] = (
            numerator_total
            / denominator_total.where(denominator_total > 0)
        ) * scale

    # Convert before and after periods into columns
    performance = performance.unstack("period")

    # Flatten column names
    performance.columns = [
        f"{metric}_{period.lower()}"
        for metric, period in performance.columns
    ]

    performance = performance.reset_index()

    # Calculate changes for each performance metric
    for metric in METRICS:

        before = performance[f"{metric}_before"]
        after = performance[f"{metric}_after"]

        # Calculate absolute change
        performance[f"{metric}_change"] = after - before

        # Calculate percentage change
        # Avoid dividing by zero or negative values
        performance[f"{metric}_pct_change"] = (
            (after - before) / before.where(before > 0)
        ) * 100

    return performance


# =====================================
# CREATE FINAL DATASET
# =====================================

def create_final_dataset(df):
    """Combine contract information and performance changes."""

    # Select relevant contract information
    contract_columns = [
        "contract_id",
        "gsis_id",
        "player",
        "position_contract",
        "team",
        "year_signed",
        "years",
        "value",
        "apy",
        "guaranteed",
        "apy_cap_pct",
        "inflated_apy"
    ]

    # Keep one observation per contract
    contract_info = df[contract_columns].drop_duplicates(
        subset=["contract_id"]
    )

    # Calculate performance changes
    performance = calculate_performance_changes(df)

    # Merge contract information and performance changes
    final = contract_info.merge(
        performance,
        on="contract_id",
        how="inner",
        validate="one_to_one"
    )

    # Rename position column
    final = final.rename(
        columns={"position_contract": "position"}
    )

    return final.reset_index(drop=True)


# =====================================
# RUN ANALYSIS PIPELINE
# =====================================

if __name__ == "__main__":

    # Load and clean datasets
    player_stats = clean_player_stats(load_player_stats())
    contracts = clean_contracts(load_contracts())

    # Prepare datasets
    player_stats = prepare_player_stats(player_stats)
    contracts = prepare_contracts(contracts)

    # Merge datasets
    merged = merge_datasets(player_stats, contracts)

    # Filter eligible contracts
    eligible = filter_eligible_contracts(merged)

    # Create final analytical dataset
    final = create_final_dataset(eligible)

    # =====================================
    # EXPLORE FINAL DATASET
    # =====================================

    print("Final dataset:", final.shape)

    print("\nUnique players:")
    print(final["gsis_id"].nunique())

    print("\nContracts by position:")
    print(final["position"].value_counts())

    print("\nAvailable performance metrics:")
    print(METRICS)

    print("\nFinal dataset columns:")
    print(final.columns.tolist())

    # Display quarterback performance example
    print("\nQuarterback passing performance:")
    print(
        final[final["position"] == "QB"][
            [
                "player",
                "year_signed",
                "passing_ypg_before",
                "passing_ypg_after",
                "passing_ypg_change"
            ]
        ].head(10).round(2)
    )

    # =====================================
    # EXPORT FINAL DATASETS
    # =====================================

    # Export season-level performance data
    eligible.to_csv(
        "cache/NFL_Contract_Seasons.csv",
        index=False
    )

    # Export contract-level performance data
    final.to_csv(
        "cache/NFL_Contract_Analysis.csv",
        index=False
    )

    print("\nDatasets successfully exported!")