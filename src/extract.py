import requests

URL = "https://fantasy.premierleague.com/api/bootstrap-static/"

response = requests.get(URL, timeout=30)
response.raise_for_status()
data = response.json()

print(data.keys())
print("Players:", len(data["elements"]))
print("Teams:", len(data["teams"]))