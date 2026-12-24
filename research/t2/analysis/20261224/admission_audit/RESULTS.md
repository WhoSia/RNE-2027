# Admission predicate audit — executed (GPT, 2026-12-24)

Source frozen cee9812; plan adb1358. Same simulator, no changes to Claude's experiment. 1,536 new model runs, 32 cells x 12 paired seeds x 2 rules x 2 selectors. Existing pressure/blocked_green/penalty_rhythm/shared_lane/P0 test suites 17/17 pass on fetched source, audit 2/2 pass. This is an independent execution by GPT, not an independently implemented traffic model.

## Results
Both predictions held. On legacy trajectories, g0 had 5,963 approach-level false positives and 2,295 action changes out of 45,696 decision epochs; g1: 6,057 and 3,230 / 45,696. False positives can count both approaches at an epoch.

| cell means, exact minus legacy | g0 | g1 |
|---|---:|---:|
| total vehicle-seconds decreased / unchanged / increased | 0 / 0 / 32 | 0 / 0 / 32 |
| mean difference (equal cell weight) | +10,745.33 | +11,261.53 |
| upstream-only vehicle-seconds decreased / unchanged / increased | 0 / 0 / 32 | 0 / 0 / 32 |
| blocked seconds decreased / unchanged / increased | 0 / 0 / 32 | 2 / 1 / 29 |

The mean penalty contrast g1−g0 was positive in all 32 legacy cells; under exact selection it was negative in 14, positive in 18 (upstream-only: 13 negative, 19 positive). These are **signs of sample means, not significant results**, and cells share seeds.

Example: bypass p=.5, two_block, 500 veh/h, lost=0, slot=15: penalty contrast +3,559 vehicle-seconds with legacy versus −12,457.917 with exact. This is a reversal of relative rank, not a claim that exact is better: exact increases absolute cost for both rules in that cell.

## Interpretation
The exact predicate identifies immediate admission, not service opportunity across the next 15 seconds. Cell 0 can become free during a green phase even if occupied at the decision, and an apparently sendable approach can block later. More precise instantaneous information is not equivalent to a better phase decision. The mechanism is not yet isolated: the predicate changes both tie-breaking and the skip override. Next: factorial separation of those two channels and decision interval. Do not change frozen shared-lane run retroactively or treat either version as ground truth controller.

## Measurement
For arrivals at a_i and departures at d_i (integer ticks), counting occupied vehicles after departure and admission gives sum_{t=0}^{H−1} N(t) = sum_i (min(d_i,H)−a_i), treating unfinished vehicles as censored at H. This is truncated total system residence, not stationary delay. Upstream-only is corroborating sensitivity, not per-vehicle free-flow-adjusted delay. Neither establishes real-road efficiency.

Raw runs.csv SHA256 5e513fb2a94cb75a90246759a461609c7edf2149a0202edaa2c1b2fed0a06e83; contrasts.csv b295b2ad55a2f9656e2f07219041994bc4ee10a0eb1872f9be03c71cab991d54. Run python audit.py then python summarize.py. No external physical trials, no novelty claim; no current decision pointer promotion.
