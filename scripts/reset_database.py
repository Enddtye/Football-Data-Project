import sqlite3
def truncate_all():
    # open the DB
    db = sqlite3.connect("bdd/footballApi.db")
    cur = db.cursor()

    # enable foreign keys (CASCADE)
    cur.execute("PRAGMA foreign_keys = ON;")

    try:
        # 1) delete pivot table → CASCADE to children
        cur.execute("DELETE FROM TeamSeasons;")

        # 2) reference tables
        cur.execute("DELETE FROM League;")
        cur.execute("DELETE FROM Team;")

        db.commit()
        print(" All data has been deleted.")
    except Exception as e:
        db.rollback()
        print(" Error during deletion :", e)
    finally:
        db.close()
