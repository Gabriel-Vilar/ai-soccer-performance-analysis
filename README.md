# AI Soccer Performance Analysis

Portfolio project that combines soccer and programming. It has two parts:

1. **Data analysis (done):** analysis of the EA FC 26 player database with Python, Pandas and Matplotlib.
2. **Computer vision (next phase):** use OpenCV and YOLO to detect and track players in match footage and extract physical performance metrics (distance covered, speed, sprints, positioning).

> **Status:** work in progress. The data analysis is working. The video processing and tracking code is written but has not been validated with real match footage yet.

## What it does today

- **Player model:** `Player` class with validation (name not empty, age 16 or older, ratings between 0 and 100). Fields: name, age, position and, optionally, overall, club, nationality, pace and stamina.
- **Top 50 by overall:** reads the EA FC 26 players CSV, detects the columns automatically, computes ages from birthdates and picks the 50 players with the highest overall.
- **Persistence:** the Top 50 is saved as JSON and CSV with the same headers. Helper functions keep both files in sync when players are added or removed.
- **Analysis in the terminal:** ranking table, metrics by position (players, average and max overall, average age, average pace and stamina) and the clubs with the most players.
- **Charts:** seven compact charts saved as PNG files, each with a color legend.

## Project structure

```
ai-soccer-performance-analysis/
├── main.py              # entry point: Top 50 flow and, when available, the video pipeline
├── requirements.txt
├── data/                # datasets and generated files (not versioned)
├── videos/              # match footage (not versioned)
└── src/
    ├── models.py        # Player class and list helpers
    ├── storage.py       # JSON/CSV save and load, JSON + CSV sync
    ├── data_sources.py  # reads the EA FC 26 CSV and builds the Top 50
    ├── analysis.py      # tables and Matplotlib charts
    ├── video_utils.py   # OpenCV helpers (video info, frames, writer)
    └── detection.py     # YOLO detection and tracking (next phase)
```

## Getting started

```bash
git clone https://github.com/Gabriel-Vilar/ai-soccer-performance-analysis.git
cd ai-soccer-performance-analysis

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
python main.py
```

### Input files (not included in the repository)

- **Players dataset:** an EA FC 26 players CSV saved as `data/ea_fc26_players.csv`. The code looks for columns such as `overallRating`, `birthdate`, `position`, `team`, `nationality`, `pac` and `stamina`. If an optional column is missing, the terminal prints a warning.
- **Match video (optional):** a clip saved as `videos/match.mp4`. A fixed camera that shows the whole pitch works best.

Without these files, `main.py` skips the missing steps and tells you what is missing.

## Output files in `data/`

Running `python main.py` generates:

| File | Content |
|---|---|
| `top50_fc26.json` | Top 50 players (Name, Age, Position, Overall, Club, Nationality, Pace, Stamina) |
| `top50_fc26_overall.csv` | Same data and headers as the JSON |
| `top_players_overall.png` | Number of players per overall value |
| `top50_players_per_position.png` | Number of players per position |
| `top50_players_age.png` | Number of players per age group |
| `top50_overall_by_position.png` | Average overall by position |
| `top50_age_by_position.png` | Average age by position |
| `top50_physical_by_position.png` | Average pace and stamina by position (goalkeepers excluded) |
| `top50_clubs.png` | Clubs with the most players, the rest grouped as "Others" |

When `videos/match.mp4` exists, it also generates `first_frame.png`, `test_out.mp4`, `tracked.mp4` and `tracking.csv`.

Charts are saved without opening windows. To display them, call `run_top50_fc26(show=True)` in `main.py`.

## Roadmap

| Step | Status |
|---|---|
| Player data structure | Done |
| Save/load data in JSON and CSV | Done |
| Data analysis (Pandas) | Done |
| Data visualization (Matplotlib) | Done |
| Video processing (OpenCV) | Code written, to be validated with a real video |
| Player detection (YOLO) | Code written, to be validated |
| Player tracking | Next |
| Performance metrics calculation | Planned |
| Link tracked players to the player database | Planned |
| Dashboard with visualizations | Planned |

## Next phase: video and computer vision

1. Record or collect a short clip (the first tests will use gameplay footage, then a real match filmed with a fixed camera).
2. Detect players and the ball with YOLO (`ultralytics`) and track them to keep a stable ID per player.
3. Calibrate the pitch (homography) to convert pixels to meters.
4. Compute distance, speed and sprints per player.
5. Match each tracked ID to a player in the database and show everything in a dashboard.

Metrics in meters need a fixed camera or per-frame pitch calibration. A fixed camera is the first target.

## Tech stack

Python, Pandas, NumPy, Matplotlib, OpenCV, Ultralytics YOLO.

## Data and licensing

Datasets and videos are not included in this repository. If you use a dataset from Kaggle or another source, check its license and credit the source.