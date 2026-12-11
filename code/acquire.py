import pandas as pd


def load_player_stats():
    """Load historical NFL player performance data."""
    return pd.read_csv("cache/NFL_Player_Stats.csv", low_memory=False)


def load_contracts():
    """Load historical NFL contract data."""
    return pd.read_csv("cache/NFL_Contracts.csv", low_memory=False)


if __name__ == "__main__":
    player_stats = load_player_stats()
    contracts = load_contracts()

    print("Player stats:", player_stats.shape)
    print("Contracts:", contracts.shape)