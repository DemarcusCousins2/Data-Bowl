# NFL Big Data Bowl 2027

**Research question:** Among draft-class edge rushers, does arm length predict
sack production, and is there a threshold below which short arms become a
material disadvantage?  The analysis examines combine arm measurements alongside
per-player sack rates, checks whether the signal survives adjustment for body
size and speed, and identifies the arm length below which the disadvantage is
largest.

> **Team roadmap and submission plan:** [ROADMAP.md](ROADMAP.md) --
> research question, roles, timeline, and definition of done for the Jan 6 submission.
>
> **Why this topic:** [PIVOT.md](PIVOT.md) -- the evidence and falsifier tests
> behind the topic choice.
>
> **Getting the data:** [DATA_UPLOAD.md](DATA_UPLOAD.md) -- complete step-by-step
> guide: Kaggle account, API credentials, one-command download, and troubleshooting.

---

## Quick start

### Setup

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
copy credentials to a remote machine.

### Download the data (one-time)

```bash
./scripts/download_data.sh
```

This downloads the full competition zip into `data/`, unzips it, and removes
the zip.  See [DATA_UPLOAD.md](DATA_UPLOAD.md) for the one-time Kaggle account
and credentials setup needed before this will work.

### Run the tests

```bash
pytest -v
```

The test suite uses only small synthetic frames -- it never reads the real
data files.  All tests pass without downloading anything.

---

## Project layout

```
.
+-- scripts/
|   +-- download_data.sh     One-command data download (see DATA_UPLOAD.md)
+-- run_analysis.py          Proximity-graph demo entry point (starter code)
+-- requirements.txt         Pinned dependencies
+-- pyproject.toml           Package metadata (editable install)
+-- src/
|   +-- databowl/
|       +-- loader.py        Load CSV data (legacy + 2027) or generate synthetic frames
|       +-- graph.py         Build the proximity graph (scipy + networkx)
|       +-- analysis.py      Compute degree, centrality, isolation, components
|       +-- plot.py          Visualise graph on a football field (matplotlib)
+-- tests/                   pytest test suite (synthetic data only, never real files)
+-- data/                    Put downloaded files here (gitignored -- see DATA_UPLOAD.md)
+-- DATA_UPLOAD.md           Complete guide: Kaggle account, credentials, download
+-- ROADMAP.md               Team plan: roles, timeline, submission checklist
+-- PIVOT.md                 Evidence behind the topic choice
```

---

## Starter code (exploratory, not part of the submission)

The `src/databowl` package contains a **player-proximity graph** tool built
during early exploration.  It is working, well-tested code, but it is not part
of the submission analysis.  It is kept here for reference.

### What the proximity graph does

Each frame of NFL tracking data gives every player's (x, y) position on the
field.  The graph is built from one frame:

| Element | Meaning |
|---------|---------|
| **Node** | One player (identified by `nflId`). Attributes: team, name, x, y, is_ball_carrier. |
| **Edge** | Two players are within `threshold` yards of each other (default 5 yds). |
| **Weight** | The actual distance between the two players (smaller = closer). |

Metrics computed per player:

| Metric | What it tells you |
|--------|-------------------|
| **Degree** | How many players are within striking distance. |
| **Degree centrality** | Degree normalised 0 to 1. |
| **Closeness centrality** | How quickly a player could "reach" the whole formation. |
| **Betweenness centrality** | How often a player sits on the shortest path between two others. |
| **Isolation score** | Ball-carrier only: `1 - degree_centrality`. |
| **Connected components** | How many disconnected clusters exist. |

**How to read the plot:** Blue dots are offense, red dots are defense, the star
is the ball carrier.  White lines connect players within the threshold distance;
a brighter line means they are closer.

### Demo (no data needed)

```bash
python run_analysis.py
```

Expected output (approximate):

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

## Dependencies

| Package | Why |
|---------|-----|
| pandas | Load and wrangle tracking CSVs |
| numpy | Array maths, coordinate handling |
| scipy | Spatial indexing (cKDTree), sparse adjacency, connected components |
| matplotlib | Field plot and graph visualisation |
| networkx | Betweenness and closeness centrality (not in scipy) |
| pytest | Test runner |
