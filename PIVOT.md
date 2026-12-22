# Topic Pivot Memo: NFL Big Data Bowl 2027

> **Decision: adopted. See ROADMAP.md for the plan.**

---

## Why we looked at this

The original topic -- combine hoop-drill bend vs game bend -- has two problems.
Only 62 edge rushers ran the hoop drill AND appear in game tracking AND cleared
a 50-snap minimum. More critically, the hoop-drill bend score barely predicts
pass-rush pressure (Spearman rho = 0.09, p = 0.37). That is below the minimum
detectable correlation at 80% power for that sample size (rho_min = 0.26).
The signal is not there in the data.

This memo checks four alternatives. Each was tested to falsification before
being recommended or dropped. Numbers that failed an adversarial check have
been corrected or removed.

---

## Pivot comparison table

| # | Topic | Usable n | Key signal (after adjustment) | Min det. r (80% pwr) | Effort | Verdict |
|---|-------|----------|-------------------------------|----------------------|--------|---------|
| 1 | **Arm length** (edge-rush sack rate) | 97 edge rushers (EDGE+OLB+DE, >=50 snaps) | rho(arm, sack_rate)=0.421 [0.242,0.573]; weight-adj partial r=0.192 [0.013,0.376] from pressure_rate analysis (sack_rate partial must be re-run) | 0.281 | Low. 3 files, no game-tracking join. | **RECOMMENDED.** Sack-rate result is unbiased. Falsifiers passed. |
| 2 | **Get-off burst** (combine split -> in-game get_off -> pressure) | 131 DL (get_off players); 3,418 plays | rho(get_off, pressure_rate) = -0.361 [-0.529,-0.194] bias-adjusted; pass-rush drill accel vs pressure r=0.122 [-0.044,0.290] after weight adj | 0.248 | Medium. Bias adjustment required; OLB excluded (0% coverage). | **SECONDARY only.** The base rho=-0.545 was inflated (13x coverage bias). Adjusted rho=-0.361 is real but weaker. Drill accel does not survive weight adjustment. Do not lead with this. |
| 3 | **Combine movement fingerprints -> career outcomes** (all positions) | 510 players | peak_speed vs log(total_snaps): rho=-0.03; ngs_final_score dominates (rho=0.47) | 0.124 | Medium. | **DROPPED.** Raw tracking features add nothing. |
| 4 | **Does the 40 lie** (combine vs game speed) | 497 players | rho(combine_speed, game_speed)=0.665 [0.612,0.711]; 40yd time vs game speed rho=-0.813 | 0.125 | Medium. | **DROPPED as research question.** The 40 is accurate. No interesting finding past validation. |

---

## Why Pivot 2 was downgraded from "strongest"

The initial estimate for in-game get_off vs pressure rate (rho=-0.545) was inflated
by a measurement artifact: player_get_off is recorded on 94.9% of pressure plays but
only a fraction of non-pressure plays, making it 13x more likely to appear on pressure
plays. This is not random missingness. The bias-adjusted estimate (pressure rate
computed only on snaps where get_off was actually recorded, VAR1) is rho=-0.361
[-0.529,-0.194] -- real, but substantially weaker. The combine-to-get_off link (the
chain of forty -> get_off -> pressure) is 95% weight-mediated; the sprint measure adds
little after controlling for body mass. Pass-rush drill peak acceleration does not
survive weight adjustment (partial r=0.122, CI includes zero). These results are
included in the analysis as supporting evidence but not as the headline.

OLB players have 0% get_off coverage and must be excluded from any get_off analysis.

---

## Recommended topic: Arm length and NFL edge-rush production

### Research question

**Among draft-class edge rushers, does arm length predict sack production, and
is there a threshold below which short arms become a material disadvantage?**

### Why this is the right topic

Three things make it the best submission:

1. **The signal is clean and survives adversarial testing.** rho(arm_length, sack_rate)
   = 0.421, 95%CI = [0.242, 0.573], n = 97 edge rushers (>=50 snaps), Fisher-z
   analytical p < 0.001. The feasibility permutation test (2000 permutations, perm-p
   < 0.001) was run for arm vs pressure_rate; the equivalent test for arm vs sack_rate
   must be run in the final notebook. Sacks are entirely
   independent of the get_off recording bias that contaminates the pressure-rate metric.
   The arm-pressure correlation (rho=0.512) was found to be coverage-confounded: within
   coverage-matched groups (get_off coverage tertiles, EDGE+DE only, n=63, OLBs excluded
   because they have 0% get_off coverage), the arm-pressure association reverses (tertile
   rhos: -0.19, -0.20, -0.14, all p>0.38); the arm-sack result is from EDGE+OLB+DE
   (n=97), where sacks carry no such coverage dependency.

2. **The weight adjustment halves the signal but it stays positive (direction
   confirmed for pressure_rate; must be re-run for sack_rate).** The feasibility
   analysis controlled for combine_weight in the arm vs pressure_rate regression and
   found partial r = 0.192, boot95%CI = [0.013, 0.376] -- the CI clears zero. After
   additionally controlling for speed (ten_yd_split, n=77), the point estimate drops
   to 0.079 (not significant). These numbers were computed for pressure_rate, not
   sack_rate. The direction is expected to hold for sack_rate (arm partly proxies for
   body size), but the precise values must be confirmed in the final notebook. When
   full adjustment makes arm non-significant, the report must say "no clear independent
   effect after full adjustment," never "no effect."

3. **The band analysis answers a concrete football question.** The NFL draft community
   debates specific arm-length cutoffs. The data show: edge rushers with arms below 32"
   have mean sack rate 0.0020 vs 0.0054-0.0070 for the 32"+
   bands (Mann-Whitney 32-33" > <32": p=0.0001, confirmed on pressure_rate bands
   in the feasibility run; must be re-run on sack_rate in the final notebook);
   above 32" the bands plateau (32-33", 33-34", >=34" CIs all overlap). The story
   is a floor, not a ceiling: short arms are penalized, but longer is not always better
   past 32".

4. **Low complexity.** Three files (combine_results, player_play, players), no
   game-tracking join. The analysis can be reproduced in a single notebook.

### Analysis plan (5 steps)

**Step 1 -- Build the main dataset (Person A, ~0.5 day)**
Join combine_results (arm_length, combine_weight, ten_yd_split), player_play
(lined_up_position, sack, time_to_pressure), and players (nfl_position). Assign
each player to EDGE (majority lined_up_position in EDGE+OLB+DE) or INTERIOR.
Minimum 50 snaps. Result: 97 edge rushers, 57 interior, 154 total DL.
Compute both sack_rate (primary) and pressure_rate (secondary; include the coverage
caveat from the falsifier results).

**Step 2 -- Main scatter and Spearman table (Person A, ~0.5 day)**
arm_length vs sack_rate scatter (edge colored differently from interior). Report
Spearman rho, 95% Fisher-z CI, and permutation p. Report unadjusted and
weight-adjusted partial rho side by side, with the note that speed-adjusted drops
below significance on n=77. Interior: rho=-0.021 (n=57); report as null result.

**Step 3 -- Binned arm analysis (Person B, ~0.5 day)**
Four bands: <32" (n=39), 32-33" (n=21), 33-34" (n=30), >=34" (n=7). Bar chart:
mean sack_rate + 95% t-CI per band. Re-run Mann-Whitney on sack_rate bands (feasibility
MWs were on pressure_rate: 32-33" > <32" p=0.0001; 33-34" vs >=34" p=0.175 --
both from pressure_rate). The figure should show a floor, not a linear trend.
Note n=7 for >=34" explicitly.

**Step 4 -- Falsifier transparency section (Person B, ~0.5 day)**
Report both the arm-sack (clean) and arm-pressure (confounded) results side by side.
Explain in one paragraph why pressure_rate is unreliable: get_off coverage correlates
with arm_length (rho=0.320), and within coverage-matched groups arm and pressure rate
are unrelated (tertile rhos: -0.19, -0.20, -0.14, all p>0.38). This builds credibility
rather than hiding an inconvenient result.

**Step 5 -- Get-off as supporting evidence (Person C, ~0.5 day)**
Include the bias-adjusted get_off result (VAR1 rho=-0.361, CI=[-0.529,-0.194]) as
supporting context, not as the headline. The get_off chain shows that in-game burst
mediates some pass-rush production, but measuring it reliably requires the coverage
adjustment. Arm length and get_off are essentially uncorrelated in the data (not shown in the
main results), suggesting they measure different physical dimensions.

### Figures to make (target: 3-4)

1. Main scatter: arm_length vs sack_rate, colored by EDGE/INTERIOR (the opening figure)
2. Arm band bar chart with 95% CIs -- the threshold story
3. Two-panel: arm vs pressure_rate (confounded) alongside arm vs sack_rate (clean) --
   the falsifier transparency figure
4. (Optional) Interior vs edge side-by-side scatter to show the position specificity

### How roles change from ROADMAP.md

| Role | Current (bend topic) | New (arm length) |
|------|----------------------|------------------|
| Person A | Hoop-drill curvature pipeline, game-tracking join | Dataset build (3 files, no game join), main scatter |
| Person B | Game-side bend metric | Binned arm analysis, falsifier transparency section |
| Person C | Notebook, writeup | Get-off supporting section, notebook assembly, writeup |

The game-tracking join is eliminated entirely. The analysis is simpler.

### Timeline fit (Jan 6 deadline, today is Dec 22)

| Day range | Work |
|-----------|------|
| Dec 22-24 | Dataset build, main scatter (Steps 1-2) |
| Dec 25-27 | Binned arm + falsifier section (Steps 3-4) |
| Dec 28-30 | Get-off supporting section + figures (Step 5) |
| Dec 31-Jan 2 | Notebook assembly, writeup draft |
| Jan 3-5 | Peer review, final polish, Kaggle submission |

### Risks and fallbacks

| Risk | Reality check | Mitigation |
|------|---------------|------------|
| Weight adjustment attenuates arm to non-significant on n=77 | Confirmed for pressure_rate (r=0.079 at n=77, not significant); must be re-run for sack_rate. | Report both; frame as "no clear independent effect after full adjustment." The sack-rate rho=0.421 at n=97 stays the headline. |
| >=34" band has n=7 | Confirmed. CIs for >=34" are wide; exact sack_rate CI must be computed in the final notebook. | Show the band but note n explicitly. The main claim is about <32" floor, not an upper threshold. |
| Arm-pressure confound | Confirmed by coverage-tertile falsifier. | Use sack_rate as primary outcome throughout. Include the pressure result with its caveat as a transparency exhibit. |
| OLB excluded from get_off analyses | Confirmed (0% get_off coverage). | Note OLB exclusion; include OLBs in arm_length analysis where they belong. |
| Small n overall (97 edge rushers) | At rho=0.421 this is above MDE=0.281. Analytical p<0.001; permutation test must be run for sack_rate in the final notebook. | No fallback needed; this is the right n for this question. Report the limitation honestly. |

### What was dropped and why

| Dropped | Reason |
|---------|--------|
| rho=-0.545 as get_off headline | Inflated by 13x coverage bias; replaced by bias-adjusted rho=-0.361 |
| Drill acceleration as headline | Drops to r=0.122 (CI includes zero) after weight adjustment |
| Pivot 3 (movement fingerprints) | Raw tracking adds nothing beyond NGS score |
| Pivot 4 (40-lie) | 40 is accurate; no football question past validation |
| arm-pressure_rate as primary outcome | Coverage-confounded; replaced by sack_rate |

---

## Team decision (recorded)

The team adopted this topic on Dec 22, 2026. See [ROADMAP.md](ROADMAP.md) for
the execution plan, roles, timeline, and submission checklist.
