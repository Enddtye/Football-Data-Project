from scripts.config import team_raw, standings_raw, API_KEY
import json 
import http.client

# write JSON to disk
def save_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# fetch team statistics and save raw JSON
def fetch_team_standings(season, team_id, league_id):
    conn = http.client.HTTPSConnection("v3.football.api-sports.io")
    headers = {
        'x-rapidapi-host': "v3.football.api-sports.io",
        'x-rapidapi-key': API_KEY
    }
    # GET /teams/statistics
    conn.request("GET", f"/teams/statistics?season={season}&team={team_id}&league={league_id}", headers=headers)
    res = conn.getresponse() 
    data = json.loads(res.read().decode("utf-8"))
    save_json(data, team_raw(team_id, season))
    print("Raw team file created:", data)

# fetch league standings and save raw JSON
def fetch_league_standings(season, league_id):
    conn = http.client.HTTPSConnection("v3.football.api-sports.io")
    headers = {
        'x-rapidapi-host': "v3.football.api-sports.io",
        'x-rapidapi-key': API_KEY
    }
    # GET /standings
    conn.request("GET", f"/standings?league={league_id}&season={season}", headers=headers)
    res = conn.getresponse()
    data = json.loads(res.read().decode("utf-8"))
    save_json(data, standings_raw(league_id, season))
    print("Raw league file created:", data)
