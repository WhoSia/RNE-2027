# Gd-22 results — does the `entry` skip in the pre-green window cost delay? (2026-12-30)

Plan: `PLAN.md`, committed before code and run (bb1b7235); code and tests `gd22.py`, `test_gd22.py` (3a65e93, 6 tests pass; gd-20's 6 and gd-21's 5 stay green); summary `summarize.py`. Run: 80 conditions × 60 fresh seeds 3200–3259 × 4 rules = 19,200 runs, 9 min 31 s on 4 processes. Per-seed paired differences in `diffs.csv`. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| Q1 wiring: gdP = gd at phase 0; wrapper picks; gd = gd-21 probe | max \|gdP − gd\| at phase 0 = 0 over 480 runs; tests 1, 3, 6 pass | yes |
| Q2 skip costs delay in the pre-green window (p 10–18, 40 cells): pooled d_delay(gdP − gd) < 0 with CI below 0, n_gain ≥ n_loss + 5 | −27,005 veh·s [−28,374, −25,706]; 35 gain, 0 loss | yes |
| Q3 the price is blocked green: pooled d_blocked_s(gdP − gd) > 0 with CI above 0 | −14.3 s [−20.2, −8.6] | **no** (opposite sign) |
| Q4 the skip helps outside the window: pooled d_delay(gdN − gdP) > 0 over 80 cells | −24,203 [−25,181, −23,240]; 43 gain, 0 loss | **no** (opposite sign) |
| Q5 blocked green up and delay down in ≥ 10 of 40 pre-green cells | 18 of 40 | yes |

## Pooled differences (veh·s per 1800 s run; mean of paired seed differences, 95 % bootstrap CI)

| set | pair | d_delay | gain / loss cells | d_blocked_s |
| --- | --- | --- | --- | --- |
| pre-green p 10–18 (40) | gdP − gd | −27,005 [−28,374, −25,706] | 35 / 0 | −14.3 [−20.2, −8.6] |
| pre-green p 10–18 (40) | gdN − gdP | −7,642 [−8,375, −6,921] | 15 / 0 | +8.0 [+5.6, +10.4] |
| early p 2–8 (32) | gdP − gd | −4,611 [−5,212, −4,024] | 11 / 11 | −1.4 [−3.9, +1.0] |
| early p 2–8 (32) | gdN − gdP | −41,586 [−43,427, −39,844] | 20 / 0 | +10.3 [+6.7, +13.9] |
| phase 0 (8) | gdN − gd | −37,481 [−40,074, −34,909] | 8 / 0 | +86.0 [+77.1, +94.6] |
| all (80) | gd − g0 | −12,715 [−13,282, −12,149] | 80 / 0 | −84.3 |
| all (80) | gdP − g0 | −28,062 [−29,023, −27,189] | 76 / 0 | −92.1 |
| all (80) | gdN − gd | −39,551 [−40,644, −38,467] | 68 / 8 | +9.0 [+4.9, +13.0] |

Mean delay per run over the 80 cells: g0 94,385, gd 81,670, gdP 66,323, gdN 42,120 veh·s.

## Reading (by the plan's table)

**Q2 held: in the pre-green window the count estimate is right and the `entry` skip is wrong.** Returning the pick before the skip only where S turns green inside the slot cut gd's delay by 27,005 veh·s per run in the pre-green phases (35 of 40 cells gain, none lose) and more than doubled gd's gain over g0 there (−16,554 to −43,559). This settles the question gd-21 could not: the A-preference at r 50–54 that the skip overrides was the better pick.

**Q4 failed the other way: the skip costs delay outside the window too.** Removing it everywhere (gdN) cut delay a further 24,203 veh·s over all 80 cells (43 gain, 0 loss), and at phase 0, where gdP is gd, by 37,481 (8 of 8). Within this model the `entry` skip makes the count look-ahead worse at every phase of Δ 20; gdN beats g0 in all 80 cells on the cell means (exploratory, no CI on that pair).

**Q3 failed and Q5 held: blocked green and delay do not move together.** Pooled over the pre-green cells gdP had slightly *less* blocked green than gd (−14 s), but in 18 of 40 cells it had more blocked green (CI above 0) while delay fell (CI below 0); gdN has more blocked green than gd pooled over all cells (+9 s) and far less delay. One seed shows the size: one_block, 700 veh/h, p 0.75, phase 12, seed 3200 — gdP and gdN give A 1,020 s of green instead of gd's 712, blocked green 371 s instead of 161, and 662 crossings instead of 618, with the upstream wait halved (36,606 against 78,813).

**Exploratory: most of gd's phase lock at Δ 20 is the skip.** The across-phase range of the phase-mean delay is g0 26.9k, gd 36.0k, gdP 64.7k (it fixes only the window phases), gdN 12.3k veh·s. Computed after the verdicts, not judged by the plan.

## Threats

- A rule change on one decision changes every later state; the differences are total effects of the rules, not of single decisions.
- The skip exists in `choose` to avoid green that cannot be used; in this model with ℓ 0 a wasted slot costs nothing at the switch, so the result may change with lost time ℓ > 0 (not tested here).
- 2 s lattice only; one cycle (C 60), ℓ 0, Δ 20, 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Nothing here is about real roads.
