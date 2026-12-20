# Getting the Data

**Dataset:** [https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data)

The competition data is **not stored in this repository**.  GitHub refuses files
over 100 MB, and the Kaggle competition rules prohibit redistributing the data
outside Kaggle.  Every collaborator fetches their own copy directly from Kaggle.

---

## Quick start (once you have credentials)

```bash
./scripts/download_data.sh
```

That is the only command needed after the one-time setup below.

---

## One-time setup

### Step 1 -- Create a Kaggle account and join the competition

1. Create a free account at <https://www.kaggle.com> if you do not have one.
2. Open <https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data>.
3. Click **Join Competition** (or **I Understand and Accept**) and accept the
   competition rules.

   > **This step is required.**  Skipping it causes every download attempt to
   > fail with a 403 Forbidden error.

### Step 2 -- Get API credentials

1. Log in to Kaggle and go to **Settings > API**.
2. Click **Create Legacy API Key**.  Your browser downloads a file called
   `kaggle.json`.

   > Use the **Legacy API Key**, not the newer KGAT_ token.  The `kaggle` CLI
   > version that runs on Python 3.7 reads only `kaggle.json` or the
   > `KAGGLE_USERNAME` / `KAGGLE_KEY` environment variables.  The KGAT_ token
   > format is not recognised.

### Step 3 -- Put `kaggle.json` on the machine that will download

The file must end up at `~/.kaggle/kaggle.json` with permissions `600`.

**On a local machine** (the browser downloaded to this machine):

```bash
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/kaggle.json
chmod 600 ~/.kaggle/kaggle.json
```

**On a remote machine** (browser downloaded to your laptop; machine is `myhost`):

Option A -- copy with `scp`:

```bash
# Run this on your laptop, not on the remote machine.
scp ~/Downloads/kaggle.json myhost:~/.kaggle/kaggle.json
ssh myhost "chmod 600 ~/.kaggle/kaggle.json"
```

Option B -- type or paste it in with a here-doc (keeps the content off the
shell history):

```bash
# Run this on the remote machine.
mkdir -p ~/.kaggle
cat > ~/.kaggle/kaggle.json << 'EOF'
{"username":"YOUR_USERNAME","key":"YOUR_KEY"}
EOF
chmod 600 ~/.kaggle/kaggle.json
```

Replace `YOUR_USERNAME` and `YOUR_KEY` with the values from the file your
browser downloaded.

Option C -- environment variables (useful in CI or Docker):

```bash
export KAGGLE_USERNAME="your_username"
export KAGGLE_KEY="your_key"
```

> **Never commit `kaggle.json` to git, never paste it into a chat or ticket,
> and never share it in a code review.**  It gives full access to the Kaggle
> account that owns it.  If you accidentally expose a key, revoke it immediately
> in Kaggle Settings > API > Delete.

### Step 4 -- Set up the Python environment

```bash
# From the repository root:
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
pip install kaggle "urllib3<2"
```

The `urllib3<2` pin is required on hosts running OpenSSL 1.0.2 (common on
Amazon Linux 2 and other older distributions).  `urllib3` 2.x requires
OpenSSL 1.1.1+; on an older host it raises an `ImportError` at import time.
Pinning to `urllib3<2` keeps the CLI working without upgrading the system SSL
library.

### Step 5 -- Verify sign-in and download

Confirm that credentials work:

```bash
kaggle competitions list -s "big data bowl"
```

Expected output includes a line for `nfl-big-data-bowl-2027`.  If you see a
401 or 403, re-read Steps 1-3 above.

Then download:

```bash
./scripts/download_data.sh
```

The script downloads the full competition zip into `data/`, unzips it, and
removes the zip.  On a fast connection (~500 Mbps) the download takes about
5 minutes; on a typical broadband connection (50 Mbps) allow 30-40 minutes.

#### Expected files after download

| File | Size (compressed) | Contents |
|---|---|---|
| `combine_results.csv` | 41 KB | Combine measurements: 40-yard dash, vertical, bench, etc. |
| `combine_tracking.csv` | 80 MB | Frame-level tracking from combine drills (x, y, speed, accel) |
| `game_tracking_2023.csv` | 320 MB | Frame-level tracking for draft-class players, 2023 season |
| `game_tracking_2024.csv` | 685 MB | Frame-level tracking for draft-class players, 2024 season |
| `game_tracking_2025.csv` | 976 MB | Frame-level tracking for draft-class players, 2025 season |
| `games.csv` | 43 KB | Game schedule: game_id, season, week, home/away teams |
| `player_career_successes.csv` | 14 KB | Career outcomes: snaps, all-pro selections, pro bowls |
| `player_play.csv` | 141 MB | Play-level player stats: routes, pressures, tackles, etc. |
| `players.csv` | 47 KB | Roster: nfl_id, display_name, position, college, draft info |

Total on disk: approximately 2.2 GB compressed, up to 3.5 GB uncompressed.

You need at least **5 GB free** before running the script.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Could not find kaggle.json` | File not at `~/.kaggle/kaggle.json` | Create the directory and copy the file: `mkdir -p ~/.kaggle && cp kaggle.json ~/.kaggle/ && chmod 600 ~/.kaggle/kaggle.json` |
| `401 Unauthorized` | Wrong username or key in `kaggle.json` | Re-download `kaggle.json` from Kaggle Settings > API > Create Legacy API Key |
| `403 Forbidden` | Competition rules not accepted | Visit <https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data> and click **Join Competition** |
| `ImportError: urllib3 v2 only supports OpenSSL 1.1.1+` | Old system OpenSSL, `urllib3>=2` installed | Run `pip install "urllib3<2"` |
| `Not enough disk space` | Less than 5 GB available | Free up space: `df -h .` shows current usage; `du -sh data/*` shows what is already downloaded |
| Download stalls or times out | Slow or flaky connection | Re-run `./scripts/download_data.sh`; it overwrites partial files cleanly |

---

## Why the data is not in this repository

1. **GitHub file-size limit.**  GitHub rejects individual files over 100 MB.
   The three `game_tracking_*.csv` files are 320 MB, 685 MB, and 976 MB.
   Git LFS could store them, but requires everyone who clones the repo to have
   LFS installed and an LFS-enabled hosting plan -- that is more friction than
   fetching from Kaggle directly.

2. **Competition rules.**  The NFL Big Data Bowl data is provided under Kaggle
   competition terms.  Those terms prohibit redistributing or publicly sharing
   the data files outside Kaggle.  Committing them to a public GitHub repository
   would violate the terms of use.

For both reasons, the `data/` directory is listed in `.gitignore` (except for
the placeholder `data/.gitkeep`).  Every participant fetches their own copy
from Kaggle.

---

## DATA_DIR override

The download script accepts an optional `DATA_DIR` environment variable if the
participant wants to store the data outside the repository:

```bash
DATA_DIR=/mnt/large-disk/nfl-data ./scripts/download_data.sh
```

Point the analysis tools at the same path:

```bash
python run_analysis.py --mode 2027 \
  --tracking /mnt/large-disk/nfl-data/game_tracking_2023.csv \
  --players  /mnt/large-disk/nfl-data/players.csv \
  --player-play /mnt/large-disk/nfl-data/player_play.csv \
  --game-id 2023091008 --play-id 3745
```
