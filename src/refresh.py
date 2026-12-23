import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

BASE = "https://fantasy.premierleague.com/api"
PROCESSED = Path("data/processed")
RAW = Path("data/raw")
session = requests.Session()


def get_json(url, retries=3):
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            if attempt == retries:
                raise
            wait = 2 ** attempt
            print(f"Retry {attempt} for {url} in {wait}s ({error})", flush=True)
            time.sleep(wait)


def run_step(script):
    print(f"Running {script} ...", flush=True)
    subprocess.run([sys.executable, script], check=True)


def quality_problems(combined, old, latest_finished):
    problems = []
    if combined["player_id"].isna().any():
        problems.append("missing player_id values")
    if combined.duplicated(["player_id", "fixture"]).any():
        problems.append("duplicate player/fixture rows")
    if pd.to_numeric(combined["total_points"], errors="coerce").isna().any():
        problems.append("non-numeric total_points")
    if len(combined) < len(old):
        problems.append("row count dropped")
    if combined["round"].max() < latest_finished:
        problems.append("latest finished gameweek missing from history")
    return problems


def main(force=False):
    PROCESSED.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)

    bootstrap = get_json(f"{BASE}/bootstrap-static/")
    latest_finished = max(e["id"] for e in bootstrap["events"] if e["finished"])

    log_path = PROCESSED / "refresh_log.csv"
    last_done = 0
    if log_path.exists():
        last_done = int(pd.read_csv(log_path)["latest_finished_gw"].max())
    print(f"Latest finished gameweek: {latest_finished} | already loaded: {last_done}")

    if latest_finished <= last_done and not force:
        print("Up to date. Nothing to do. (Use --force to run anyway.)")
        return

    # raw layer: keep an untouched copy of what the API returned
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    with open(RAW / f"bootstrap_{stamp}.json", "w", encoding="utf-8") as f:
        json.dump(bootstrap, f)

    run_step("src/extract.py")  # rebuilds players.csv
    players = pd.read_csv(PROCESSED / "players.csv")

    rows = []
    for i, player_id in enumerate(players["id"], start=1):
        summary = get_json(f"{BASE}/element-summary/{player_id}/")
        for match in summary["history"]:
            match["player_id"] = player_id
            rows.append(match)
        time.sleep(0.5)
        if i % 100 == 0:
            print(f"Fetched {i}/{len(players)} players", flush=True)

    new = pd.DataFrame(rows)
    history_path = PROCESSED / "history.csv"
    old = pd.read_csv(history_path) if history_path.exists() else pd.DataFrame(columns=new.columns)

    # upsert: same player + fixture is replaced by the newest version
    combined = pd.concat([old, new], ignore_index=True)
    combined = combined.drop_duplicates(subset=["player_id", "fixture"], keep="last")

    problems = quality_problems(combined, old, latest_finished)
    if problems:
        print("Quality checks FAILED, history.csv left unchanged:")
        for problem in problems:
            print(" -", problem)
        sys.exit(1)

    # write to a temp file, then swap, so a crash can't leave a half-written file
    tmp_path = history_path.with_suffix(".tmp")
    combined.to_csv(tmp_path, index=False)
    tmp_path.replace(history_path)

    run_step("src/form.py")
    run_step("src/xg.py")

    entry = pd.DataFrame([{
        "run_at": datetime.now().isoformat(timespec="seconds"),
        "latest_finished_gw": latest_finished,
        "rows_before": len(old),
        "rows_after": len(combined),
        "players": players["id"].nunique(),
    }])
    entry.to_csv(log_path, mode="a", header=not log_path.exists(), index=False)
    print(f"Done. Rows: {len(old)} -> {len(combined)}")


if __name__ == "__main__":
    main(force="--force" in sys.argv)