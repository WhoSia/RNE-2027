# Results — does removing blocked green reduce total waiting? (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [PLAN.md](PLAN.md), committed before the run (a1079ab). Data: `cells.csv` (576 comparisons), `tuned.csv`. Run: `python ablation.py`.

![blocked green vs waiting](blocked_green_vs_waiting.png)

## Answer within this model
Against `linear`, counting condition–slot cells where blocked green fell (95 % paired bootstrap on total waiting):

| rule | blocked green fell | waiting fell | unclear | waiting rose |
| --- | --- | --- | --- | --- |
| linear_skip | 130 | 98 | 31 | 1 |
| normalized | 135 | 72 | 19 | 44 |
| gregoire | 137 | 73 | 21 | 43 |

Removing only the blocked green almost never raised total waiting. The capacity-aware rules raised it often. They also penalise a partly filled short link, which is the likely cause; that step is not yet isolated by itself. Cells share seeds and are not independent samples.

## Predictions
1. Half held. `linear_skip` was a counterexample in 1 cell (predicted: under a quarter). "Never increases blocked green" failed: it rose in 9 cells.
2. Held in count (44 and 43 against 1). Only half of the `normalized` ones (22 of 44) have both the 5-cell link and demand ≤ 500.
3. Failed, and reversed. Tuned fixed plan against the best adaptive rule: at 0 s lost time fixed wins 11, adaptive 3 of 16; at 4 s it is 7 and 7. The "best adaptive" here is picked by test waiting among four rules, which favours adaptive.

## Untested explanation
Most tuned fixed plans have cycles that divide the 60 s downstream cycle, so tuning may let a fixed plan coordinate with the downstream signal. The adaptive rules do not see that timing. This needs its own test (vary the downstream cycle).

## Limits
Two conflicting one-lane approaches, no turning, no route choice, fixed greens on the grid {10..50} (some winners sit at 10, the edge). Nothing here is a claim about a real road.
