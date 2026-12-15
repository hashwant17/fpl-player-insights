import pandas as pd

history = pd.read_csv("data/processed/history.csv")

# one row per player per gameweek (handles double gameweeks)
gw = history.groupby(["player_id", "round"], as_index=False)[["total_points", "minutes"]].sum()
gw = gw.sort_values(["player_id", "round"])
by_player = gw.groupby("player_id")

# shift(1) means: only use matches BEFORE the one being predicted
gw["last5_avg"] = by_player["total_points"].transform(lambda s: s.shift(1).rolling(5).mean())
gw["season_avg"] = by_player["total_points"].transform(lambda s: s.shift(1).expanding().mean())
gw["recent_minutes"] = by_player["minutes"].transform(lambda s: s.shift(1).rolling(5).sum())

test = gw[gw["recent_minutes"] >= 270].dropna()

print("Predictions tested:", len(test))
for model in ["last5_avg", "season_avg"]:
    error = (test[model] - test["total_points"]).abs().mean()
    print(model, "average error:", round(error, 3))