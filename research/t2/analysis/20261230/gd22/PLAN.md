# Does the `entry` skip in the pre-green window cost delay? — intervention on the count look-ahead gd at Δ 20 (2026-12-30)

Status: PROPOSED, committed before code and run, following `../gd21/RESULTS.md` (26a183ad); synthetic and uncalibrated, plan by Claude.

## Where this comes from
Gd-21 confirmed on fresh seeds that at Δ 20, C 60 the low pre-green pick-A at r 50–54 is the `entry` skip of `ctm.count_pick`: the estimate prefers A (pre-skip pick-A 0.809) and the skip turns 0.702 of the returned-B decisions there into B because A's head vehicle cannot enter the full short link S *now*, although S turns green inside the 20 s slot. K4 (skip concentrated at r 50–54) failed by 0.005. Gd-21 is an association: it does not say whether the skip or the estimate was right. Gd-20 found that the phases whose pre-green residue is r 56–58 (where the skip fires less) gained more (−17.1k, −24.0k) than those at r 50–54 (−15.7k, −8.9k, −13.9k), which points to the skip costing delay, but the phases also differ in their other two residues.

This run intervenes: it switches the skip off where the signal plan says S turns green inside the slot, and nowhere else.

## Design
Junction, demand and grid as gd-20/gd-21: C 60 (green 20, red 40), ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells of `timing.cells()`; Δ 20 on the 2 s lattice, phases 0, 2, …, 18. `ctm.py` is unchanged; variants wrap `ctm.count_pick`.

Rules (same seed, same arrivals, paired):
- **g0**: reference, unchanged (for context only; not judged).
- **gd**: the count look-ahead as in gd-20/21, unchanged.
- **gdP** (plan-aware skip): as gd, except that at a decision where S is red now and S is green for at least one second of [t, t + Δ) (the pre-green window), the pick before the skip is returned. Elsewhere gdP returns gd's pick. At Δ 20 the window holds the even residues r 42–58, so phase 0 (coset 0, 20, 40) never meets it.
- **gdN** (no skip): the pick before the skip is returned at every decision.

Seeds: **3200–3259** (60 fresh seeds; disjoint from every `SEEDS` range found in `research/` on 2026-12-30). Runs: 10 phases × 8 cells × 60 seeds × 4 rules = 19,200.

Outputs per run: delay (veh·s, `ctm.delay` with free-flow profiles), `blocked_s` (seconds the served approach has green but its head vehicle cannot move), switches. Per (phase, cell) and rule pair: paired mean difference over the 60 seeds and a 95 % bootstrap CI (2,000 resamples, `base.boot_ci`). A cell *gains* when the CI of d_delay lies below 0, *loses* when it lies above 0. "Pooled" = mean of the per-seed paired differences over all seeds and cells of the set, with a bootstrap CI over those pooled differences.

Sets: **pre-green phases** p 10–18 (their coset holds r 50–58; 40 cells); **early-window phases** p 2–8 (coset holds r 42–48; 32 cells); **phase 0** (8 cells).

## Hypotheses (fixed now)
- **Q1 wiring.** (a) At phase 0, gdP delay equals gd delay for every seed and cell (difference 0 within 1e-9). (b) On one seed and cell, gdN's returned pick equals the pre-skip pick at every decision, and gdP's returned pick equals the pre-skip pick inside the window and gd's pick outside it. (c) gd delay equals the gd-21 probe delay on a shared check seed within 0.01.
- **Q2 the skip costs delay in the pre-green window.** Over the 40 pre-green cells: pooled d_delay(gdP − gd) < 0 with CI below 0, and n_gain ≥ n_loss + 5.
- **Q3 the price is blocked green.** Over the 40 pre-green cells: pooled d_blocked_s(gdP − gd) > 0 with CI above 0.
- **Q4 the skip helps outside the window.** Over all 80 cells: pooled d_delay(gdN − gdP) > 0 with CI above 0.
- **Q5 blocked green and delay come apart.** In at least 10 of the 40 pre-green cells, d_blocked_s(gdP − gd) has CI above 0 while d_delay(gdP − gd) has CI below 0.

## Reading
| outcome | reading within this model |
| --- | --- |
| Q1 fails | the wrapper is wrong; nothing else is read |
| Q2 holds | following the count estimate across the pre-green window beats the `entry` skip; gd-21's skip is a cost, and a plan-aware skip is a better rule at Δ 20 |
| Q2 fails, pooled d_delay CI above 0 | the skip is right in the window; the estimate's A preference at r 50–54 is wrong (likely its neglect of travel time and start-up) |
| Q2 fails otherwise | the skip neither helps nor hurts on average in the window; the gd-20 phase split comes from the other residues |
| Q3 holds with Q2 | less delay is bought with more blocked green, a direct counterexample to "less blocked green, less delay" (bears on the research question and on SUMMARY N3/S10) |
| Q4 fails | the skip is not needed outside the window either; gd without the skip is as good |
| Q5 holds | the decoupling shows cell by cell, not only pooled |

## Tests before running
1. Q1(b): wrapper picks on one seed and cell for gdN and gdP against the logged pre-skip pick and the window flag.
2. Window: at Δ 20, C 60 (green 20, red 40), the window flag over even residues is exactly {42, …, 58}.
3. Q1(a) on 3 seeds × 2 cells at phase 0: gdP delay = gd delay.
4. Seeds: 60, 3200–3259, disjoint from 3100–3139 and 1720–1759.
5. Wrapper is restored after each run (count_pick is the original object afterwards, also after an exception).
6. gd-20 and gd-21 tests stay green.

## Threats
- A rule change on one decision changes every later state, so a cell's difference is the total effect of the rule, not of single decisions.
- The window is defined by the signal plan of S; with travel time ignored by the estimate, gdP may pick A one slot early in cells where S drains slowly.
- 2 s lattice only; one cycle (C 60), ℓ 0, Δ 20, 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Code, run and reading by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
