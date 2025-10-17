import sqlite3

def delete_team(team_id):
    # connect + enable foreign keys (for CASCADE)
    db = sqlite3.connect("bdd/footballApi.db")
    cursor = db.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # delete all data for the given team_id
    cursor.execute("DELETE FROM Lineups WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM GoalsForMinute WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM GoalsAgainstMinute WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM YellowCardsMinute WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM RedCardsMinute WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM AvgGoalsFor WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM AvgGoalsAgainst WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM goalForDetails WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM goalAgainstDetails WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM CleanStat WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM TeamSeasons WHERE id_team = ?", (team_id,))
    cursor.execute("DELETE FROM Team WHERE id_team = ?", (team_id,))

    # commit & close
    db.commit()
    db.close()

    print(f"Team {team_id} data deleted successfully!")
