# NFL Big Data Bowl 2027 -- Player-Proximity Graph Analysis

> **Proposed topic change:** See [PIVOT.md](PIVOT.md) for the pivot analysis and
> recommendation. The team should read and agree on it before the roadmap is updated.

> **Team roadmap and submission plan:** [ROADMAP.md](ROADMAP.md) --
> research question, roles, timeline, and definition of done for the Jan 6 submission.

A project exploring NFL tracking data, with a focus on whether combine hoop-drill
bend predicts pass-rush effectiveness in games, and how arm length and physical
traits relate to pass-rush outcomes.

> **Getting the data:** Dataset: [nfl-big-data-bowl-2027/data](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data).
> See [DATA_UPLOAD.md](DATA_UPLOAD.md) for the complete step-by-step guide --
> Kaggle account, API credentials, one-command download, and troubleshooting.
> Run `./scripts/download_data.sh` once you have set up credentials.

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
| **Degree** | How many players are within striking distance -- a high-degree defender is in a crowd. |
| **Degree centrality** | Degree normalised 0 to 1.  1 = connected to everyone on the field. |
| **Closeness centrality** | How quickly a player could "reach" the whole formation -- high = well-positioned. |
| **Betweenness centrality** | How often a player sits on the shortest path between two others -- high = a key connector or blocker. |
| **Isolation score** | Ball-carrier only: `1 - degree_centrality`.  1 = completely alone, 0 = surrounded. |
| **Connected components** | How many disconnected clusters exist -- a high number means the formation has gaps. |

**How to read the plot:** Blue dots are offense, red dots are defense, the star is the
ball carrier.  White lines connect players who are within the threshold distance; a
brighter line means they are closer together.

---

## Setup

Requires Python 3.7+.

```bash
# From the repo root
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt
pip install kaggle "urllib3<2"   # kaggle CLI + OpenSSL 1.0.2 compatibility
```

See [DATA_UPLOAD.md](DATA_UPLOAD.md) for why `urllib3<2` is pinned and how to
get credentials on a remote machine.

---

## Quick start

### Demo (no data needed)

```bash
python run_analysis.py
```

This runs on a built-in synthetic frame so the participant can try it without
downloading anything.  Expected output (approximate):

```
No CSV supplied -- using synthetic demo frame.

=== Proximity Graph (synthetic demo, threshold=5.0 yds) ===
  Players     : 22
  Components  : 2
  Mean degree : 3.45
  Ball carrier degree     : 2
  Ball carrier isolation  : 0.905  (1=fully isolated)
  Most central player (betweenness) : nflId=7

--- Per-player metrics (top 10 by betweenness centrality) ---
...

Plot saved -> proximity_graph.png
```

### Real 2027 competition data

First download the data (one-time, see [DATA_UPLOAD.md](DATA_UPLOAD.md)):

```bash
./scripts/download_data.sh
```

Then run on a real play:

```bash
python run_analysis.py --mode 2027 \
  --tracking data/game_tracking_2023.csv \
  --game-id 2023091008 --play-id 3745
```

This analyses game 2023091008, play 3745 (a GB vs CHI play from Week 1 2023)
at the ball-snap timestamp.  The script automatically joins `data/players.csv`
and `data/player_play.csv` to look up player names and team abbreviations.

#### All flags for 2027 mode

| Flag | Default | Meaning |
|------|---------|---------|
| `--mode 2027` | (required) | Use the 2027 three-file format |
| `--tracking PATH` | (required) | Path to `game_tracking_*.csv` |
| `--players PATH` | `data/players.csv` | Path to `players.csv` |
| `--player-play PATH` | `data/player_play.csv` | Path to `player_play.csv` |
| `--game-id N` | (required) | Integer game identifier |
| `--play-id N` | (required) | Integer play identifier |
| `--time ISO` | ball_snap | Specific timestamp to use as the frame |
| `--threshold N` | 5.0 | Edge distance threshold in yards |
| `--output PATH` | `proximity_graph.png` | Where to save the plot |

#### Legacy CSV mode (pre-2027 format)

```bash
python run_analysis.py data/tracking.csv --frame 10 --threshold 5
```

---

## Run the tests

```bash
pytest -v
```

The test suite uses only small synthetic frames -- it never reads the real
data files.  All 2027-format tests use synthetic DataFrames with the real
2027 column names (`nfl_id`, `display_name`, `team_abbr`, etc.) so they
pass without downloading anything.

---

## Project layout

```
.
├── scripts/
│   └── download_data.sh     One-command data download (see DATA_UPLOAD.md)
├── run_analysis.py          Main entry point -- builds graph, prints metrics, saves plot
├── requirements.txt         Pinned dependencies
├── pyproject.toml           Package metadata (editable install)
├── src/
│   └── databowl/
│       ├── loader.py        Load CSV data (legacy + 2027) or generate synthetic frames
│       ├── graph.py         Build the proximity graph (scipy + networkx)
│       ├── analysis.py      Compute degree, centrality, isolation, components
│       └── plot.py          Visualise graph on a football field (matplotlib)
├── tests/                   pytest test suite (synthetic data only, never real files)
├── data/                    Put downloaded files here (gitignored -- see DATA_UPLOAD.md)
├── DATA_UPLOAD.md           Complete guide: Kaggle account, credentials, download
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
