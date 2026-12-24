# Results — CTM junction against the current shared-lane model, same seeds (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [PLAN.md](PLAN.md), committed before the run (dee1a5e). Code at the run: `ctm.py` and `compare.py` as in dee1a5e. Data: `runs.csv` (2,304 rows of means), `contrasts.csv` (864 rows). 96 conditions × 50 seeds (350–399) × 24 model–rule–slot–test combinations, 115,200 runs, about 45 min on 4 processes.

Run: `python compare.py` · summary: `python summarize.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/ctm -v` (17 pass).

SHA-256: `runs.csv` e35a28b100b55fb24d44002e376e126873fe32bfe77eefb7151f247ecc188a2f, `contrasts.csv` a490d7413e1cde645892f87ff56f19fa2812397a629e70772e4859a3bab119cb.

## Answers

| question | prediction | result |
| --- | --- | --- |
| Q1 sign of g1 − g0 agrees, p = 1 | at least 70 % | Held: 79 of 96 (82 %) |
| Q1 agreement lower at p < 1 | lower | Failed: 157 of 192 (82 %), the same |
| Q2 focus cells with blocked-behind ≥ 10 s, 5 s slot | CTM fewer than 9 of 16 | Failed: CTM 9 (old 5) |
| Q2 same, 60 s slot | more than 9 in both | Held: 16 and 16 |
| Q3 send test flips the sign of Δ in the CTM | at least 10 % of cells | Held in count, 81 of 288 (28 %), but see below |

Focus cells (5 cells, 400–500 veh/h, p 0.5 and 0.75) passing the old 10 s gate, by slot:

| slot | old | CTM |
| --- | --- | --- |
| 5 s | 5 | 9 |
| 15 s | 11 | 15 |
| 60 s | 16 | 16 |

## Where the models disagree
Disagreement is concentrated at the 5 s slot (20–24 of 32 agree, against 27–30 at 15 s and 24–29 at 60 s). At p = 1, counting cells whose interval excludes 0:

| scenario, slot | old: g1 better / worse | CTM: g1 better / worse |
| --- | --- | --- |
| one_block, 5 s | 4 / 8 | 0 / 15 |
| one_block, 15 s | 0 / 14 | 0 / 16 |
| two_block, 5 s | 10 / 1 | 4 / 11 |
| two_block, 15 s | 0 / 9 | 0 / 16 |
| two_block, 60 s | 11 / 2 | 7 / 5 |

So the finding in `../shared_lane/RESULTS.md` that the occupancy penalty helps with two blocked links at the 5 s slot mostly does not survive in the CTM. At 60 s it weakens. Which of the model differences causes this (fluid vehicles, the approach's physical length, synchronous updates) is not isolated.

## The send test
The 28 % in Q3 is mostly at the 60 s slot: with the `entry` test, g0 and g1 make identical decisions in 86 of 96 conditions there (after each 60 s green on A the short link's entry is taken, so the skip switches to B every time, whatever the weight). Among the 202 cells where Δ under `entry` is not 0, the sign differs in 15 (7 %).

`entry` also costs much more delay at 15 s (mean over conditions, g0: 53,259 vehicle-seconds against 29,060 with `not_full`). This matches the direction of `../admission_audit`: an instantaneous admission test switches away from a link that would have had room a few seconds later.

From now on the CTM fixes one test: the skip and the tie-break use `entry` (the head vehicle's link has receiving room R > 0 in its first cell). The physics never used the other test: a vehicle leaves only when the cell has room. `not_full` stays available for comparison with earlier runs and is reported next to `entry`.

## Descriptive
Mean over all 96 conditions, `not_full` test (both models):

| model | rule | slot | delay (veh·s) | blocked green s | blocked-behind s |
| --- | --- | --- | --- | --- | --- |
| old | g0 | 5 | 28,221 | 131.4 | 9.4 |
| CTM | g0 | 5 | 33,659 | 94.3 | 14.4 |
| old | g0 | 15 | 27,258 | 157.2 | 14.3 |
| CTM | g0 | 15 | 29,060 | 138.2 | 22.6 |
| old | g0 | 60 | 76,625 | 455.7 | 127.3 |
| CTM | g0 | 60 | 77,735 | 461.4 | 145.7 |

The CTM has less blocked green but more blocked-behind time and more delay at short slots. Full table: `python summarize.py`.

## Limits
Delay subtracts free-flow time measured in each model, but the two models still differ in approach length, vehicle granularity and update order. Slots are not tuned. Cells share seeds and are not independent. One toy junction, known destinations, no route choice. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

## What this enables (needs its own plan)
The shared-lane test of C2 failed its gate in the old model. In the CTM the same gate is passed at 15 s (15 of 16) and at 5 s (9 of 16), so that test can now be run with the gate fixed in advance and the `entry` test fixed.
