import pandas as pd
from typing import List, Dict
from difficulty_model import predict_difficulty

MODULES_PATH = "data/modules.csv"

def load_modules():
    return pd.read_csv(MODULES_PATH)

def parse_prereq(prereq_str: str):
    if pd.isna(prereq_str) or prereq_str == "":
        return []
    return prereq_str.split("|")

def recommend_learning_path(
    goal_track: str,
    known_modules: List[str],
    microtest_score: int,
    max_weeks: int = 6,
    hours_per_week: int = 10
) -> Dict:
    modules_df = load_modules()
    track_df = modules_df[modules_df["track"] == goal_track].copy()

    track_df["prereq_list"] = track_df["prerequisites"].apply(parse_prereq)

    selected = []
    total_hours = 0
    max_hours = max_weeks * hours_per_week
    completed = set(known_modules)

    # Use ML to suggest difficulty level band
    suggested_level = predict_difficulty(microtest_score)

    # Filter or bias modules around suggested difficulty (but still allow others)
    track_df["difficulty_bias"] = (track_df["difficulty"] - suggested_level).abs()
    track_df = track_df.sort_values(by=["difficulty_bias", "difficulty", "est_hours"])

    while True:
        added_any = False
        for _, row in track_df.iterrows():
            mid = row["module_id"]
            if mid in completed or mid in [m["module_id"] for m in selected]:
                continue

            prereqs = row["prereq_list"]
            if not all(p in completed or p in [m["module_id"] for m in selected] for p in prereqs):
                continue

            if total_hours + row["est_hours"] > max_hours:
                continue

            selected.append({
                "module_id": mid,
                "module_name": row["module_name"],
                "difficulty": int(row["difficulty"]),
                "est_hours": int(row["est_hours"]),
                "prerequisites": prereqs,
                "resources": row.get("resources", "")
            })
            total_hours += int(row["est_hours"])
            added_any = True

        if not added_any:
            break

    week_plans = []
    cur_week = 1
    cur_week_hours = 0

    for mod in selected:
        if cur_week > max_weeks:
            break
        if cur_week_hours + mod["est_hours"] > hours_per_week and cur_week < max_weeks:
            cur_week += 1
            cur_week_hours = 0
        week_plans.append({
            "week": cur_week,
            **mod
        })
        cur_week_hours += mod["est_hours"]

    return {
        "goal_track": goal_track,
        "weeks": max_weeks,
        "hours_per_week": hours_per_week,
        "total_planned_hours": total_hours,
        "plan": week_plans,
        "suggested_difficulty_level": suggested_level
    }
