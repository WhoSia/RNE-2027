# Deductive boundary results — does a law built from the model place the end of the penalty's gain? (2026-12-25)

Plan: `DEDUCE_PLAN.md` (committed before code and run, 1fc5e04; two predicted numbers corrected before the run, 1677331). Code and tests: `timing.py` (`deduce`), `test_deduce.py` (32cabce). Run: 60,480 runs, seeds 1100–1159, about 28 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), green 30 s, lost time 6 s per switch, decision phase 0. Δdelay = g1 − g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). Boundary R*_obs as defined in the plan (smallest red at which the interval is not below 0, minus 5 s; only for combinations with a gain at red 20 s).

The two derived wave times hold exactly in the CTM: with S red and fed at capacity it is full after 2L s, and after green onset its entrance first has room after L s, for L = 5, 15 and 25 (`test_deduce.py`).

## Verdicts, by the plan's rules

| item | result | by the rule |
| --- | --- | --- |
| E0 gain exists at L = 5, Δ = 15 s | 5 of 8 cells | held |
| E_L storage, R*(L 25) − R*(L 5) ≥ +10 s | no combination at L = 25, Δ = 15 s has a gain at red 20 s | not testable, so not supported |
| E_Δ decisions, R*(Δ 20) − R*(Δ 10) ≥ +15 s | +20 s, from 1 and 2 combinations | passes the rule |
| E_λ saturation, R*(p .75) − R*(p .5) ≤ −10 s | −26.7 s, from 3 and 2 combinations | passes the rule |
| mean absolute error | D4 9.9 s, D1 10.3, D3 10.6, D2 13.4 (12 combinations) | D4 best, just inside 10 s |

Claude's expectation in the plan: E0 holds, D2 fails, a slight lean to D3. E0 held; D3 could not be tested; D2 passed its own direction test on 5 combinations but has the largest error.

## Reading
**The plan's question has almost no data to answer it.** Only 12 of the 72 (cell, L, Δ) combinations have a gain at red 20 s, so only 12 have a boundary at all. E_Δ and E_λ pass on 1–3 combinations each, and D4's error sits 0.1 s inside the threshold; none of these is evidence for a law. The table's closest row is "no law clearly fits"; within this model none of the four derived laws can be said to place the boundary.

What the run does show is larger than the boundary question: **the penalty's gain is not a short-red effect that ends at some red length; it is present only in a narrow region of decision interval and short-link length.**
- At Δ = 10 s the penalty loses at almost every red (shared-lane cell-reds above 0: 43 of 56 at L = 5, 41 at L = 15, 56 at L = 25).
- At L = 25 cells it almost never wins at Δ = 10 or 15 s (0 and 3 of 56 cell-reds below 0).
- At L = 5, Δ = 15 s the earlier pattern returns with green 30 s: gain at reds 20–50 s on average, loss from 60 s.
- At L = 5, Δ = 20 s there are gains (21 of 56 cell-reds below 0), but mostly not at red 20 s, so the boundary definition does not apply to them.

So "the gain ends when the red reaches about 45 s" was a description of one setting (5 cells, 15 s decisions), not a boundary that moves with storage, decisions or demand in the way the derived laws say.

## Exploratory (not in the plan; not judged)
- Mean Δdelay over cells (thousand veh·s) is positive at every red for Δ = 10 s and L = 25 with Δ = 10 or 15 s; near 0 for L = 15 with Δ = 10 or 20 s.
- Why Δ = 15 s with 6 s lost time is the favourable combination is open. One derived quantity not tested: the share of each decision interval lost to a switch, ℓ / Δ (0.6, 0.4, 0.3 for Δ = 10, 15, 20 s).

## Threats
Constants came from one earlier run with green 20 s; this run used green 30 s. The grid step is 10 s. The boundary definition needs a gain at red 20 s, which excludes non-monotone series. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.

## Tables
Observed boundary R*_obs (— = no gain at red 20 s):

| cell | L | slot 10 | slot 15 | slot 20 |
| --- | --- | --- | --- | --- |
| one_block 650 p0.5 | 5 | — | 65 | — |
| one_block 650 p0.5 | 15 | — | 65 | — |
| one_block 650 p0.5 | 25 | — | — | — |
| one_block 650 p0.75 | 5 | — | 45 | — |
| one_block 650 p0.75 | 15 | — | 55 | — |
| one_block 650 p0.75 | 25 | — | — | — |
| one_block 700 p0.5 | 5 | — | 65 | — |
| one_block 700 p0.5 | 15 | — | 45 | — |
| one_block 700 p0.5 | 25 | — | — | — |
| one_block 700 p0.75 | 5 | — | 45 | 55 |
| one_block 700 p0.75 | 15 | — | 45 | — |
| one_block 700 p0.75 | 25 | — | — | — |
| two_block 650 p0.5 | 5 | — | — | — |
| two_block 650 p0.5 | 15 | — | — | — |
| two_block 650 p0.5 | 25 | — | — | — |
| two_block 650 p0.75 | 5 | 25 | — | — |
| two_block 650 p0.75 | 15 | — | — | — |
| two_block 650 p0.75 | 25 | — | — | — |
| two_block 700 p0.5 | 5 | — | — | — |
| two_block 700 p0.5 | 15 | — | — | — |
| two_block 700 p0.5 | 25 | — | — | — |
| two_block 700 p0.75 | 5 | 45 | 25 | — |
| two_block 700 p0.75 | 15 | — | — | — |
| two_block 700 p0.75 | 25 | — | — | — |

mean Δdelay by red (thousand veh·s), averaged over cells, per (L, slot):

| L | slot | R20 | R30 | R40 | R50 | R60 | R70 | R80 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 10 | +24.1 | +26.5 | +16.2 | +14.5 | +12.6 | +19.3 | +12.1 |
| 5 | 15 | -5.3 | -10.8 | -10.3 | -5.5 | +16.3 | +3.4 | +8.9 |
| 5 | 20 | +3.7 | -10.8 | -7.8 | +13.5 | -1.6 | +8.7 | +4.6 |
| 15 | 10 | +4.2 | +3.5 | +3.1 | +3.8 | +4.5 | +4.4 | +4.1 |
| 15 | 15 | -0.2 | -5.7 | -2.9 | -1.5 | -0.6 | -0.6 | -0.3 |
| 15 | 20 | +0.9 | +1.2 | +1.0 | +1.1 | +0.9 | +0.3 | +0.5 |
| 25 | 10 | +12.3 | +12.9 | +6.7 | +5.0 | +5.3 | +4.3 | +3.6 |
| 25 | 15 | +12.6 | +10.7 | +7.1 | +6.3 | +4.4 | +4.1 | +2.5 |
| 25 | 20 | +1.8 | +1.8 | +0.9 | +0.1 | +0.3 | -0.4 | +0.2 |

