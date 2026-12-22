# Team Roadmap: NFL Big Data Bowl 2027

> **Replace "Person A / B / C" with your names before sharing this file.**

---

## 1. Goal and Research Question

**Question:** Among draft-class edge rushers, does arm length predict sack
production, and is there a threshold below which short arms become a material
disadvantage?

The twist -- and the main finding -- is that the arm-length signal is partly
explained by body size.  After controlling for weight, the independent effect
shrinks; after additionally controlling for speed the point estimate drops
below significance.  The honest headline is: arm length predicts sack rate for
edge rushers, but not independently of size.  The report must say "no clear
independent effect" after full adjustment, never "no effect."

**Deliverable:** A Kaggle submission consisting of a public notebook and a
writeup.  Check the
[2027 competition Overview page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)
for the exact word limit, figure limit, and notebook requirements before writing.

**Deadline:** January 6, 2027, 23:59 UTC.

---

## 2. Where the Project Stands

### What is established (all numbers from FINDINGS.md / final_checks2.log)

**Main result:**
Spearman rho(arm_length, sack_rate) = 0.421, 95% CI = [0.242, 0.573], n = 97
edge rushers (EDGE+OLB+DE, >= 50 snaps), Fisher-z analytical p = 0.0000.  This is
the submission headline.  Person B must also run a permutation test specifically
for sack_rate (the feasibility permutation test was run for pressure_rate).

**What the feasibility analysis shows about size-mediation (the twist):**
The feasibility analysis ran weight adjustments against the pressure_rate outcome
(listed as n = 97 in the log -- likely the same 97 players as the sack_rate analysis
because OLBs in this dataset have no combine arm data, making "no OLB" vacuous; Person B
should verify) and found arm's partial effect fell from rho = 0.512 to partial r = 0.192
[0.013, 0.376] after controlling for weight,
and to r = 0.079 [-0.069, 0.332] (not significant) at n = 77 after additionally
controlling for speed.  These numbers indicate arm partly proxies for body size.
The same adjustments must be run for sack_rate in the final notebook (see Person B
tasks) -- they are directionally expected to hold but have not been confirmed for
sack_rate.  When the full adjustment makes arm non-significant, the report must say
"no clear independent effect after full adjustment," never "no effect."

**Arm-length band analysis (sack_rate -- values confirmed in FINDINGS.md;
must be re-run in the final notebook):**

| Arm band | n | Mean sack rate |
|----------|---|----------------|
| < 32" | 39 | 0.0020 |
| 32-33" | 21 | 0.0070 |
| 33-34" | 30 | 0.0060 |
| >= 34" | 7 | 0.0054 |

Mann-Whitney (32-33" > < 32"): p = 0.0001 (computed on pressure_rate bands in
the feasibility run; must be re-run on sack_rate bands in the final notebook --
see Person A/B tasks).  Above 32" the bands plateau (CIs all overlap).  The story
is a floor, not a ceiling: short arms are penalized, but longer is not always
better past 32".  Note the n = 7 for >= 34" explicitly in every figure.

**Why arm vs pressure_rate was dropped as the primary outcome:**
Arm length correlates with get_off recording coverage (rho = 0.320, p = 0.011),
and within coverage-matched groups (tertile splits, edge+DE, n = 63) arm and
pressure rate are unrelated (tertile rhos: -0.19, -0.20, -0.14, all p > 0.38).
Sacks carry no such recording dependency.  The arm-pressure rho (0.512) is
confounded; sack_rate (rho = 0.421) is the clean metric.

**Secondary (get-off):**
Bias-adjusted rho(get_off, pressure_rate) = -0.361, 95% CI = [-0.529, -0.194],
n = 120-131 (the feasibility log shows 120 DL without OLBs; the prior analysis
document says 131 -- Person B must reconcile).  OLBs excluded: 0% get_off coverage.
Real signal but weaker than initially estimated; not the headline.

**Hook:**
The public arm-length debate around Rueben Bain.  He is NOT in this dataset --
label any mention as external to the data.  Then: Myles Cole (36.9 in arms,
0.5 sacks, 134 snaps -- small sample, note it explicitly) vs Braden Fiske
(31.0 in arms, 15 sacks, 862 snaps).  The 5.9-inch gap running opposite to
outcomes is the hook.

**What is built in the repo:**

| Component | File(s) | Status |
|-----------|---------|--------|
| Data download script | `scripts/download_data.sh` | Done |
| Data loader (2027 format + legacy) | `src/databowl/loader.py` | Done |
| Proximity-graph starter (exploratory, not part of submission) | `src/databowl/graph.py`, etc. | Done |
| Tests (synthetic data only) | `tests/` | Done, all passing |

---

## 3. Roles

> Replace "Person A", "Person B", "Person C" with your real names.

### Person A -- Data Pipeline

**What you own:** A reproducible per-player edge table that all analysis builds on.

**Tasks:**

| Task | Done when |
|------|-----------|
| Join combine_results (arm_length, combine_weight, ten_yd_split), player_play (lined_up_position, sack, time_to_pressure), players (nfl_position) | Joined table produced and verified |
| Filter to EDGE+OLB+DE, >= 50 snaps | Edge table frozen: 97 players with arm data; snap/sack counts documented |
| Compute sack_rate = sacks / snaps per player | Rates confirm Fiske (862 snaps, 15 sacks) and Cole (134 snaps, 0.5 sacks) |
| Compute get_off per player (bias-handling: use only snaps where get_off was recorded; note OLB exclusion) | get_off table frozen with bias-handling rule documented |
| Re-run the band table on sack_rate (not pressure_rate): < 32", 32-33", 33-34", >= 34" | Band values match FINDINGS.md: 0.0020 / 0.0070 / 0.0060 / 0.0054 |
| Data quality checks: null rates, duplicate plays, event-column completeness | Report in a notebook cell |

**Handoffs to Person B:** per-player edge CSV (arm_length, combine_weight, ten_yd_split,
snaps, sacks, sack_rate, get_off); re-run band table; data-quality note.

---

### Person B -- Modeling

**What you own:** The statistical analysis and robustness checks.

**Tasks:**

| Task | Done when |
|------|-----------|
| Spearman rho (arm vs sack_rate), 95% Fisher-z CI | Confirmed: rho = 0.421 [0.242, 0.573], p = 0.0000; CI and p in notebook |
| Permutation test (arm vs sack_rate, one-sided, >= 2000 permutations) | perm-p reported; feasibility test was for pressure_rate so this is a new run |
| Partial rho (arm vs sack_rate, controlling for weight), bootstrap CI | Value and CI reported; feasibility value 0.192 was from pressure_rate -- verify direction holds for sack_rate |
| Partial rho (arm vs sack_rate, controlling for weight + speed, n = 77) | Value and CI reported; feasibility value 0.079 was from pressure_rate -- verify direction holds |
| Mann-Whitney (32-33" > < 32") re-run on sack_rate bands | Significance test on sack_rate bands confirmed; feasibility MW was on pressure_rate bands |
| Rank-OLS robustness: arm predicting rank(sack_rate), controlling for weight | Method documented; CI reported |
| Snap-threshold robustness: check at >= 30 and >= 75 snaps | Whether headline direction holds reported |
| Edge-definition robustness: check EDGE+DE only (without OLB) | Whether direction holds without OLBs reported |
| Interior null result: Spearman(arm, sack_rate) for interior players | Value confirmed and reported as null |
| Get-off secondary section: bias-adjusted rho = -0.361, CI; verify n (log shows 120, prior analysis 131); OLB exclusion documented | Numbers confirmed in notebook; n reconciled; section written |

**Handoffs to Person C:** final figures as PNG files with descriptive filenames;
stats table; get-off section draft.

---

### Person C -- Story and Writeup

**What you own:** The Kaggle notebook and submission.

**Tasks:**

| Task | Done when |
|------|-----------|
| Read 2027 competition rules (Overview and Evaluation pages): exact word limit, figure limit, notebook requirements | Rules summary shared with team |
| Write the hook: Cole vs Fiske, with Rueben Bain labeled as external to the dataset | Draft written; Bain labeled correctly; Cole's small sample noted |
| Figures (4-6 total): main scatter (arm vs sack_rate, edge/interior colored); band bar chart with 95% CIs; two-panel transparency figure (arm vs pressure confounded, arm vs sack_rate clean); optional interior vs edge side-by-side; get-off scatter | Figures handed to team for review; each has a caption saying what to read |
| Full writeup in the agreed structure: hook, arm tracks sacks (band chart), the twist (size mediation), secondary get-off, scouting takeaway | Draft shared by Jan 2 |
| Kaggle notebook: load data, run analysis, produce figures, all in one clean run | Notebook runs end-to-end without errors on Kaggle; Python version compatibility confirmed |
| Rules compliance: word and figure limits confirmed | Documented before final submission |
| Final submission | Submitted Jan 6 morning with buffer before 23:59 UTC |

**Handoffs from:** Person A's edge CSV (needed before figures);
Person B's figures and stats (needed before final writeup).

---

## 4. Timeline

Holiday-lighter days: Dec 24-25 (Christmas) and Dec 31-Jan 1 (New Year).
Build in slack around these days; the milestones below fall before or after them.

| Milestone | Date | Owner | Exit criteria |
|-----------|------|-------|---------------|
| Edge table frozen | Dec 23 | A | Per-player CSV delivered to B; band re-run confirms FINDINGS.md values |
| Main correlation and partial rhos confirmed | Dec 27 | B | Spearman rho, permutation test, weight-adj partial rho, MW all run on sack_rate |
| Get-off secondary section done | Dec 28 | B | Bias-adjusted numbers confirmed; n reconciled; OLB exclusion documented |
| Rules summary + hook draft | Dec 28 | C | Rules note shared; Cole/Fiske hook written with Bain labeled external |
| All figures (4-6 PNGs) | Dec 30 | B + C | Figures handed to C; captions drafted |
| Full writeup draft | Jan 2 | C | Draft shared with team; rules compliance noted |
| Team review and polish | Jan 4 | All | Each person reviews the full draft; comments resolved |
| Notebook runs clean end-to-end on Kaggle | Jan 5 | C (with B) | No errors; figures match writeup |
| Submit | Jan 6 (morning) | C | Submitted with several hours before 23:59 UTC |

---

## 5. Dependencies and Critical Path

```
A (edge table) --> B (analysis + figures) --> C (writeup + notebook)
```

C starts in parallel while A and B work: rules research, hook draft,
notebook structure.

| Person | Blocked by | Block clears |
|--------|------------|-------------|
| B (correlation work) | A's edge CSV | Dec 23 |
| C (final figures and writeup) | B's figures | Dec 30 |
| C (Kaggle notebook) | A's pipeline in repo | Dec 23 |

---

## 6. Risks and Fallbacks

| Risk | Mitigation |
|------|------------|
| Band values shift when re-run on sack_rate | Report the final numbers honestly; the floor story holds if < 32" is below 32"+ bands; note if the shape changes from the feasibility run |
| Weight+speed adjustment leaves arm non-significant in the final notebook | Report both adjusted and unadjusted; "no clear independent effect after full adjustment" is the correct framing; sack_rate rho = 0.421 at n = 97 stays the headline |
| Small n per band (>= 34" band: n = 7) | Show the band; note n explicitly; the main claim is about the < 32" floor, not an upper threshold |
| Kaggle notebook environment differs from local (Python version, pandas version) | Test on Kaggle before Jan 5; freeze library versions in a requirements cell |
| Holiday slowdowns (Dec 24-25, Dec 31-Jan 1) | Edge table milestone is Dec 23 (day before Christmas); Dec 28 falls between the two breaks; Dec 31-Jan 1 falls between figures (Dec 30) and writeup (Jan 2), leaving Jan 2 as the recovery day |
| Kaggle notebook compute limits | Limit figures to what the notebook can produce in a reasonable run time; keep the analysis to the three core files (combine_results, player_play, players) |

---

## 7. How the Team Works

### Git workflow

- **Never commit data files.** The `data/` directory is gitignored.
  Run `./scripts/download_data.sh` to get data locally.
- One branch per task (e.g., `data/edge-table`, `analysis/arm-sack`,
  `writeup/notebook`).
- A teammate reviews the branch before merging to main.
- Keep pull requests small: one task per PR.

### Daily async check-in

Each person posts a short note once a day covering: done since yesterday,
working on today, any blockers.  This works across time zones and schedules.

### Submission checklist

Before hitting the Kaggle submit button, confirm all of the following:

- [ ] Edge table pipeline is reproducible and documented (arm, weight, speed,
      snaps, sacks, sack_rate, get_off)
- [ ] Band values re-run on sack_rate (not pressure_rate) and match FINDINGS.md
- [ ] Main correlation confirmed; permutation test run for sack_rate (not just pressure_rate)
- [ ] Weight-adjusted partial rho and MW significance test run on sack_rate (not just pressure_rate)
- [ ] Robustness checks (snap threshold, edge definition) in the notebook
- [ ] The arm-pressure confound is documented (transparency figure)
- [ ] The get_off section uses the bias-adjusted estimate (rho = -0.361) and
      excludes OLBs
- [ ] The Rueben Bain note is clearly labeled as external to the dataset
- [ ] Cole's small sample (134 snaps) is noted wherever he is mentioned
- [ ] Every result has a confidence interval, not just a p-value
- [ ] The writeup is within the word and figure limits from the 2027 rules
- [ ] The notebook runs end-to-end without errors on Kaggle (not just locally)
- [ ] Python and library versions in the notebook match what was used for analysis
- [ ] The writeup has a clear limitations section
- [ ] Data files are NOT committed to the repo
- [ ] Submitted with at least a few hours before the Jan 6, 2027 23:59 UTC deadline
