def insert_team_package_from_json(path_standing: str, path_team: str, conn):
    import json
    import sqlite3

    def _load(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
        
    try:
        standing = _load(path_standing)   
        team = _load(path_team)
        
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # =========================
        # TABLE Team
        # =========================
        cursor.execute(
            "INSERT OR IGNORE INTO Team (id_team, team) VALUES (?, ?)",
            (int(team["id_team"]), team["team"])
        )

        # =========================
        # TABLE League
        # =========================
        cursor.execute(
            "INSERT OR IGNORE INTO League (id_league, country, name_league) VALUES (?, ?, ?)",
            (int(standing["id_league"]), standing["country"], standing["name_league"])
        )

        # =========================
        # TABLE TeamSeasons
        # =========================
        cursor.execute("INSERT OR REPLACE INTO TeamSeasons(id_team, season, id_league, country, name_league, rank, points, description, form_sequence)VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                int(team["id_team"]),
                int(team["season"]),
                int(team["id_league"]),
                team["country"],
                team["name_league"],
                int(standing["rank"]),          
                int(standing["points"]),        
                standing.get("description"),    
                team.get("form_sequence")   
            )
        )
        # =========================
        # TABLE CleanStat
        # =========================
        cursor.execute("INSERT OR REPLACE INTO CleanStat(id_team, season, last_5_form, longest_streak_win, longest_streak_draw, longest_streak_loss, count_form_win, count_form_draw,count_form_loss, all_cards_yellow, all_cards_red, match_yellow_cards, match_red_cards, most_used_formation, most_used_formation_played, goals_for_total, goals_against_total, avg_goals_for_total, avg_goals_against_total) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                int(team["id_team"]),
                int(team["season"]),
                team["last_5_form"],
                team["longest_streak_win"],
                team["longest_streak_draw"],
                team["longest_streak_loss"],
                team["count_form_win"],
                team["count_form_draw"],
                team["count_form_loss"],
                team["all_cards_yellow"],
                team["all_cards_red"],
                team["match_yellow_cards"],
                team["match_red_cards"],
                team["most_used_formation"],
                team["most_used_formation_played"],
                team["goals_for_details"]["total"],
                team["goals_against_details"]["total"],
                team["avg_goals_for"]["total"],
                team["avg_goals_against"]["total"]
            )
            
        )
        # =========================
        # DETAILS : Home / Away / Total
        # =========================
        cursor.execute("INSERT OR REPLACE INTO GoalForDetails(id_team,season,home,away,total)VALUES(?,?,?,?,?)",
            (
                    int(team["id_team"]),
                    int(team["season"]),
                    team["goals_for_details"]["home"],
                    team["goals_for_details"]["away"],
                    team["goals_for_details"]["total"]
            )
        )
        
        cursor.execute("INSERT OR REPLACE INTO GoalAgainstDetails(id_team,season,home,away,total)VALUES(?,?,?,?,?)",
            (
                    int(team["id_team"]),
                    int(team["season"]),
                    team["goals_against_details"]["home"],
                    team["goals_against_details"]["away"],
                    team["goals_against_details"]["total"]
            )
        )
        
        cursor.execute("INSERT OR REPLACE INTO AvgGoalsFor (id_team,season,home,away,total)VALUES(?,?,?,?,?)",
            (
                    int(team["id_team"]),
                    int(team["season"]),
                    team["avg_goals_for"]["home"],
                    team["avg_goals_for"]["away"],
                    team["avg_goals_for"]["total"]
            )
        )
        
        cursor.execute("INSERT OR REPLACE INTO AvgGoalsAgainst(id_team,season,home,away,total)VALUES(?,?,?,?,?)",
            (
                    int(team["id_team"]),
                    int(team["season"]),
                    team["avg_goals_against"]["home"],
                    team["avg_goals_against"]["away"],
                    team["avg_goals_against"]["total"]
            )
        )
        
        # =========================
        # DETAILS : goals & cards by minute
        # =========================
        for mr, obj in team["goals_for_minute_clean"].items():
            cursor.execute(
                "INSERT OR REPLACE INTO GoalsForMinute (id_team,season,minute_range,total,percentage) VALUES (?,?,?,?,?)",
                (int(team["id_team"]), int(team["season"]), mr, obj["total"], obj["percentage"])
            )
        
        for mr, obj in team["goals_against_minute_clean"].items():
            cursor.execute(
                "INSERT OR REPLACE INTO GoalsAgainstMinute (id_team,season,minute_range,total,percentage) VALUES (?,?,?,?,?)",
                (int(team["id_team"]), int(team["season"]), mr, obj["total"], obj["percentage"])
            )

        for mr, obj in team["yellow_cards_minute_clean"].items():
            cursor.execute(
                "INSERT OR REPLACE INTO YellowCardsMinute (id_team,season,minute_range,total,percentage) VALUES (?,?,?,?,?)",
                (int(team["id_team"]), int(team["season"]), mr, obj["total"], obj["percentage"])
            )

        for mr, obj in team["red_cards_minute_clean"].items():
            cursor.execute(
                "INSERT OR REPLACE INTO RedCardsMinute (id_team,season,minute_range,total,percentage) VALUES (?,?,?,?,?)",
                (int(team["id_team"]), int(team["season"]), mr, obj["total"], obj["percentage"])
            )

        # =========================
        # DETAILS : Lineups (1-N)
        # =========================
        for lu in team["lineups"]:
            cursor.execute(
                "INSERT OR REPLACE INTO Lineups (id_team,season,formation,played) VALUES (?,?,?,?)",
                (int(team["id_team"]), int(team["season"]), lu["formation"], lu["played"])
            )
            
        # --- after all INSERTs ...
        print("Data inserted successfully!")

    except sqlite3.IntegrityError as e:
        print("Integrity error:", e)
        raise

    except Exception as e:
        print("Error during insertion:", e)
        raise
