import pandas as pd

players = pd.read_csv("data/processed/players.csv")
history = pd.read_csv("data/processed/history.csv")

latest = history["round"].max()
recent = history[history["round"] > latest - 5]
previous = history[history["round"].between(latest - 9, latest - 5)]


def totals(df, prefix):
    grouped = df.groupby("player_id")[["total_points", "minutes"]].sum()
    return grouped.add_prefix(prefix)


form = totals(recent, "recent_").join(totals(previous, "previous_"), how="inner")

# only players with at least 270 minutes in both periods
form = form[(form["recent_minutes"] >= 270) & (form["previous_minutes"] >= 270)].copy()

form["recent_avg"] = form["recent_total_points"] / 5
form["change"] = (form["recent_total_points"] - form["previous_total_points"]) / 5

table = players.merge(form, left_on="id", right_index=True)
table.to_csv("data/processed/form.csv", index=False, encoding="utf-8-sig")

columns = ["web_name", "club", "position", "price", "recent_avg", "change"]

print("RISING")
print(table.sort_values("change", ascending=False).head(10)[columns].to_string(index=False))
print("\nFALLING")
print(table.sort_values("change").head(10)[columns].to_string(index=False))