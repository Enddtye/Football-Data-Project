# main.py
# ------------------------------------------------------------
# FOOTBALL PIPELINE
# Steps:
# 1) Ask for league/team/season parameters
# 2) Create or validate local database
# 3) Extract raw JSON data from API
# 4) Clean and write JSON files
# 5) Insert cleaned data into SQLite database
# ------------------------------------------------------------
from scripts.create_db import database
from scripts.extract_raw import fetch_league_standings, fetch_team_standings
from scripts.clean_league_standings import load_raw as load_raw_league, clean_league_standings_for_team, write_clean as write_clean_league
from scripts.clean_team_stats import load_raw as load_raw_team, clean_team_standings, write_clean as write_clean_team
from scripts.insert_from_json import insert_team_package_from_json
from scripts.config import team_raw, standings_raw, team_clean, standings_clean
from scripts.config import DB_PATH
import sqlite3
import os

from dotenv import load_dotenv
load_dotenv()

def main():
    print("=== FOOTBALL PIPELINE ===\n")

    # === 1. user inputs ===
    league_id = int(input("Enter league ID (e.g. 61 for Ligue 1): "))
    team_id   = int(input("Enter team ID (e.g. 97 for Lorient): "))
    season    = int(input("Enter season (e.g. 2023): "))
    print()

    # === 2. create / validate database ===
    print("STEP 1: Creating database...")
    database()
    print("Database ready.\n")

    # === 3. extract raw data ===
    print("STEP 2: Extracting raw data from API...")
    fetch_league_standings(season, league_id)
    fetch_team_standings(season, team_id, league_id)
    print("Raw data saved.\n")

    # === 4. clean JSON files ===
    print("STEP 3: Cleaning JSON files...")

    # paths to raw files
    raw_team_path = team_raw(team_id, season)
    raw_league_path = standings_raw(league_id, season)

    # read and clean
    raw_team = load_raw_team(raw_team_path)
    raw_league = load_raw_league(raw_league_path)

    cleaned_team = clean_team_standings(raw_team)
    cleaned_league = clean_league_standings_for_team(raw_league, team_id)

    # save cleaned data
    write_clean_team(cleaned_team, team_id, season)
    write_clean_league(cleaned_league, league_id, season)
    print("Clean JSON written.\n")

    # === 5. insert into database ===
    print("STEP 4: Inserting data into database...")

    clean_team_path = team_clean(team_id, season)
    clean_league_path = standings_clean(league_id, season)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        insert_team_package_from_json(clean_league_path, clean_team_path, conn)
        conn.commit()
    finally:
        conn.close()

    print("Data successfully inserted.\n")
    print("Pipeline finished successfully!")

if __name__ == "__main__":
    main()
