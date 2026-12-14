import pandas as pd
import requests

player_id = 411
url = f"https://fantasy.premierleague.com/api/element-summary/{player_id}/"

response = requests.get(url, timeout=30)
response.raise_for_status()
data = response.json()

history = pd.DataFrame(data["history"])

columns = [
    "round", "minutes", "total_points",
    "expected_goals", "expected_assists", "value",
]
print(history[columns].tail(5).to_string(index=False))