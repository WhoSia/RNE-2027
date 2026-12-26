# Look-ahead results — does cutting blocked green by looking one decision ahead cut total delay? (2026-12-26)

Plan: `PLAN.md` (committed before code and run, 138c1e4). Code and tests: `../../20261224/ctm/ctm.py` (`count_pick`, policies `gd`, `gd0`), `lookahead.py`, `test_lookahead.py` (8b614a3). Run: 28,800 runs, seeds 1400–1459, about 17 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, short-link green 20 s, decision phase 0. Each rule is compared with skip-only g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). "Delay down" and "blocked down" mean the interval is below 0. g★ is the exact one-slot oracle (code name `oracle`).

Deviation from the plan, made before the run: `test_lookahead.py` has a seventh test (the new rules run and conserve vehicles) beyond the six the plan lists.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| K0 g★ delay down in ≥ 80 % of the 48 red-40 combinations | 40 of 48 (0.83) | yes |
| K1 look-ahead: among blocked-down combinations, delay down in ≥ 80 % | 183 of 271 (0.68): g★ 75/90 (0.83), gd 61/93 (0.66), gd0 47/88 (0.53) | no |
| K2 penalty share at least 0.3 below K1 | g1 17 of 70 (0.24), 0.43 below | yes |
| K3 n_gain(gd) ≥ n_gain(g★) − 1 at ≥ 9 of 12 points | 8 of 12; the 4 misses are all at 10 s decisions | no |
| K4 gd0 delay down in ≥ 50 % of 96 | 48 of 96 (0.50) | yes, at the threshold |
| K5 gd n_gain ≥ 6 at ≥ 4 of 6 red-60 points | 2, 0, 8, 7, 6, 8 (Δ 10, 15, 20 × ℓ 0, 6) | yes |

Claude's expectation in the plan was K0, K1, K2 hold, K3 probably, K4 and K5 uncertain. K1 and K3 were wrong.

## Reading (by the plan's table)
K1 failed: **within this model, cutting blocked green does not reliably cut delay even with look-ahead.** The look-ahead rules cut blocked green in 271 of 288 combinations, but delay fell in only 183 of those.

What the failure is made of:
- **The share falls with how well the rule predicts.** Among combinations where blocked green fell, delay fell in 0.83 of them for the exact copy g★, 0.66 for the count rule gd, 0.53 for gd0 (current signal only) and 0.24 for the penalty g1 (K2 held). This ordering is a reading of the table, not a planned test.
- **10 s decisions are the clear counterexample.** There gd and gd0 cut blocked green in 6–8 of 8 cells and raised delay in 5–7 of 8, at both reds. g★ still won there (4–7 of 8). So the count rule's simplifications (no travel time, no arrivals) matter most when decisions are frequent.

## What held
- K5: at red 60 s, where the penalty won in at most 1 of 8 cells, gd won in 6–8 of 8 at 15 and 20 s decisions. The long-red failure is not shared by look-ahead, so it belongs to the penalty, not to the junction.
- At 15–20 s decisions gd won in 6–8 of 8 cells at every point except one (red 60, 20 s, no lost time: 6 of 8), and lost in at most 1.
- K4 held exactly at the threshold.

## Exploratory (not in the plan; not judged)
- Knowing the signal plan mattered at red 60 s with 15 s decisions: gd won in 8 and 7 of 8 cells, gd0 in 2 and 0. With 20 s decisions, which match the 20 s green, the two did not differ.
- Over all 96 combinations, mean Δdelay was −12.1k veh·s for g★, −0.4k for gd, +4.3k for gd0 and +5.9k for g1.

## Threats
K1 and K2 were written after the exploratory result of 2026-12-25; new seeds guard only against noise. Shares mix rules and cells. gd ignores travel time and arrivals and is given the signal plan of a link one block away; g★ knows the exact model. One green length, two reds, decision phase 0. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.

## Table
Cells of 8 with delay down / up, and with blocked green down, for each rule against g0.

| red | Δ | ℓ | g1 gain/loss | g★ gain/loss | gd gain/loss | gd0 gain/loss | blocked down g1 / g★ / gd / gd0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 40 | 10 | 0 | 0/6 | 7/0 | 1/6 | 1/6 | 6 / 8 / 8 / 8 |
| 40 | 10 | 6 | 0/8 | 4/0 | 0/7 | 0/7 | 6 / 6 / 8 / 8 |
| 40 | 15 | 0 | 0/4 | 5/2 | 6/2 | 6/2 | 5 / 8 / 8 / 8 |
| 40 | 15 | 6 | 6/0 | 8/0 | 8/0 | 8/0 | 4 / 6 / 7 / 7 |
| 40 | 20 | 0 | 5/0 | 8/0 | 8/0 | 7/0 | 8 / 8 / 8 / 8 |
| 40 | 20 | 6 | 7/0 | 8/0 | 8/0 | 8/0 | 8 / 8 / 8 / 8 |
| 60 | 10 | 0 | 0/4 | 7/0 | 2/5 | 2/5 | 5 / 8 / 8 / 8 |
| 60 | 10 | 6 | 0/6 | 4/1 | 0/6 | 0/6 | 6 / 6 / 6 / 6 |
| 60 | 15 | 0 | 0/4 | 7/0 | 8/0 | 2/5 | 6 / 8 / 8 / 6 |
| 60 | 15 | 6 | 0/3 | 8/0 | 7/0 | 0/8 | 6 / 8 / 8 / 5 |
| 60 | 20 | 0 | 0/4 | 6/1 | 6/1 | 6/1 | 4 / 8 / 8 / 8 |
| 60 | 20 | 6 | 1/4 | 8/0 | 8/0 | 8/0 | 6 / 8 / 8 / 8 |

g1: delay down 19/96, up 43; blocked down 70; both 17; mean Δdelay +5.9k veh·s
oracle: delay down 80/96, up 4; blocked down 90; both 75; mean Δdelay -12.1k veh·s
gd: delay down 62/96, up 27; blocked down 93; both 61; mean Δdelay -0.4k veh·s
gd0: delay down 48/96, up 40; blocked down 88; both 47; mean Δdelay +4.3k veh·s
