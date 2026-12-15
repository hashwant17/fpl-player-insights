import pandas as pd

players = pd.read_csv("data/processed/players.csv")
history = pd.read_csv("data/processed/history.csv")

stats = ["minutes", "goals_scored", "expected_goals"]
season = history.groupby("player_id")[stats].sum()

# only players with at least 450 minutes and some real chances
season = season[(season["minutes"] >= 450) & (season["expected_goals"] >= 2)].copy()
season["goals_minus_xg"] = (season["goals_scored"] - season["expected_goals"]).round(2)

table = players[["id", "web_name", "club", "position", "price"]].merge(
    season, left_on="id", right_index=True
)
table.to_csv("data/processed/xg.csv", index=False, encoding="utf-8-sig")

columns = ["web_name", "club", "goals_scored", "expected_goals", "goals_minus_xg"]

print("SCORING ABOVE xG")
print(table.sort_values("goals_minus_xg", ascending=False).head(10)[columns].to_string(index=False))
print("\nSCORING BELOW xG")
print(table.sort_values("goals_minus_xg").head(10)[columns].to_string(index=False))