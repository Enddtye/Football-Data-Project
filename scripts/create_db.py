import sqlite3

def database():
  # 1) connect + enable foreign keys
  db = sqlite3.connect("bdd/footballApi.db")
  cursor = db.cursor()
  cursor.execute("PRAGMA foreign_keys = ON;")

  # =========================
  # REFERENCE TABLES
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS Team (
    id_team INTEGER PRIMARY KEY,
    team    TEXT NOT NULL
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS League (
    id_league    INTEGER PRIMARY KEY,
    country      TEXT NOT NULL,
    name_league  TEXT NOT NULL,
    UNIQUE(country, name_league)
  );
  """)

  # =========================
  # PIVOT: TeamSeasons (one row per team & season)
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS TeamSeasons (
    id_team      INTEGER NOT NULL,
    season       INTEGER NOT NULL,          
    id_league    INTEGER,
    country      TEXT,
    name_league  TEXT,
    rank         INTEGER,
    points       INTEGER,
    description  TEXT,
    form_sequence TEXT,

    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team)   REFERENCES Team(id_team)
      ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (id_league) REFERENCES League(id_league)
      ON UPDATE CASCADE ON DELETE SET NULL
  );
  """)

  # =========================
  # CLEAN TABLE — CleanStat
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS CleanStat (
    id_team  INTEGER NOT NULL,
    season   INTEGER NOT NULL,
    
    last_5_form          TEXT,
    longest_streak_win   TEXT,
    longest_streak_draw  TEXT,
    longest_streak_loss  TEXT,
    count_form_win       INTEGER,
    count_form_draw      INTEGER,
    count_form_loss      INTEGER,

    all_cards_yellow     INTEGER,
    all_cards_red        INTEGER,
    match_yellow_cards   REAL,
    match_red_cards      REAL,

    most_used_formation         TEXT,
    most_used_formation_played  INTEGER,

    goals_for_total         INTEGER,
    goals_against_total     INTEGER,
    avg_goals_for_total     REAL,
    avg_goals_against_total REAL,

    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  # =========================
  # DETAILS: Home / Away / Total
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS GoalForDetails (
    id_team INTEGER NOT NULL,
    season  INTEGER NOT NULL,
    home INTEGER, 
    away INTEGER, 
    total INTEGER,
    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS GoalAgainstDetails (
    id_team INTEGER NOT NULL,
    season  INTEGER NOT NULL,
    home INTEGER, 
    away INTEGER, 
    total INTEGER,
    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS AvgGoalsFor (
    id_team INTEGER NOT NULL,
    season  INTEGER NOT NULL,
    home REAL, 
    away REAL, 
    total REAL,
    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS AvgGoalsAgainst (
    id_team INTEGER NOT NULL,
    season  INTEGER NOT NULL,
    home REAL, 
    away REAL, 
    total REAL,
    PRIMARY KEY (id_team, season),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  # =========================
  # DETAILS: Goals & cards by minute
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS GoalsForMinute (
    id_team      INTEGER NOT NULL,
    season       INTEGER NOT NULL,
    minute_range TEXT    NOT NULL,   
    total        INTEGER,
    percentage   REAL,
    PRIMARY KEY (id_team, season, minute_range),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS GoalsAgainstMinute (
    id_team      INTEGER NOT NULL,
    season       INTEGER NOT NULL,
    minute_range TEXT    NOT NULL,
    total        INTEGER,
    percentage   REAL,
    PRIMARY KEY (id_team, season, minute_range),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS YellowCardsMinute (
    id_team      INTEGER NOT NULL,
    season       INTEGER NOT NULL,
    minute_range TEXT    NOT NULL,
    total        INTEGER,
    percentage   REAL,
    PRIMARY KEY (id_team, season, minute_range),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  cursor.execute("""
  CREATE TABLE IF NOT EXISTS RedCardsMinute (
    id_team      INTEGER NOT NULL,
    season       INTEGER NOT NULL,
    minute_range TEXT    NOT NULL,
    total        INTEGER,
    percentage   REAL,
    PRIMARY KEY (id_team, season, minute_range),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  # =========================
  # DETAILS: Lineups (1-N)
  # =========================
  cursor.execute("""
  CREATE TABLE IF NOT EXISTS Lineups (
    id_team   INTEGER NOT NULL,
    season    INTEGER NOT NULL,
    formation TEXT    NOT NULL,
    played    INTEGER NOT NULL,
    PRIMARY KEY (id_team, season, formation),
    FOREIGN KEY (id_team, season) REFERENCES TeamSeasons(id_team, season)
      ON UPDATE CASCADE ON DELETE CASCADE
  );
  """)

  # =========================
  # COMMIT & CLOSE
  # =========================
  db.commit()
  db.close()
  print("Database created successfully!")
