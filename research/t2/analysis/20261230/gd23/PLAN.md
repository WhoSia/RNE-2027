# Does dropping the `entry` skip keep its gain with lost time and other decision intervals? (2026-12-30)

Status: PROPOSED, committed before code and run, following `../gd22/RESULTS.md` (2736bc85); synthetic and uncalibrated, plan by Claude.

## Where this comes from
Gd-22 found at C 60, Δ 20, ℓ 0 that the count look-ahead without the `entry` skip (gdN) cut gd's delay by 39,551 veh·s per run over 80 cells (68 gain, 8 loss) and beat g0 in every cell. Its main threat: with ℓ 0 a switch into an approach that cannot send costs nothing at the switch, which is exactly what the skip exists to avoid. Gd-22 also tested only Δ 20; at Δ 10 the count rule lost to skip-only in 5–7 of 8 cells (`../../20261226/lookahead/RESULTS.md`, S11).

## Design
C 60 (green 20, red 40), `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells. Decision intervals Δ ∈ {10, 15, 20, 30} × lost time ℓ ∈ {0, 4} s. Grid phases on a 5 s lattice below Δ (Δ 10: 0, 5; Δ 15: 0, 5, 10; Δ 20: 0, 5, 10, 15; Δ 30: 0, 5, …, 25), so each (Δ, ℓ) point is averaged over its phases (15 phases per ℓ). Rules g0, gd, gdN (gdN = gd-22's wrapper: the pick before the skip at every decision). `ctm.py` unchanged.

Seeds: **3300–3339** (40 fresh seeds, disjoint from 3100–3139, 3200–3259 and every `SEEDS` range in `research/` on 2026-12-30). Runs: 15 phases × 2 ℓ × 8 cells × 40 seeds × 3 rules = 28,800.

Per (Δ, ℓ) point: pooled d_delay = mean over its phases × cells × seeds of paired differences, 95 % bootstrap CI (2,000 resamples); cell-level gain/loss counts over (phase, cell) as in gd-22.

## Hypotheses (fixed now)
- **R1 replication.** At (Δ 20, ℓ 0) pooled d_delay(gdN − gd) < 0 with CI below 0.
- **R2 across intervals at ℓ 0.** At each of Δ 10, 15, 30 (ℓ 0): pooled d_delay(gdN − gd) < 0 with CI below 0.
- **R3 with lost time.** At ℓ 4: pooled d_delay(gdN − gd) < 0 with CI below 0 at ≥ 3 of the 4 intervals.
- **R4 against skip-only.** pooled d_delay(gdN − g0) < 0 with CI below 0 at all 8 (Δ, ℓ) points.
- **R5 the Δ 10 counterexample.** At (Δ 10, ℓ 0) and (Δ 10, ℓ 4), pooled d_delay(gd − g0) ≥ 0 or its CI crosses 0 (the count rule with the skip does not beat skip-only at Δ 10), while gdN − g0 has CI below 0 at both.

## Reading
| outcome | reading within this model |
| --- | --- |
| R1 fails | gd-22 does not replicate on fresh seeds and a 5 s phase lattice; nothing else is read as general |
| R1, R2, R3 hold | the `entry` skip is a cost for the count look-ahead across decision intervals and with 4 s lost time |
| R3 fails | lost time restores the skip's value; the gd-22 gain is a feature of free switching |
| R4 holds | gdN is the better count rule against skip-only at every tested point |
| R5 holds | the Δ 10 failure of the count look-ahead (S11) was the skip, not the count's neglect of travel time |

## Tests before running
1. gdN wrapper returns the pre-skip pick at every decision on one seed at Δ 15, ℓ 4, phase 5.
2. gd delay at (Δ 20, ℓ 0, phase 0) equals gd-22's `run_rule("gd", …)` on a shared seed.
3. Phase lattice: 2, 3, 4, 6 phases for Δ 10, 15, 20, 30; 15 in all; conditions × seeds × rules = 28,800.
4. Seeds fresh and disjoint as stated.
5. gd-22 tests stay green.

## Threats
- The 5 s lattice under-samples the phase lock at Δ 20 and Δ 30 (gcd with C 60 high); pooled means average over it.
- ℓ 4 only; one cycle, one green/red split, one short-link length; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Code, run and reading by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
