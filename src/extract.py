import requests
import os
import pandas as pd

URL = "https://fantasy.premierleague.com/api/bootstrap-static/"

response = requests.get(URL, timeout=30)
response.raise_for_status()
data = response.json()

print(data.keys())
print("Players:", len(data["elements"]))
print("Teams:", len(data["teams"]))

teams = {t["id"]: t["name"] for t in data["teams"]}
positions = {p["id"]: p["singular_name_short"] for p in data["element_types"]}

df = pd.DataFrame(data["elements"])
df["club"] = df["team"].map(teams)
df["position"] = df["element_type"].map(positions)
df["price"] = df["now_cost"] / 10

columns = [
    "id", "web_name", "club", "position", "price", "total_points",
    "form", "expected_goals", "expected_assists", "selected_by_percent",
]
df = df[columns]

number_columns = ["form", "expected_goals", "expected_assists", "selected_by_percent"]
df[number_columns] = df[number_columns].apply(pd.to_numeric)

os.makedirs("data/processed", exist_ok=True)
df.to_csv("data/processed/players.csv", index=False, encoding="utf-8-sig")

print(df.sort_values("total_points", ascending=False).head(10).to_string(index=False))