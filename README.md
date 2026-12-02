<div align="center">

# ⚽ AI Soccer Performance Analysis

**EA FC 26 data analysis + computer vision to extract physical performance metrics from match footage**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Ultralytics YOLO](https://img.shields.io/badge/Ultralytics_YOLO-111F68?style=for-the-badge)
![Status](https://img.shields.io/badge/status-work_in_progress-E08A2C?style=for-the-badge)

</div>

---

## 🎯 About the project

A portfolio project that combines soccer and programming. It has two parts:

1. **📊 Data analysis (done):** analysis of the EA FC 26 player database with Python, Pandas and Matplotlib.
2. **👁️ Computer vision (next phase):** use OpenCV and YOLO to detect and track players in match footage and extract physical performance metrics (distance covered, speed, sprints, positioning).

> [!NOTE]
> **Current status:** the data analysis pipeline is working. The video processing and tracking code (`video_utils.py` and `detection.py`) is written but has **not been validated with real match footage yet**. That is the next phase.

---

## 💡 Why EA FC 26 + Computer Vision?

The initial idea was to analyze real soccer match videos. I moved to **EA FC 26 gameplay** for two practical reasons:

- **A wide camera that covers the whole pitch.** Gameplay can be recorded as a single clip (`videos/match.mp4`) using the game's wide camera options, which is the setup computer vision needs to follow every player on the field. Real broadcast footage cuts, zooms and follows the ball, which makes tracking and pixel-to-meter conversion much harder.
- **A rich, structured database.** The EA FC 26 dataset provides name, age, position, `Overall`, club, nationality, `Pace` and `Stamina`. The plan is to **cross-reference the players tracked in the video with their real data**, which gives much more value than computing isolated movement metrics for anonymous players.

> [!NOTE]
> How much of the pitch is visible depends on the in-game camera settings. This will be checked with the first real clip, and the matching between tracked IDs and database players will start as a manual step.

---

## 🛠️ Development approach: vibe coding

I started by **building the foundations manually**: the `Player` class, its validations and JSON persistence. After consolidating those fundamentals, I noticed that writing everything by hand was taking a lot of time, so I adopted a **vibe coding workflow with AI** to speed up:

- the data analysis,
- the styling of the charts,
- refactorings,
- and the structure of the computer vision pipeline.

The AI writes and refactors code, but I keep the project's direction, review what is generated, test it by running the code, keep the code in small modules, and commit in small incremental steps.

---

## ✨ What it does today

- 🧩 **Player model:** `Player` class with validation (name not empty, age 16 or older, ratings between 0 and 100). Fields: name, age, position and, optionally, overall, club, nationality, pace and stamina.
- 🏆 **Top 50 by overall:** reads the EA FC 26 players CSV, detects the columns automatically, computes ages from birthdates and picks the 50 players with the highest overall.
- 💾 **Persistence:** the Top 50 is saved as JSON and CSV with the same headers. Helper functions keep both files in sync when players are added or removed.
- 🖥️ **Terminal analysis:** ranking table, metrics by position (players, average and max overall, average age, average pace and stamina) and the clubs with the most players.
- 📈 **Charts:** seven compact charts saved as PNG files, each with a color legend.

---

## 🗂️ Project structure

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

---

## 🚀 Getting started

```bash
git clone https://github.com/Gabriel-Vilar/ai-soccer-performance-analysis.git
cd ai-soccer-performance-analysis

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
python main.py
```

Requires **Python 3.10 or newer**.

### 📥 Input files (not included in the repository)

| File | Required | Description |
|---|---|---|
| `data/ea_fc26_players.csv` | For the Top 50 flow | EA FC 26 players dataset. The code looks for columns such as `overallRating`, `birthdate`, `position`, `team`, `nationality`, `pac` and `stamina`. If an optional column is missing, the terminal prints a warning. |
| `videos/match.mp4` | Optional | Match clip for the video pipeline. A fixed or wide camera that shows the whole pitch works best. |

> [!TIP]
> Without these files, `main.py` does not crash: it skips the missing steps and tells you what is missing.

---

## 📤 Output files in `data/`

Running `python main.py` generates:

| File | Content |
|---|---|
| `top50_fc26.json` | Top 50 players (Name, Age, Position, Overall, Club, Nationality, Pace, Stamina) |
| `top50_fc26_overall.csv` | Same data and headers as the JSON |

### 📊 Charts (7 PNGs)

Every chart has a legend box below the plot explaining the colors. Orange always marks the highlighted item, and its meaning is written in each legend:

| File | Shows | 🟧 Orange means | 🟦 Blue / ⬜ gray means |
|---|---|---|---|
| `top_players_overall.png` | Players per overall value | Highest overall value | Other overall values |
| `top50_players_per_position.png` | Players per position | Most common position(s) | Other positions |
| `top50_players_age.png` | Players per age group | 30 years or older | Under 30 |
| `top50_overall_by_position.png` | Average overall by position | Position with the highest average | Other positions |
| `top50_age_by_position.png` | Average age by position | Oldest position on average | Other positions |
| `top50_physical_by_position.png` | Average pace and stamina by position (goalkeepers excluded) | Stamina | Blue is Pace |
| `top50_clubs.png` | Clubs with the most players | Club(s) with the most players | Blue: other top clubs. Gray: remaining clubs grouped as "Others" |

When `videos/match.mp4` exists, the video pipeline also generates `first_frame.png`, `test_out.mp4`, `tracked.mp4` and `tracking.csv`.

> [!TIP]
> Charts are saved without opening windows. To display them on screen, call `run_top50_fc26(show=True)` in `main.py`.

### 🔄 Keeping JSON and CSV in sync

```python
from main import JSON_TOP50, CSV_TOP50
from src.models import Player
from src.storage import load_players, add_and_save, remove_and_save

players = load_players(JSON_TOP50)

add_and_save(players, JSON_TOP50, CSV_TOP50,
             Player('Example Player', 20, 'CM', overall=70))
remove_and_save(players, JSON_TOP50, CSV_TOP50, 'Example Player')
```

`python main.py` rebuilds the Top 50 from the dataset every time, so manual edits are overwritten on the next run.

---

## 🗺️ Roadmap

| Step | Status |
|---|---|
| Player data structure | ✅ Done |
| Save/load data in JSON and CSV | ✅ Done |
| Data analysis (Pandas) | ✅ Done |
| Data visualization (Matplotlib) | ✅ Done |
| Video processing (OpenCV) | 🚧 Code written, to be validated with a real video |
| Player detection (YOLO) | 🚧 Code written, to be validated |
| Player tracking | ⏳ Next |
| Performance metrics calculation | ⏳ Planned |
| Link tracked players to the player database | ⏳ Planned |
| Dashboard with visualizations | ⏳ Planned |

---

## 👁️ Next phase: video and computer vision

1. 🎬 Record a short EA FC 26 gameplay clip with a wide camera and save it as `videos/match.mp4`. Later, test with a real match filmed with a fixed camera.
2. 🔍 Detect players and the ball with YOLO (`ultralytics`) and track them to keep a stable ID per player.
3. 📐 Calibrate the pitch (homography) to convert pixels to meters.
4. 🏃 Compute distance, speed and sprints per player.
5. 🔗 Match each tracked ID to a player in the database and show everything in a dashboard.

> [!NOTE]
> Metrics in meters need a fixed camera or a per-frame pitch calibration. Until the pitch is calibrated, positions from the video are measured in pixels.

---

## 🧰 Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.10+ |
| Data | Pandas, NumPy |
| Visualization | Matplotlib |
| Computer vision | OpenCV, Ultralytics YOLO |

---

## 📄 Data and licensing

Datasets and videos are not included in this repository. If you use a dataset from Kaggle or another source, check its license and credit the source.