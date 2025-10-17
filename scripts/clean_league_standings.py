from scripts.config import standings_clean
import json 

# load raw JSON file
def load_raw(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

# clean league standings and keep only the given team
def clean_league_standings_for_team(raw, team_id: int):
    try:
        league = raw["response"][0]["league"]
        league_id = league["id"]
        name_league = league["name"]
        country = league["country"]
        season = league["season"]

        standings = league["standings"][0]

        for row in standings:
            if row["team"]["id"] == team_id:
                return {
                    "country": country,
                    "name_league": name_league,
                    "id_league": league_id,
                    "team": row["team"]["name"],
                    "id_team": row["team"]["id"],
                    "season": season,
                    "rank": row["rank"],
                    "points": row["points"],
                    "description": row.get("description")
                }

        print(f" Team id {team_id} not found.")
        return None

    except Exception as e:
        print(f" Error while cleaning standings: {e}")
        return None

# save cleaned JSON using config path (3 args)
def write_clean(data, league_id, season):
    if not data:
        print("No data to write.")
        return

    path = standings_clean(league_id, season)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("Clean team file created:", data)
