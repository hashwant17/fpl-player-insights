import time

import pandas as pd
import requests

players = pd.read_csv("data/processed/players.csv")
session = requests.Session()
rows = []
failed = []

for player_id in players["id"]:
    url = f"https://fantasy.premierleague.com/api/element-summary/{player_id}/"
    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()
        for match in response.json()["history"]:
            match["player_id"] = player_id
            rows.append(match)
    except requests.RequestException as error:
        print("Failed:", player_id, error)
        failed.append(player_id)
    time.sleep(0.5)

history = pd.DataFrame(rows)
history.to_csv("data/processed/history.csv", index=False)

print("Rows:", len(history))
print("Players:", history["player_id"].nunique())
print("Failed:", len(failed))