# Lost-time ratio results — is the penalty's gain set by ℓ/Δ? (2026-12-25)

Plan: `RATIO_PLAN.md` (committed before code and run, 0515e78). Code and tests: `timing.py` (`ratio`), `test_ratio.py` (fd32015). Run: 16,320 runs, seeds 1200–1259, under 7 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, green 20 s, red 40 s, decision phase 0. Δdelay = g1 − g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). n_gain = cells (of 8) with the interval below 0.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| F0 anchor: n_gain ≥ 4 at (6, 15) | 6 | yes |
| F1 ratio: equal ℓ/Δ within 1, and ≤ 1 at (9, 15), (12, 20) | groups 0/0/6, 0/2/8, 0/6/8, 0/4/6; split points 4 and 6 | no |
| F2 usable green: ≥ 4 at (9, 15), (12, 20), and equal Δ − ℓ within 1 | split points yes; pairs 0/4, 0/6, 2/8 | no |
| F3 lost time alone | ℓ = 0: 0/0/6, ℓ = 6: 0/6/8 | no |
| F4 decision interval alone | Δ = 10: 0–3, Δ = 15: 0–6, Δ = 20: 6–8 | no |

Claude's expectation in the plan was F0 and F1 hold. F1 failed in both parts. **The switching-budget derivation is contradicted**: at (12, 20) both rules switch far above s* (0.72–0.82 against s* 0.37–0.46), and that is where the penalty's gain is largest (−43k veh·s on average, 6 of 8 cells).

## Reading (by the plan's table)
None of the four laws holds; the n_gain table is the result. What it shows:
- **The decision interval is the strongest factor, though not the only one.** At 10 s decisions the penalty almost never wins (0 of 8 cells at ℓ = 0, 2, 4, 6; 3 at ℓ = 8). At 20 s decisions it wins in 6–8 of 8 cells at every lost time tried, **including ℓ = 0** (6 of 8). At 15 s decisions it depends on lost time: 0 cells at ℓ = 0, 1–2 at ℓ = 2–3, 5–6 at ℓ = 4–6.
- This corrects an earlier statement: "the penalty only wins when switches cost lost time" (`../../20261224/ctm/HEAVY_RESULTS.md`) holds at 15 s decisions, not at 20 s.

## Exploratory (not in the plan; not judged)
- At (12, 20) g1 switches less than g0 (switch share 0.72 against 0.82), and the gain is largest there. At most points the two rules switch about equally. A gain from switching less under heavy lost time is a candidate, not tested.
- These are at green 20 s, red 40 s, 5 cells. In the deductive run (green 30 s) 20 s decisions gave gains only at some reds (`DEDUCE_RESULTS.md`), so the decision-interval effect also depends on the downstream signal.

## Threats
Hypotheses written after the decision-interval results. n_gain is coarse (0–8). One downstream setting and one link length. The derivation of s* ignores the short link. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.

## Table
| ℓ | Δ | ℓ/Δ | Δ − ℓ | gain cells | loss cells | mean Δdelay (k veh·s) | switch share g0 | g1 | s* 650 / 700 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 10 | 0.00 | 10 | 0 | 8 | +2.9 | 0.46 | 0.48 | ∞ / ∞ |
| 0 | 15 | 0.00 | 15 | 0 | 4 | +8.0 | 0.56 | 0.61 | ∞ / ∞ |
| 0 | 20 | 0.00 | 20 | 6 | 0 | -5.6 | 0.71 | 0.72 | ∞ / ∞ |
| 2 | 20 | 0.10 | 18 | 8 | 0 | -6.7 | 0.72 | 0.72 | 2.78 / 2.22 |
| 2 | 15 | 0.13 | 13 | 1 | 2 | +4.6 | 0.57 | 0.62 | 2.08 / 1.67 |
| 2 | 10 | 0.20 | 8 | 0 | 7 | +5.1 | 0.44 | 0.46 | 1.39 / 1.11 |
| 3 | 15 | 0.20 | 12 | 2 | 2 | +4.4 | 0.57 | 0.62 | 1.39 / 1.11 |
| 4 | 20 | 0.20 | 16 | 8 | 0 | -8.3 | 0.72 | 0.73 | 1.39 / 1.11 |
| 4 | 15 | 0.27 | 11 | 5 | 2 | -1.4 | 0.58 | 0.63 | 1.04 / 0.83 |
| 6 | 20 | 0.30 | 14 | 8 | 0 | -9.7 | 0.73 | 0.74 | 0.93 / 0.74 |
| 4 | 10 | 0.40 | 6 | 0 | 6 | +7.8 | 0.41 | 0.44 | 0.69 / 0.56 |
| 6 | 15 | 0.40 | 9 | 6 | 1 | -13.3 | 0.62 | 0.62 | 0.69 / 0.56 |
| 8 | 20 | 0.40 | 12 | 8 | 0 | -15.2 | 0.77 | 0.74 | 0.69 / 0.56 |
| 6 | 10 | 0.60 | 4 | 0 | 8 | +13.4 | 0.40 | 0.43 | 0.46 / 0.37 |
| 9 | 15 | 0.60 | 6 | 4 | 2 | -8.0 | 0.60 | 0.58 | 0.46 / 0.37 |
| 12 | 20 | 0.60 | 8 | 6 | 0 | -43.1 | 0.82 | 0.72 | 0.46 / 0.37 |
| 8 | 10 | 0.80 | 2 | 3 | 3 | +4.6 | 0.40 | 0.41 | 0.35 / 0.28 |

