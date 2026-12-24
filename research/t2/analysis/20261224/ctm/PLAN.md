# Same-seed comparison: CTM junction against the current shared-lane model — plan fixed before running (2026-12-24)

Status: PROPOSED. Code: `ctm.py` (a04a231), tests `test_ctm.py`, `test_lwr.py`. Synthetic, uncalibrated. Plan and predictions by Claude, written before any comparison run.

## Why
In the current model (`../shared_lane/shared_lane.py`) the approach is a point queue and each link is a row of one-car cells. The CTM version (`ctm.py`) gives the approach its own 20 cells, keeps vehicle order on the shared lane, and lets a front vehicle bound for a full link stop every movement behind it (FIFO diverge). The question here is only how much the two models differ on the same inputs, before any new experiment is built on the CTM.

## What is compared
- Old: `shared_lane.simulate(rule, slot, "fifo", p, ...)`, unchanged.
- CTM: `ctm.simulate(rule, slot, scenario(...), arrivals, dests, lost)`, shared lane, no pocket, approach 20 cells.
- Same arrivals (`ablation.demand(seed, vph)`) and same destination draws (`shared_lane.dest_draws(seed)`), seeds 350–399 (the shared-lane test seeds).

Factors: p 1.0, 0.75, 0.5 · `one_block`, `two_block` · short link 5 or 10 cells · 400, 500, 600, 700 veh/h · lost time 0 or 4 s → 96 conditions. Rules `linear`, `g0`, `g1`. Slots 5, 15, 60 s, not tuned. CTM is also run with the `entry` send test (first cell has room) for `g0` and `g1`.

## Measures
- delay = vehicle-seconds in the system minus the free-flow vehicle-seconds of the same arrivals, truncated at 1800 s. Primary, because the CTM adds 20 s of free-flow travel on the approach that the old point queue does not have. Old model free flow: n_k seconds per vehicle on its link. CTM: measured from one vehicle in an empty junction with every signal green.
- blocked green seconds ("못 가는 녹색"): green, ready, vehicles at the stopline, nothing moves for lack of room.
- blocked-behind seconds: blocked green on A while a vehicle among A's first 20 is bound for a link with room.
- Contrast Δ = delay(g1) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples). Cells share seeds and are not independent; results are counts of cells.

## Questions and predictions (written before running)
Q1. Does the CTM keep the old ranking of g1 against g0? Count condition–slot cells where the sign of mean Δ agrees. Prediction: agreement in at least 70 % of cells at p = 1, and lower at p < 1.

Q2. Does the CTM produce the head-of-line blocking the shared-lane gate needed? Count focus cells (5 cells, 400–500 veh/h, p 0.5 and 0.75: 16 per slot) where blocked-behind under g0 is at least 10 s per run. Prediction: at the 5 s slot, fewer than 9 of 16 in the CTM too, because the skip reacts within 5 s in both models; at the 60 s slot, more than 9 in both.

Q3. Does the send test change the sign of Δ in the CTM as it did in the old model (`../admission_audit`)? Count cells where the sign of mean Δ differs between `not_full` and `entry`. Prediction: it differs in at least 10 % of cells.

No parameter is changed after seeing results. Anything beyond Q1–Q3 is labelled exploratory. A larger experiment (tuning, pockets, the C2 test) waits for the user's decision after this.

## Threats
- The two models differ in more than the FIFO diverge: fluid vehicles, synchronous cell updates, an approach with physical length, and a different ordering inside each second. A difference in results is not attributed to one of these without its own test.
- Free-flow correction is exact only for the old model's simple accounting; the CTM profile is measured, not derived.
- One junction, Bernoulli demand, known destinations, fixed slots, no route choice.
