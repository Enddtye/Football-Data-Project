from scripts.config import team_clean
import json 
# load raw JSON file
def load_raw(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data
# longest consecutive target (W/D/L) in a form string
def longest_streak(seq: str, target: str) -> str:
    if not seq:
        return f"0{target}"
    max_len = 0
    current_len = 0
    for c in seq:
        if c == target:
            current_len += 1
            max_len = max(max_len, current_len)
        else:
            current_len = 0 
        
    return f"{max_len}{target}"
# sum all cards inside a minute block dict   
def all_cards(block: dict):
    sum_cards = 0
    for minute,stats in block.items():
        total = stats.get("total")
        if minute == "":
            continue
        if total is None:
            continue
        sum_cards = sum_cards + total
    return sum_cards
# normalize minute block: keep total and percentage (strip '%')  
def clean_minute_block(block: dict) -> dict:
    clean_block = {}

    for minute, stats in block.items():
        total = stats.get("total")
        percentage = stats.get("percentage")
        if minute == "":
            continue
        if percentage is not None:
            percentage = float(percentage[:-1]) 
        else:
            percentage = None

        clean_block[minute] = {
            "total": total,
            "percentage": percentage
        }

    return clean_block
# build cleaned dict for one team/season   
def clean_team_standings(raw):
    #  Extract useful parts
    id_team = raw.get("parameters",{}).get("team",None)
    id_league = raw.get("parameters",{}).get("league",None)
    team = raw.get("response", {}).get("team", {}).get("name", "Unknown")
    name_league = raw.get("response", {}).get("league", {}).get("name", "Unknown")
    season = raw.get("response", {}).get("league", {}).get("season")
    country = raw.get("response",{}).get("league",{}).get("country","Unknown")
    form_str = (raw.get("response", {}).get("form")) or ""
    lineups = raw.get("response", {}).get("lineups", [])
    match_played = raw.get("response",{}).get("fixtures",{}).get("played",{}).get("total",0)
    goals_for_details = raw.get("response", {}).get("goals", {}).get("for", {}).get("total", {})
    goals_against_details = raw.get("response", {}).get("goals", {}).get("against", {}).get("total", {})

    avg_goals_for = raw.get("response", {}).get("goals", {}).get("for", {}).get("average", {})
    avg_goals_against = raw.get("response", {}).get("goals", {}).get("against", {}).get("average", {})

    goals_for_by_minute = raw.get("response", {}).get("goals", {}).get("for", {}).get("minute", {})
    goals_against_by_minute = raw.get("response", {}).get("goals", {}).get("against", {}).get("minute", {})

    # Yellow cards and Red cards
    yellow_cards_by_minute = raw.get("response",{}).get("cards",{}).get("yellow",{})
    red_cards_by_minute = raw.get("response",{}).get("cards",{}).get("red",{})

    #all cards
    all_cards_yellow = all_cards(yellow_cards_by_minute)   
    all_cards_red = all_cards(red_cards_by_minute)
    # match/cards
    match_yellow_cards = round(all_cards_yellow/match_played,3)if match_played else 0.0
    match_red_cards = round(all_cards_red/match_played,3)if match_played else 0.0
    # Most used formation
    most_used = max(lineups, key=lambda x: x.get("played", 0)) if lineups else None
    most_used_formation = most_used.get("formation") if most_used else None
    most_used_played = most_used.get("played") if most_used else 0

    # Goals totals & difference
    goals_for_total = goals_for_details.get("total", 0)
    goals_against_total = goals_against_details.get("total", 0)
    goal_difference = goals_for_total - goals_against_total


    #  Clean form (keep only W/D/L)
    clean_form = "".join([c for c in form_str if c in ["W", "D", "L"]])

    #  Count form (W/D/L)
    count_W = clean_form.count("W")
    count_D = clean_form.count("D")
    count_L = clean_form.count("L")

    # Last five form
    last5 = clean_form[-5:] if clean_form else ""

    #  Longest Streak  
    longest_streak_Win = longest_streak(clean_form,"W")
    longest_streak_Draw = longest_streak(clean_form,"D")
    longest_streak_Loss = longest_streak(clean_form,"L")
    # convert float
    avg_for= {k: float(v) for k, v in avg_goals_for.items() if v is not None}
    avg_against = {k: float(v) for k, v in avg_goals_against.items() if v is not None}

    avg_for_total = avg_for.get("total",None)
    avg_against_total = avg_against.get("total",None)

    # convert 

    goals_for_minute_clean = clean_minute_block(goals_for_by_minute)
    goals_against_minute_clean = clean_minute_block(goals_against_by_minute)
    yellow_cards_minute_clean = clean_minute_block(yellow_cards_by_minute)
    red_cards_minute_clean = clean_minute_block(red_cards_by_minute)
        
    # . Build clean dictionary
    clean_data = {
        "id_team": id_team,
        "id_league" : id_league,
        "team": team,
        "name_league" : name_league,
        "season": season,
        "country":country,
        "form_sequence": clean_form,
        "last_5_form" : last5,
        "longest_streak_win": longest_streak_Win,
        "longest_streak_draw": longest_streak_Draw,
        "longest_streak_loss": longest_streak_Loss,
        "most_used_formation": most_used_formation,
        "most_used_formation_played": most_used_played,
        "all_cards_yellow": all_cards_yellow,
        "all_cards_red": all_cards_red,
        "match_yellow_cards":match_yellow_cards,
        "match_red_cards": match_red_cards,
        "avg_for_total":avg_for_total,
        "avg_against_total":avg_against_total,

        "goals_for_total": goals_for_total,
        "goals_against_total": goals_against_total,
        "goal_difference": goal_difference,
        
        "count_form_win" : count_W,
        "count_form_draw":count_D,
        "count_form_loss":count_L,
        "lineups": lineups,
        "goals_for_details": goals_for_details,
        "goals_against_details": goals_against_details,
        "avg_goals_for": avg_for,
        "avg_goals_against": avg_against,
        "goals_for_minute_clean": goals_for_minute_clean,
        "goals_against_minute_clean": goals_against_minute_clean,
        "yellow_cards_minute_clean": yellow_cards_minute_clean,
        "red_cards_minute_clean": red_cards_minute_clean
    }

    return clean_data
# save cleaned team stats using config path
def write_clean(data, team_id, season):
    """Save cleaned team stats JSON using the config shortcut path."""
    if not data:
        print("No data to write.")
        return

    path = team_clean(team_id, season)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Clean team file created: {path}")