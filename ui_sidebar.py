# ui_sidebar.py
from pathlib import Path
import streamlit as st
from db_helpers import leagues, teams_in_league, seasons_for_team_league, DB_PATH

# Render left sidebar and return (league_id, team_id, season, team_name)
def select_filters():
    st.sidebar.header("Filters")

    # Guard: database must exist locally
    if not Path(DB_PATH).exists():
        st.sidebar.error("Database not found: bdd/footballApi.db — run the pipeline first.")
        st.stop()

    # List leagues
    leagues_df = leagues()
    if leagues_df.empty:
        st.sidebar.warning("No league in the database.")
        st.stop()

    # Select league
    league_options = leagues_df["label"].tolist()
    selected_label = st.sidebar.selectbox("League", league_options, index=0)
    league_id = int(leagues_df.loc[leagues_df["label"] == selected_label, "id_league"].iloc[0])

    # List teams for the league
    teams_df = teams_in_league(league_id)
    if teams_df.empty:
        st.sidebar.warning("No team for this league.")
        st.stop()

    # Select team
    team_label = st.sidebar.selectbox("Team", teams_df["team"].tolist(), index=0)
    team_id = int(teams_df.loc[teams_df["team"] == team_label, "id_team"].iloc[0])

    # List seasons for (team, league)
    seasons_df = seasons_for_team_league(team_id, league_id)
    if seasons_df.empty:
        st.sidebar.warning("No season for this (league, team).")
        st.stop()

    # Select season
    season = st.sidebar.selectbox("Season", seasons_df["season"].tolist(), index=0)
    st.sidebar.caption("Data read from local SQLite database.")

    return league_id, team_id, int(season), team_label
