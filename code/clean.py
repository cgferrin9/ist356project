# =====================================
# IMPORT LIBRARIES
# =====================================

import pandas as pd
from acquire import load_player_stats, load_contracts


# =====================================
# DEFINE CONSTANTS
# =====================================

# Offensive skill positions included in the analysis
POSITIONS = ["QB", "RB", "WR", "TE"]


# =====================================
# CLEAN PLAYER STATISTICS
# =====================================

def clean_player_stats(df):
    """Filter player statistics to relevant positions,
    seasons, and performance metrics."""

    # Select relevant columns
    columns = [
        "player_id",
        "player_display_name",
        "position",
        "season",
        "recent_team",
        "games",
        "completions",
        "attempts",
        "passing_yards",
        "passing_tds",
        "passing_interceptions",
        "passing_epa",
        "carries",
        "rushing_yards",
        "rushing_tds",
        "rushing_epa",
        "receptions",
        "targets",
        "receiving_yards",
        "receiving_tds",
        "receiving_epa",
        "fantasy_points",
        "fantasy_points_ppr"
    ]

    # Filter to desired positions
    df = df[df["position"].isin(POSITIONS)]

    # Filter to the 2016-2025 seasons
    df = df[df["season"].between(2016, 2025)]

    # Keep regular-season statistics only
    df = df[df["season_type"] == "REG"]

    # Remove unnecessary columns
    df = df[columns]

    # Reset the index
    return df.reset_index(drop=True)


# =====================================
# CLEAN CONTRACT DATA
# =====================================

def clean_contracts(df):
    """Filter historical NFL contracts and remove
    missing player IDs and duplicate records."""

    # Select relevant columns
    columns = [
        "gsis_id",
        "player",
        "position",
        "team",
        "year_signed",
        "years",
        "value",
        "apy",
        "guaranteed",
        "apy_cap_pct",
        "inflated_value",
        "inflated_apy",
        "draft_year",
        "date_of_birth"
    ]

    # Filter to desired positions
    df = df[df["position"].isin(POSITIONS)]

    # Filter to contracts signed between 2018 and 2023
    df = df[df["year_signed"].between(2018, 2023)]

    # Remove unnecessary columns
    df = df[columns]

    # Remove records with missing player IDs
    df = df.dropna(subset=["gsis_id"])

    # Remove duplicate contract records
    df = df.drop_duplicates()

    # Remove contracts with missing salary information
    df = df.dropna(subset=["apy", "apy_cap_pct"])

    # Remove contracts with no monetary value
    df = df[df["apy"] > 0]

    # Reset the index
    return df.reset_index(drop=True)


# =====================================
# CHECK DATA QUALITY
# =====================================

def check_data_quality(player_stats, contracts):
    """Identify remaining missing values and duplicates."""

    # Check missing player IDs
    print("\nMissing player IDs:")
    print(player_stats["player_id"].isna().sum())

    # Check missing contract IDs
    print("\nMissing contract IDs:")
    print(contracts["gsis_id"].isna().sum())

    # Check duplicate player-season records
    print("\nDuplicate player-season records:")
    print(
        player_stats.duplicated(
            subset=["player_id", "season"]
        ).sum()
    )

    # Check duplicate contract records
    print("\nDuplicate contract records:")
    print(contracts.duplicated().sum())

    # Check missing contract values
    print("\nMissing contract values:")
    print(contracts[["apy", "apy_cap_pct"]].isna().sum())

    # Check missing draft years
    print("\nMissing draft years:")
    print(contracts["draft_year"].isna().sum())


# =====================================
# EXPLORE CLEANED DATA
# =====================================

if __name__ == "__main__":

    # Load and clean both datasets
    player_stats = clean_player_stats(load_player_stats())
    contracts = clean_contracts(load_contracts())

    # Display dimensions of cleaned datasets
    print("Cleaned player stats:", player_stats.shape)
    print("Cleaned contracts:", contracts.shape)

    # Display player observations by position
    print("\nPlayer positions:")
    print(player_stats["position"].value_counts())

    # Display contract observations by position
    print("\nContract positions:")
    print(contracts["position"].value_counts())

    # Display contracts by signing year
    print("\nContracts by signing year:")
    print(contracts["year_signed"].value_counts().sort_index())

    # Check data quality
    check_data_quality(player_stats, contracts)

    # Display contract values by position
    print("\nContract value summary:")
    print(contracts.groupby("position")["apy"].describe())

    # Display the 10 largest contracts by annual value
    print("\nTop 10 contracts:")
    print(
        contracts.nlargest(10, "apy")[
            ["player", "position", "year_signed", "apy"]
        ]
    )