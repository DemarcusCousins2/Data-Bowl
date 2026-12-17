# Adding a Dataset to This Project

This guide walks the participant through obtaining and adding NFL Big Data Bowl
tracking data so the analysis script can use real player positions.

---

## Step 1 — Download the data from Kaggle

1. Create a free account at [kaggle.com](https://www.kaggle.com) if the participant does not have one.
2. Accept the competition rules at the NFL Big Data Bowl competition page
   (search "NFL Big Data Bowl" on Kaggle, or use the direct link in the README).
3. Download one or more tracking CSV files, for example `tracking_week_1.csv`.
   Each file is roughly 150–400 MB.

The participant may also use the Kaggle CLI:
```bash
pip install kaggle
# Place ~/.kaggle/kaggle.json (from kaggle.com > Settings > API)
kaggle competitions download -c nfl-big-data-bowl-2024 -f tracking_week_1.csv
unzip tracking_week_1.csv.zip -d data/
```

---

## Step 2 — Where to put the files

Place the CSV files in the `data/` folder at the root of this repo:

```
data/
├── tracking_week_1.csv   ← here
├── tracking_week_2.csv   ← or here
└── ...
```

The expected CSV columns are: `nflId`, `displayName`, `x`, `y`, `team`,
and optionally `frameId`, `playId`, `gameId`, `event`.

---

## Step 3 — Run the analysis

```bash
python run_analysis.py data/tracking_week_1.csv --frame 10
```

---

## File size limits and Git

### Why large CSVs are excluded from git

Git is designed for text source code, not large data files.  GitHub refuses to
accept any file over **100 MB**, and even files over 50 MB trigger a warning.
Tracking CSVs typically exceed this limit, so `data/*.csv` is listed in
`.gitignore` and will never be committed by accident.

### When to use Git LFS

**Git LFS (Large File Storage)** lets the participant track large files in a
git repository by storing the actual bytes on a separate server and keeping
only a small pointer file in git.

Use Git LFS when:
- The participant wants the data file to travel with the code (e.g. sharing
  with a team via GitHub).
- The file is under the LFS quota (GitHub free tier: 1 GB storage, 1 GB
  bandwidth per month).

```bash
# One-time setup (run once, globally):
git lfs install

# Track all CSV files via LFS:
git lfs track "data/*.csv"
git add .gitattributes
git add data/tracking_week_1.csv
git commit -m "Add tracking data via LFS"
```

### When NOT to use git (keep data out of the repo entirely)

Preferred for Big Data Bowl data because files are large and freely available
on Kaggle:

1. Keep the CSV in `data/` on the participant's local machine.
2. Add `data/*.csv` to `.gitignore` (already done in this repo).
3. Point collaborators to the Kaggle download link in the README.
4. Never commit raw tracking CSVs to any public branch.

This approach avoids LFS bandwidth costs and keeps the repo lightweight.

---

## Summary

| File size | Recommendation |
|-----------|---------------|
| < 50 MB (small samples, fixtures) | Commit directly with `git add -f data/sample.csv` |
| 50 MB – 1 GB | Use Git LFS (see above) |
| > 1 GB | Keep out of git; point to Kaggle or an S3 bucket |

The participant should never commit credentials (Kaggle API keys, AWS keys)
to this repository.
