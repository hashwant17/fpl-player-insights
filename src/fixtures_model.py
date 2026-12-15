import numpy as np
import pandas as pd

players = pd.read_csv("data/processed/players.csv")[["id", "position"]]
history = pd.read_csv("data/processed/history.csv")

df = history.merge(players, left_on="player_id", right_on="id")
df = df.sort_values(["player_id", "kickoff_time"])
by_player = df.groupby("player_id")

# baseline inputs, using only matches BEFORE the one being predicted
df["season_avg"] = by_player["total_points"].transform(lambda s: s.shift(1).expanding().mean())
df["recent_minutes"] = by_player["minutes"].transform(lambda s: s.shift(1).rolling(5).sum())

# how many points each opponent has conceded to each position, before each round
played = df[df["minutes"] >= 60]
opp = played.groupby(["opponent_team", "position", "round"], as_index=False).agg(
    points=("total_points", "sum"), n=("total_points", "count")
)
opp = opp.sort_values(["opponent_team", "position", "round"])
g = opp.groupby(["opponent_team", "position"])
opp["cum_points"] = g["points"].transform(lambda s: s.cumsum().shift(1))
opp["cum_n"] = g["n"].transform(lambda s: s.cumsum().shift(1))
opp["opp_avg"] = np.where(opp["cum_n"] >= 10, opp["cum_points"] / opp["cum_n"], np.nan)
# compare each opponent with the average opponent that round
opp["opp_diff"] = opp["opp_avg"] - opp.groupby(["position", "round"])["opp_avg"].transform("mean")

df = df.merge(
    opp[["opponent_team", "position", "round", "opp_diff"]],
    on=["opponent_team", "position", "round"],
    how="left",
)

test = df[df["recent_minutes"] >= 270].dropna(subset=["season_avg", "opp_diff"]).copy()
test["was_home"] = test["was_home"].astype(int)
test["residual"] = test["total_points"] - test["season_avg"]

# train on earlier gameweeks, test on the last 5
cutoff = test["round"].max() - 5
train = test[test["round"] <= cutoff]
valid = test[test["round"] > cutoff]


def features(d):
    return np.column_stack([np.ones(len(d)), d["was_home"], d["opp_diff"]])


coef, *_ = np.linalg.lstsq(features(train), train["residual"], rcond=None)
valid = valid.assign(new_pred=valid["season_avg"] + features(valid) @ coef)

print("Train rows:", len(train), "| Test rows:", len(valid))
print("Extra points for playing at home:", round(coef[1], 3))
print("Points per unit of opponent weakness:", round(coef[2], 3))

base_error = (valid["season_avg"] - valid["total_points"]).abs().mean()
new_error = (valid["new_pred"] - valid["total_points"]).abs().mean()
print("season_avg error:", round(base_error, 3))
print("with home + opponent error:", round(new_error, 3))