import os
# scripts/config.py
"""
Config: API key + main paths + filename shortcuts.
IDs (league, team, season) are asked in main.py.
"""

# === API CONFIG ===
API_KEY = os.getenv("FOOTBALL_API_KEY", "") 

# === PATHS ===
DB_PATH  = "bdd/footballApi.db"
RAW_DIR  = "data/raw"
CLEAN_DIR = "data/clean"

# === STANDINGS (league-season level) ===
def standings_raw(league_id: int, season: int) -> str:
    """Ex: data/raw/standings_raw_61_2023.json"""
    return f"{RAW_DIR}/standings_raw_{league_id}_{season}.json"

def standings_clean(league_id: int, season: int) -> str:
    """Ex: data/clean/standings_clean_61_2023.json"""
    return f"{CLEAN_DIR}/standings_clean_{league_id}_{season}.json"

# === TEAM STATS (team-season level) ===
def team_raw(team_id: int, season: int) -> str:
    """Ex: data/raw/team_stats_raw_60_2023.json"""
    return f"{RAW_DIR}/team_stats_raw_{team_id}_{season}.json"

def team_clean(team_id: int, season: int) -> str:
    """Ex: data/clean/team_stats_clean_60_2023.json"""
    return f"{CLEAN_DIR}/team_stats_clean_{team_id}_{season}.json"
