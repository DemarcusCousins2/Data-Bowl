# Topic Pivot Memo: NFL Big Data Bowl 2027

> **Status:** Proposal for team discussion. The team should agree on this change
> before ROADMAP.md is updated. See the bottom of this file for the one-sentence
> ask.

---

## Why we looked at this

The original topic -- combine hoop-drill bend vs game bend -- has two problems.
Only 62 edge rushers ran the hoop drill AND appear in game tracking AND cleared
a 50-snap minimum. More critically, the hoop-drill bend score barely predicts
pass-rush pressure (Spearman rho = 0.09, p = 0.37). That is below the minimum
detectable correlation at 80% power for that sample size (rho_min = 0.26).
The signal is not there in the data.

This memo checks four alternatives and recommends the strongest one.

---

## Pivot comparison table

| # | Topic | Usable n | Key signal | Min detectable r (80% pwr) | Effort (3 people, 2 wks) | Verdict |
|---|-------|----------|-----------|--------------------------|--------------------------|---------|
| 1 | **Arm-length threshold** (DL pass rush) | 154 DL, >=50 snaps; 25 OL (too small) | rho(arm, pressure_rate) = 0.330 [0.181, 0.464] edge-only: rho = 0.512; interior: rho = -0.021 | 0.224 (n=154) | Medium. No game-tracking join needed. | **STRONG partial.** Edge-only signal is real; interior arm is noise. OL arm rule untestable at n=25. |
| 2 | **Get-off burst** (combine split -> in-game get_off -> pressure) | 103 DL with arm+split+get_off; 3,418 plays with get_off + time_to_pressure | rho(get_off, pressure_rate) = -0.545 [-0.668, -0.393]; play-level rho(get_off, TTP) = 0.300 (n=3418) | 0.273 (n=103); 0.048 (play-level) | Medium. player_get_off is 58% covered for DL plays; selection bias check needed. | **STRONGEST signal.** Clean mechanistic chain: combine burst -> in-game burst -> pressure. |
| 3 | **Combine movement fingerprints -> career outcomes** (all positions) | 510 players (all); 193 with any def snaps, 213 with any off snaps (167/182 at >=50 snap threshold) | peak_speed vs log(total_snaps): rho = -0.03; peak_accel: rho = -0.01; ngs_final_score: rho = 0.47 | 0.124 (n=510) | Medium. Full tracking join easy; career outcome columns are ready. | **WEAK.** Raw tracking features add nothing beyond the NGS composite score. Not novel enough to build a submission around. |
| 4 | **Does the 40 lie** (combine vs game speed) | 497 players | rho(combine_max_speed, game_max_speed) = 0.665 [0.612, 0.711]; rho(forty, game_max_speed) = -0.813 | 0.125 (n=497) | Medium. Big-file joins needed; story needs a "gap" to be interesting. | **SIGNAL EXISTS but story is weak.** The 40 mostly DOES tell the truth. The interesting layer (who over/underperforms) is a residual analysis, not a natural football question. |

**Coverage notes.**
- player_get_off (Pivot 2): 14% non-null dataset-wide, but 58% for DL-position rows --
  it is captured selectively for pass-rush plays, which is exactly what we want.
- combine_tracking has FORTY_YARD_DASH for 418 players; player_career_successes has
  all 510 players.
- Rueben Bain is NOT in this dataset. Any external reference to him must be labeled
  as outside the data.

---

## Recommended topic: Arms and burst -- what drives NFL edge-rush pressure?

### Research question

**Do arm length and first-step burst (combine 10-yard split and in-game player_get_off)
predict pass-rush pressure rate, and do they measure different things?**

### Why this is the right topic

Three things make Pivot 1+2 combined the best submission:

1. **The signal is real and survives simple tests.** The in-game get_off is the
   dominant predictor (rho = -0.545, 95% CI = [-0.668, -0.393], entirely
   negative, n = 103).
   Arm length adds an independent dimension for edge rushers (rho = 0.512, n = 97);
   arm and get_off are essentially uncorrelated with each other (rho = 0.007), so
   they are measuring different physical attributes.

2. **The football story is compelling.** Edge rushers need two things to generate
   pressure: fast enough off the line to threaten the tackle's set, and long enough
   arms to initiate contact and steer. Interior rushers need neither (arm rho = -0.021
   for interior, nearly zero). A combined regression (arm + 10-yd split + in-game
   get_off) explains about 34% of pressure-rate variance (R^2 = 0.335), with
   get_off carrying the bulk (standardized beta = -0.572).

3. **The scope is tight.** The analysis lives in four files (combine_results,
   player_play, plus combine_tracking for the split and game tracking for context).
   No multi-file game-tracking joins are needed for the main result.

### Hook

> "An edge rusher with a 1.55s 10-yard split gets off the line a tenth of a second
> faster than a 1.60s rusher -- and in this dataset, that difference corresponds to
> about a 1.5 percentage point higher pressure rate. Arm length matters too, but
> only for edge rushers; for interior linemen it is irrelevant."

(All numbers above are illustrative of the finding's direction; exact player
examples should be verified during the analysis phase.)

### Analysis plan (5 steps)

**Step 1 -- Build the main dataset (Person A, ~1 day)**
Join combine_results (arm_length, ten_yd_split), player_play (lined_up_position,
player_get_off, time_to_pressure, sack), and players (nfl_position). Compute
per-player: mean player_get_off (from plays with >=5 observations), pressure_rate
(time_to_pressure non-null / total DL snaps), sack_rate. Apply the same 50-snap
minimum from the original analysis. Assign each player to EDGE or INTERIOR based
on majority lined_up_position. Result: ~154 players for arm analysis, ~103 for the
arm+burst combined model.

**Step 2 -- Scatter and correlation matrix (Person A, ~0.5 day)**
Four scatter plots: arm_length vs pressure_rate (colored EDGE/INTERIOR), get_off
vs pressure_rate, ten_yd_split vs get_off, arm vs get_off. Compute Spearman rho
with 95% Fisher-z CIs for each pair, split by EDGE vs INTERIOR. Report the minimum
detectable correlation at 80% power for each sample size.

**Step 3 -- Binned arm-length analysis (Person B, ~0.5 day)**
Four bands (<32", 32-33", 33-34", >=34"). Bar chart: mean pressure_rate + 95%
error bars per band. Expected pattern from feasibility check:
<32"=0.022, 32-33"=0.040, 33-34"=0.046, >=34"=0.032 (rates are proportional,
not percentages; check against full dataset). Check n per band (smallest is >=34" at n=19 across all DL; the
edge-only count in that band is a subset and was not separately tallied in
the feasibility run -- flag both as small-cell caveats and check sizes when
building the final dataset). This is the "sweet spot" figure.

**Step 4 -- Multiple regression and partial correlations (Person B, ~1 day)**
OLS regression (numpy lstsq, no sklearn needed) with standardized inputs:
pressure_rate ~ arm_length + ten_yd_split + get_off, EDGE only. Report R^2
and standardized betas. The feasibility run produced R^2=0.335 on the mixed
all-DL group (n=103); the edge-only R^2 still needs to be computed and may
differ. Report partial Spearman rho for arm and get_off after controlling
for the other. This separates "arm contributes independently of burst" from
"arm just reflects body size."

**Step 5 -- Play-level chain (Person C, ~1 day)**
Show the full chain: 10-yd split -> in-game get_off -> time_to_pressure, at play
level (n=3,418 plays). This animates the mechanism for the reader. Use scatter
(get_off vs time_to_pressure, rho = 0.300) and a bin chart (fastest vs slowest
get_off quartile: average time_to_pressure). Keep this section short -- it supports
the main claim rather than being the main claim.

### Figures to make (target: 4-5 total)

1. Arm band bar chart (Step 3) -- the hook figure
2. get_off vs pressure_rate scatter, edge rushers (Step 2)
3. arm_length vs pressure_rate scatter, EDGE vs INTERIOR side by side (Step 2)
4. Combined: arm + get_off coefficients bar chart (Step 4)
5. (Optional) play-level: get_off vs time_to_pressure (Step 5)

### How roles change from ROADMAP.md

| Role | Current (bend topic) | New (arms + burst) |
|------|----------------------|--------------------|
| Person A | Hoop-drill curvature pipeline, game-tracking join | Main dataset build (player_play + combine join), Step 2 scatter |
| Person B | Game-side bend metric, arm-length comparison | Binned arm analysis (Step 3), partial regression (Step 4) |
| Person C | Notebook, writeup | Play-level chain (Step 5), notebook assembly, writeup |

The game-tracking join (the most complex part of the old roadmap) is no longer on
the critical path. Persons A and B can work in parallel after Step 1 is done.

### Timeline fit (Jan 6 deadline, today is Dec 22)

| Day range | Work |
|-----------|------|
| Dec 22-24 | Dataset build + initial scatter (Steps 1-2) |
| Dec 25-27 | Binned arm + partial regression (Steps 3-4) |
| Dec 28-30 | Play-level chain + figures (Step 5) |
| Dec 31-Jan 2 | Notebook assembly, writeup draft |
| Jan 3-5 | Peer review, final polish, Kaggle submission |

### Risks and fallbacks

| Risk | Mitigation |
|------|------------|
| get_off has 58% coverage for DL plays -- non-random missingness | Check if pressure_rate differs for players with/without get_off data. If the distributions match, proceed. If not, report as a limitation and downgrade the get_off result. |
| n=19 edge rushers with arm >=34" is small | Report the band result as exploratory; primary claim stays on the continuous rho=0.512 for edge rushers overall. |
| ten_yd_split is confounded with arm_length (rho=0.520) | Report partial correlations explicitly. Main claim is about get_off vs arm independently; the ten_yd collinearity is a finding, not a problem. |
| The combined model R^2=0.335 leaves 67% unexplained | Frame as "these two variables capture a third of the variance -- substantial for a 2-variable model -- and future work could add snap count, opponent quality, or scheme." |
| OL arm rule (NFL minimum 34" for tackles) | Honestly note n=25 OL is too small to test. Leave it as an open question. Do not make claims about OL arm length from this data. |

---

## One-sentence team agreement

> **Before updating ROADMAP.md, the team should discuss this memo and confirm:
> "We are switching from hoop-drill bend to 'arms and burst: what drives
> NFL edge-rush pressure?' as our primary submission topic."**
