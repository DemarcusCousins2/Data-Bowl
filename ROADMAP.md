# Team Roadmap: NFL Big Data Bowl 2027

> **Proposed topic change: see [PIVOT.md](PIVOT.md).** The feasibility checks found
> weak signal in the hoop-drill bend topic (rho = 0.09) and stronger alternatives.
> Read PIVOT.md and agree as a team before updating this file.

> **Replace "Person A / B / C" with your names before sharing this file.**

---

## 1. Goal and Research Question

We want to know whether the bend a defensive lineman shows in the combine
hoop drill (a tight-radius turning run) predicts how well he bends around
blockers on live NFL pass rushes.  As a second angle, we ask how arm length
and other physical traits relate to pass-rush efficiency -- arm length gets
special attention because of recent public discussion about its importance
for edge rushers.  The player Rueben Bain is NOT in this dataset; any
mention of him in the writeup must be sourced from outside the data and
labeled as such.

**Deliverable:** A Kaggle submission consisting of a public notebook and a
writeup.  Big Data Bowl analytics entries typically require a writeup with a
word limit and a limit on figures and tables, plus a public notebook -- check
the [2027 competition Overview page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)
for the exact format and limits before writing.

**Deadline:** January 6, 2027, 23:59 UTC.

---

## 2. Where the Project Stands Now

### What is built in the repo

| Component | File(s) | Status |
|-----------|---------|--------|
| Data download script | `scripts/download_data.sh` | Done |
| Data loader (2027 format + legacy) | `src/databowl/loader.py` | Done |
| Player-proximity graph starter | `src/databowl/graph.py`, `analysis.py`, `plot.py` | Done (exploratory) |
| Tests (synthetic data only) | `tests/` | Done, all passing |

The proximity-graph work is an exploratory starter, not the main analysis.
The main analysis (combine bend vs. game bend vs. outcomes) is in progress.

### What the research has found so far

**Data scope:** 510 draft-class prospects (2023-2025 classes) are tracked.
Game tracking covers only these prospects, not all 22 players on the field.

**Hoop drill:** 109 DL players ran the hoop drill.  About 62 of them are
edge rushers (position DE or OLB).  The bend metric is
`speed x |change_in_heading_per_frame|` (units: yards/s^2, equivalent to
lateral acceleration).  Combine median is 4.41 yd/s^2.

**Game-side metric:** Per-play peak lateral acceleration, using a >0.15g
threshold and requiring at least 5 consecutive frames.  Feasibility has been
confirmed on 10 edge rushers (median game-side peak: 4.37 yd/s^2 -- matches
the combine median).  The correlation between drill score and game score is
rho = 0.25 on these 10 players; this sample is too small to interpret yet.

**Combine bend vs. outcomes:** Drill bend score alone barely predicts
pressure rate (Spearman rho = 0.09, p = 0.37) or sacks (rho = 0.04,
p = 0.67).  No signal yet from the drill score alone.

**Opening contrast (Cole vs. Fiske):** Myles Cole (arm 36.9 in., rank 7/109
in drill) has 0.5 sacks in a small sample.  Braden Fiske (arm 31.0 in., rank
87/109 in drill) has 15 sacks.  The 5.9-inch arm gap runs in the opposite
direction from outcomes -- that tension is the hook for the writeup.

**Known open problems the team must fix before analysis is final:**

- **(a)** The game-side window currently runs to end-of-play; it must end at
  the throw or first contact (whichever comes first) to avoid measuring
  post-rush movement.
- **(b)** Game-side peaks cluster between 4.0 and 4.8 yd/s^2 -- low spread.
  The team needs either a better-spread metric or rank-based analysis.
- **(c)** Play and snap counts do not reconcile for some players (example:
  Fiske shows 251 plays vs. 862 snaps); root cause unknown.
- **(d)** The bend metric has not been validated against scouting grades.
  About 10 players' free NFL.com or similar profiles should be manually
  checked against the drill score rank before treating the metric as
  confirmed.
- **(e)** The host runs Python 3.7 and pandas 1.3.5.  The Kaggle notebook
  environment may differ -- test the notebook there before the final run.

---

## 3. Roles

> Replace "Person A", "Person B", "Person C" with your real names.

### Person A -- Data and Tracking Pipeline

**What you own:** Getting clean, correct data into the analysis.

**Tasks:**

| Task | Done when |
|------|-----------|
| Fix the game-side window to end at throw or first contact (fix a) | Game pipeline uses correct event column; output re-run |
| Fix the play/snap count mismatch for all players (fix c) | Fiske and others reconcile; root cause documented |
| Expand game-side pipeline from 10 edge rushers to all ~62 | All edge rushers with hoop data have a game-side peak accel value |
| Data quality checks: null rates, duplicate plays, event-column completeness | Report in a notebook cell or a short markdown note |

**Handoffs:**
- Gives Person B: a clean per-player CSV with drill bend score, game-side
  peak accel (or NaN if not computable), arm length, weight, 40-yard dash,
  position, and pressure rate.
- Gives Person C: the confirmed column names and row counts for the figures.

---

### Person B -- Modeling and Validation

**What you own:** The statistical analysis and figures.

**Tasks:**

| Task | Done when |
|------|-----------|
| Arm length vs. pressure rate regression (edge rushers only, controlling for weight, speed, position) | Coefficient, 95% CI, and effect size reported |
| Combine bend vs. game bend correlation (after fix a data lands) | Scatter plot colored by arm length; Spearman rho + CI reported |
| Address low spread in game-side peaks (fix b): try rank-based analysis or normalized metric | Method chosen and documented; result stable |
| Manual scouting check (fix d): look up ~10 players on free NFL.com profiles and check whether drill rank matches the "bendy" label | Validation note written; confidence level updated |
| Effect-size focus: report Cohen's d or eta^2 alongside p-values throughout | Every result has an effect size, not just a p-value |

**Handoffs:**
- Gives Person C: final figures (scatter plots, regression plot, distribution
  of drill scores) as PNG files with descriptive filenames.
- Gives Person A: flag any data anomaly that surfaces during modeling.

---

### Person C -- Story, Visuals, and Writeup

**What you own:** The Kaggle submission itself.

**Tasks:**

| Task | Done when |
|------|-----------|
| Read the 2027 competition rules (Overview and Evaluation pages) and note the exact word limit, figure limit, and notebook requirements | Rules summary shared with team |
| Draft the opening hook using Cole vs. Fiske, with a short labeled note about Rueben Bain sourced from outside the dataset | Draft written; Bain note is clearly labeled as external |
| Assemble figures from Person B into the writeup; write captions | Each figure has a caption that says what to read in it |
| Write the full writeup draft (what, why, how, results, limits) | Draft shared for review by Jan 2 |
| Build the Kaggle notebook: load data, run analysis, produce figures, all in one clean run | Notebook runs end-to-end without errors on Kaggle; check Python version compatibility (fix e) |
| Final polish and submission | Submitted by Jan 6 with several hours to spare |

**Handoffs:**
- Needs Person A's clean CSV before building figures.
- Needs Person B's final figures and stats before the final writeup draft.

---

## 4. Timeline

| Milestone | Date | Owner | Exit criteria |
|-----------|------|-------|---------------|
| Data pipeline frozen | Dec 23 | Person A | Fixes a and c done; per-player CSV delivered to Person B |
| Analysis results and draft figures | Dec 28 | Person B | Regression, correlation, rank-based result done; PNGs handed to Person C |
| Full writeup draft | Jan 2 | Person C | Draft shared with team; rules compliance checked |
| Review and polish | Jan 4 | All | Each person reviews the full draft; comments resolved |
| Final notebook runs clean end to end | Jan 5 | Person C (with B) | Notebook runs on Kaggle without errors; figures match writeup |
| Submit | Jan 6 (morning) | Person C | Submitted with several hours before the 23:59 UTC deadline |

**Holiday note:** Dec 24-25 and Dec 31-Jan 1 are lighter days.  Build in
slack around those dates -- the Dec 23 and Dec 28 milestones are set before
the holiday breaks on purpose.

---

## 5. Dependencies and Critical Path

The critical path is:

```
Person A (pipeline fixes) --> Person B (analysis) --> Person C (writeup + notebook)
```

- Person B cannot run the full analysis until Person A delivers the clean CSV
  (target: Dec 23).
- Person C cannot finalize figures or the writeup until Person B delivers
  results (target: Dec 28).
- Person C starts on the opening draft, rules research, and notebook structure
  in parallel while A and B work.

**Who is blocked on whom:**

| Person | Blocked by | When the block clears |
|--------|------------|-----------------------|
| B (modeling) | A's clean CSV | Dec 23 |
| C (final writeup) | B's figures | Dec 28 |
| C (notebook run) | A's correct pipeline in the repo | Dec 28 |

---

## 6. Risks and Fallbacks

| Risk | Likelihood | Fallback |
|------|------------|----------|
| Game-side metric stays weak (low correlation with outcomes) | Medium | Fall back to drill score + arm length + physical traits vs. outcomes; drop the combine-to-game transfer claim |
| Small n (62 edge rushers) means wide confidence intervals | High | Report effect sizes and CIs throughout; frame as a proof-of-concept study |
| Holiday slowdowns (Dec 24-25, Dec 31-Jan 1) | High | Milestones are set before the breaks; use slack buffer in the Jan 4 polish day |
| Kaggle notebook environment differs from local (Python version, pandas version) | Medium | Test on Kaggle early (before Jan 5); freeze library versions in a requirements cell |
| Manual scouting check (fix d) finds the metric is unreliable | Low | Downgrade confidence level in writeup; keep the metric as exploratory |

---

## 7. How the Team Works

### Git workflow

- **Never commit data files.** The `data/` folder is gitignored.
  Run `./scripts/download_data.sh` to get data locally.
- One branch per task, named clearly (e.g., `fix/game-window`,
  `analysis/arm-length-regression`).
- A teammate reviews the branch before merging to main.
- Keep pull requests small (aim for one task per PR).

### Daily async check-in

Each person posts a short note once a day (Slack, group chat, or wherever
the team communicates) covering: done since yesterday, working on today,
any blockers.  This replaces a live standup so it works across time zones
and schedules.

### Where notes live

Analysis notes, data-quality observations, and open questions live in
`ROADMAP.md` (this file) and in notebook markdown cells.  Decisions made
during analysis should be noted in the relevant notebook or in a short
comment in the code, so the team can reconstruct why something was done.

### Definition of done -- submission checklist

Before hitting the Kaggle submit button, confirm all of the following:

- [ ] Fixes a, b, c, and d are complete and documented
- [ ] The scouting validation (fix d) is written up in the notebook
- [ ] Every result has an effect size, not just a p-value
- [ ] The Bain note in the writeup is clearly labeled as external
- [ ] The notebook runs end-to-end without errors on Kaggle (not just locally)
- [ ] Python and library versions in the notebook match what was used for analysis
- [ ] The writeup is within the word and figure limits from the 2027 rules
- [ ] The writeup has a clear limitations section
- [ ] Data files are NOT committed to the repo
- [ ] Submitted with at least a few hours before the Jan 6 23:59 UTC deadline
