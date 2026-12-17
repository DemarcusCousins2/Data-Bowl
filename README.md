# NFL Big Data Bowl — Player-Proximity Graph Analysis

A learning project that models an NFL play as a **player-proximity graph** and computes
graph metrics to explore spacing, isolation, and team structure.

This is a personal exploration project, not an official submission.

---

## What is this?

Each frame of NFL tracking data gives every player's (x, y) position on the field.
We build a **graph** where:

| Element | Meaning |
|---------|---------|
| **Node** | One player (identified by `nflId`). Attributes: team, name, x, y, is_ball_carrier. |
| **Edge** | Two players are within `threshold` yards of each other (default 5 yds). |
| **Weight** | The actual distance between the two players (smaller = closer). |

From this graph we compute:

| Metric | What it tells you |
|--------|-------------------|
| **Degree** | How many players are within striking distance — a high-degree defender is in a crowd. |
| **Degree centrality** | Degree normalised 0→1. 1 = connected to everyone on the field. |
| **Closeness centrality** | How quickly a player could "reach" the whole formation — high = well-positioned. |
| **Betweenness centrality** | How often a player sits on the shortest path between two others — high = a key connector or blocker. |
| **Isolation score** | Ball-carrier only: `1 − degree_centrality`. 1 = completely alone, 0 = surrounded. |
| **Connected components** | How many disconnected clusters exist — a high number means the formation has gaps. |

**How to read the plot:** Blue dots are offense, red dots are defense, the ⭐ is the
ball carrier. White lines connect players who are within the threshold distance; a
brighter/thicker line means they are closer together.

---

## Where does the data come from?

The official NFL Big Data Bowl datasets are released on Kaggle:
- [NFL Big Data Bowl (various years)](https://www.kaggle.com/competitions/nfl-big-data-bowl-2024/data)

Download `tracking_week_1.csv` (or any week) and place it in `data/`.
See [DATA_UPLOAD.md](DATA_UPLOAD.md) for step-by-step instructions on adding data.

**This project does not ship any data files.**  The analysis script can run on a
built-in synthetic frame so you can try it immediately without any download.

---

## Setup

Requires Python ≥ 3.9.

```bash
# From the repo root
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt  # or: pip install -e ".[dev]"
```

---

## Run the analysis

### Quick demo (no data needed)

```bash
python run_analysis.py
```

Expected output (approximate — synthetic data, may vary slightly):

```
No CSV supplied — using synthetic demo frame.

=== Proximity Graph (synthetic demo, threshold=5.0 yds) ===
  Players     : 22
  Components  : 2
  Mean degree : 3.45
  Ball carrier degree     : 2
  Ball carrier isolation  : 0.905  (1=fully isolated)
  Most central player (betweenness) : nflId=7

--- Per-player metrics (top 10 by betweenness centrality) ---
...

Plot saved → proximity_graph.png
```

The plot is saved to `proximity_graph.png` in the repo root.

### Real NFL tracking data

```bash
python run_analysis.py data/tracking_week_1.csv --frame 10 --threshold 5
```

| Flag | Default | Meaning |
|------|---------|---------|
| `--frame N` | (all rows) | Extract only frameId N from the CSV |
| `--threshold N` | 5.0 | Edge distance threshold in yards |
| `--output path.png` | proximity_graph.png | Where to save the plot |

---

## Run the tests

```bash
pytest                        # all tests with verbose output
pytest --cov=src/databowl     # with coverage report
```

Expected output:
```
collected 24 items

tests/test_loader.py ........
tests/test_graph.py ..........
tests/test_analysis.py ......

24 passed in 1.23s
```

---

## Project layout

```
.
├── run_analysis.py          Main entry point — builds graph, prints metrics, saves plot
├── requirements.txt         Pinned dependencies
├── pyproject.toml           Package metadata (editable install)
├── src/
│   └── databowl/            Python package (see src/databowl/README.md)
│       ├── loader.py        Load CSV data or generate synthetic frames
│       ├── graph.py         Build the proximity graph (scipy + networkx)
│       ├── analysis.py      Compute degree, centrality, isolation, components
│       └── plot.py          Visualise graph on a football field (matplotlib)
├── tests/                   pytest test suite (see tests/README.md)
│   ├── test_loader.py
│   ├── test_graph.py
│   └── test_analysis.py
├── data/                    Put your CSV files here (gitignored — see DATA_UPLOAD.md)
├── notebooks/               Jupyter notebooks for exploration (optional)
├── DATA_UPLOAD.md           How to add a dataset to this project
└── proximity_graph.png      Generated plot (after running the analysis)
```

---

## Dependencies

| Package | Why |
|---------|-----|
| pandas | Load and wrangle tracking CSVs |
| numpy | Array maths, coordinate handling |
| scipy | Spatial indexing (cKDTree), sparse adjacency, connected components |
| matplotlib | Field plot and graph visualisation |
| networkx | Betweenness and closeness centrality (not in scipy) |
| pytest | Test runner |
