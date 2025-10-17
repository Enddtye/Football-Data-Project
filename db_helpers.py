# db_helpers.py
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

# --- CONFIG ---
DB_PATH = "bdd/footballApi.db"
ORDER_MINUTES = ['0-15','16-30','31-45','46-60','61-75','76-90','91-105','106-120']

# --- Connection & queries ---

# Return a persistent SQLite connection for Streamlit
@st.cache_resource(show_spinner=False)
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# Run a SQL query and return a pandas DataFrame
@st.cache_data(show_spinner=False)
def query_df(sql: str, params: dict | None = None):
    return pd.read_sql_query(sql, get_conn(), params=params or {})

# --- Table shortcuts / helpers ---

# List leagues with a readable label
@st.cache_data(show_spinner=False)
def leagues():
    return query_df("""
        SELECT id_league, name_league || ' (' || country || ')' AS label
        FROM League
        ORDER BY country, name_league
    """)

# Return all teams in a given league
@st.cache_data(show_spinner=False)
def teams_in_league(league_id: int):
    return query_df("""
        SELECT DISTINCT t.id_team, t.team
        FROM Team t
        JOIN TeamSeasons ts ON ts.id_team = t.id_team
        WHERE ts.id_league = :lid
        ORDER BY t.team
    """, {"lid": league_id})

# Return available seasons for a given team and league
@st.cache_data(show_spinner=False)
def seasons_for_team_league(team_id: int, league_id: int):
    return query_df("""
        SELECT DISTINCT season
        FROM TeamSeasons
        WHERE id_team = :tid AND id_league = :lid
        ORDER BY season DESC
    """, {"tid": team_id, "lid": league_id})

# Fetch team season metadata and CleanStat
def kpis(team_id: int, season: int):
    meta = query_df("""
        SELECT ts.id_team, ts.season, ts.id_league, ts.country, ts.name_league,
               ts.rank, ts.points, ts.description, ts.form_sequence,
               t.team
        FROM TeamSeasons ts
        JOIN Team t ON t.id_team = ts.id_team
        WHERE ts.id_team = :tid AND ts.season = :s
    """, {"tid": team_id, "s": season})
    clean = query_df("""
        SELECT *
        FROM CleanStat
        WHERE id_team = :tid AND season = :s
    """, {"tid": team_id, "s": season})
    return meta, clean

# Return Home/Away/Total splits for goals and averages
def home_away_totals(team_id: int, season: int):
    gfor = query_df("""SELECT * FROM GoalForDetails WHERE id_team=:tid AND season=:s""",
                    {"tid": team_id, "s": season})
    gag  = query_df("""SELECT * FROM GoalAgainstDetails WHERE id_team=:tid AND season=:s""",
                    {"tid": team_id, "s": season})
    avgf = query_df("""SELECT * FROM AvgGoalsFor WHERE id_team=:tid AND season=:s""",
                    {"tid": team_id, "s": season})
    avga = query_df("""SELECT * FROM AvgGoalsAgainst WHERE id_team=:tid AND season=:s""",
                    {"tid": team_id, "s": season})
    return gfor, gag, avgf, avga

# Read minute-range totals/percentages from a given table
def minutes_block(table: str, team_id: int, season: int):
    return query_df(f"""
        SELECT minute_range, total, percentage
        FROM {table}
        WHERE id_team = :tid AND season = :s
        ORDER BY
          CASE minute_range
            WHEN '0-15' THEN 1 WHEN '16-30' THEN 2 WHEN '31-45' THEN 3
            WHEN '46-60' THEN 4 WHEN '61-75' THEN 5 WHEN '76-90' THEN 6
            WHEN '91-105' THEN 7 WHEN '106-120' THEN 8 ELSE 9
          END
    """, {"tid": team_id, "s": season})

# Return formations used by team for a season
def lineups(team_id: int, season: int):
    return query_df("""
        SELECT formation, played
        FROM Lineups
        WHERE id_team = :tid AND season = :s
        ORDER BY played DESC
    """, {"tid": team_id, "s": season})

# Normalize and sort a minute-range DataFrame
def prep_minutes(df, col_total_name="total"):
    import pandas as pd
    if df is None or df.empty:
        return pd.DataFrame(columns=["minute_range", col_total_name])
    out = df[["minute_range", "total"]].rename(columns={"total": col_total_name}).copy()
    out["minute_range"] = pd.Categorical(out["minute_range"], ORDER_MINUTES, ordered=True)
    return out.sort_values("minute_range")

# Render W/D/L form sequence with colored HTML letters
def color_form_sequence(seq: str) -> str:
    if not seq or seq == "—":
        return '<span style="color:gray;">—</span>'
    colors = {"W": "#00cc44", "D": "#999999", "L": "#ff3333"}
    style = "font-weight:bold; font-family:monospace; letter-spacing:2px;"
    html_letters = []
    for c in seq:
        color = colors.get(c, "#999999")
        html_letters.append(f'<span style="color:{color};{style}">{c}</span>')
    return "".join(html_letters)
