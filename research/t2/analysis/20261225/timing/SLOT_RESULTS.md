# Decision-interval results — does a one-slot commitment loss explain the penalty's gain? (2026-12-25)

Plan: `SLOT_PLAN.md` (committed before code and run, e3e133d). Code and tests: `../../20261224/ctm/ctm.py` (`oracle_pick`, `oracle=`, policy `oracle`), `timing.py` (`slot`), `test_slot.py` (2e86534). Run: 23,040 runs, seeds 1300–1359, about 30 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, green 20 s, red 40 s, decision phase 0. Δdelay = rule − g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). n_gain = cells (of 8) with the interval below 0. g★ is the controller that takes the one-slot oracle's pick (code name `oracle`).

Deviation from the plan, made before the run: the plan's test 5 names the point (Δ 15, ℓ 4), but Δ = 15 s is not in the plan's grid. The test checks the plan's own grid point shared with the ratio test, (Δ 20, ℓ 4) = ratio (4, 20), instead (`test_slot.py`, commit message of 2e86534).

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| J0 anchor: n_gain(g1) ≥ 4 at (Δ 20, ℓ 0), ≤ 1 at (Δ 10, ℓ 0) | 6 and 0 | yes |
| J1 oracle sign: sign(m − 0.5) matches the outcome in ≥ 80 % of combinations whose g1 interval excludes 0 | 71 of 87 (0.82): all 42 gains had m > 0.5; 29 of 45 losses had m < 0.5 | yes |
| J2 acting on it: n_gain(g★) ≥ n_gain(g1) − 1 wherever n_gain(g1) ≥ 4 | 6 such points; g★ 8 of 8 at each | yes |
| J3 monotone in Δ (10–20 s) | (a) n_gain held at both ℓ; (b) g0's mismatch with the oracle fell at Δ 18–20 (ℓ 0: 0.158 → 0.054; ℓ 4: 0.237 → 0.125) | no |
| J4 share p: Δ_min(p 0.75) ≤ Δ_min(p 0.5) in ≥ 6 of 8 | 6 of 8, but only 3 strictly shorter; 3 equal; in `one_block` at ℓ 0 the p 0.75 cells never gained while p 0.5 gained at 20 s | yes, by the rule as written |

Claude's expectation in the plan was J0, J1, J3 hold, J2 probably, J4 uncertain. J3 was wrong.

## Reading (by the plan's table)
J1 and J2 held: within this model, the penalty's wins come at decision points where it avoids green that would be committed to a lane about to block within the slot, which is what the one-slot comparison measures. Two limits on that reading:
- J1 is lopsided. Every gain fits it, but 16 of 45 losses also had m > 0.5. That happened mostly at Δ 10–16 s with no lost time, and at 25 s. There, g1 is right more often than wrong when it disagrees with g0, and still loses. So counting picks misses how much each wrong pick costs, or effects that last more than one slot.
- J3 failed, and the gain is not monotone over the whole range. g1 gains peak at Δ 20 s (6 and 8 of 8). At 25 s it gains in 0 and 3 of 8 cells, and at 30 s in none; it loses in 8 and 6 of 8 there, with m 0.16 and 0.20. So "Δ sets how long a committed slot lasts" does not explain why the gain ends above 20 s.

## Exploratory (not in the plan; not judged)
- **g★ beat skip-only almost everywhere.** It lowered delay in 114 of 128 (point, cell) combinations, including 7 of 8 at Δ 10 s, where g1 never won, and raised it in 1. It cut blocked green in 124 of 128. In 114 of those, delay fell too. g1 cut blocked green in 93 of 128, but delay fell in only 42 of them. This bears on the research question: here, cutting blocked green by looking one slot ahead lowered delay almost every time, and cutting it with the occupancy penalty usually did not. g★ knows the downstream signal schedule and the exact model, so it is an idealised device, not a proposed controller.
- The peak at Δ 20 s matches the short link's green (20 s). With decision phase 0, decisions then fall exactly on the short link's signal changes. g0 also agrees with the oracle most there (e 0.054 at ℓ 0). This is a candidate, untested. The earlier timing test found no grid lock at Δ 15 s with 6 s lost time (`RESULTS.md`).

## Threats
Hypotheses written after the ratio results. The oracle looks one slot ahead, ignores arrivals during the slot and counts crossings, not delay. m counts picks, not their size. n_gain is coarse (0–8). One green/red setting, one link length, decision phase 0. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.

## Table
m and e are means over the 8 cells (m: share of g0–g1 disagreements where g1 matches the oracle, measured in g0 runs; e: share of g0's decisions during S red that differ from the oracle).

| Δ | ℓ | g1 gain | g1 loss | g★ gain | g★ loss | mean Δdelay g1 (k veh·s) | mean Δdelay g★ | mean m | mean e |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 0 | 0 | 5 | 7 | 0 | +2.7 | -3.5 | 0.62 | 0.143 |
| 12 | 0 | 2 | 3 | 7 | 0 | -2.0 | -10.9 | 0.71 | 0.160 |
| 14 | 0 | 1 | 4 | 7 | 0 | +0.9 | -5.4 | 0.68 | 0.156 |
| 16 | 0 | 0 | 4 | 8 | 0 | +1.5 | -11.6 | 0.71 | 0.158 |
| 18 | 0 | 2 | 3 | 8 | 0 | -1.6 | -23.4 | 0.64 | 0.128 |
| 20 | 0 | 6 | 0 | 8 | 0 | -5.4 | -9.3 | 0.85 | 0.054 |
| 25 | 0 | 0 | 2 | 8 | 0 | +0.8 | -10.3 | 0.62 | 0.082 |
| 30 | 0 | 0 | 8 | 4 | 0 | +7.8 | -5.6 | 0.16 | 0.062 |
| 10 | 4 | 0 | 5 | 6 | 1 | +7.3 | -6.5 | 0.59 | 0.164 |
| 12 | 4 | 4 | 1 | 8 | 0 | -3.3 | -18.4 | 0.78 | 0.176 |
| 14 | 4 | 6 | 0 | 8 | 0 | -5.9 | -16.6 | 0.78 | 0.237 |
| 16 | 4 | 5 | 0 | 8 | 0 | -5.3 | -24.9 | 0.79 | 0.234 |
| 18 | 4 | 5 | 2 | 8 | 0 | -2.0 | -25.5 | 0.67 | 0.189 |
| 20 | 4 | 8 | 0 | 8 | 0 | -7.8 | -11.7 | 0.93 | 0.125 |
| 25 | 4 | 3 | 2 | 8 | 0 | +0.3 | -12.3 | 0.66 | 0.112 |
| 30 | 4 | 0 | 6 | 3 | 0 | +5.1 | -6.2 | 0.20 | 0.109 |

