# FPL Player Insights

![Dashboard](docs/dashboard.png)

Analysis of 2026/27 Fantasy Premier League players using the public FPL API: form, actual vs expected goals, and a simple points-prediction model.

## What it does
- `extract.py` builds a clean player table (price, points, form, xG, xA, ownership)
- `history.py` downloads every player's gameweek history (683 players, ~10k rows)
- `form.py` compares the last 5 gameweeks with the 5 before to find rising and falling players
- `xg.py` compares goals scored with expected goals
- `backtest.py` tests simple prediction baselines
- `fixtures_model.py` adds home/away and opponent weakness, tested on unseen gameweeks

## Results
- Baselines (season average vs last-5 average) were about equal: error ~2.5 points per player per gameweek.
- Adding home advantage and opponent weakness reduced error from 2.492 to 2.395 on the last 5 gameweeks.
- Home advantage was worth about +0.7 points; opponent weakness had a smaller effect.

## Method notes
- Predictions use only matches played before the one being predicted, to avoid data leakage.
- The model is trained on earlier gameweeks and tested on later ones (time-based split).
- Players with fewer than 270 recent minutes are excluded.

## Limitations
- One season of data and a 5-gameweek test window, so results are indicative only.
- The FPL API is unofficial and may change.

## Run it
python -m venv venv
pip install -r requirements.txt
python src/refresh.py        # downloads, validates and rebuilds everything
streamlit run dashboard/app.py

## Data pipeline
- `refresh.py` checks which gameweeks have finished and skips the run if nothing is new
- Raw API responses are saved as JSON in `data/raw`
- History is merged by player and fixture, so reruns never create duplicates
- Quality checks run before the file is replaced (missing IDs, duplicates, non-numeric points, row count drops, missing latest gameweek)
- Failed requests are retried with a growing wait
- Each run is recorded in `data/processed/refresh_log.csv`