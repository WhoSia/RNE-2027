# Does travel time in the count look-ahead fix its short-decision failure? (2026-12-31)

Status: PROPOSED, committed before code and run, following `../../20261230/gd23/RESULTS.md` (fd2f4f2); synthetic and uncalibrated, plan by Claude.

## Where this comes from

Gd-23 left exactly one failure. Dropping the `entry` skip (`entry` test: an approach whose head vehicle cannot enter its link now is skipped) makes the count look-ahead gd beat gd at every (Δ, ℓ) point from 10 to 30 s, but at Δ 10 s the count rule still loses to skip-only g0 with **and** without the skip: gd − g0 = +14,399 (ℓ 0) and +51,125 veh·s per run (ℓ 4), gdN − g0 = +3,987 and +36,954 (R4, R5 failed). So the Δ 10 loss is not the skip.

The standing reading (S11) is that at short decisions the count's simplifications dominate, and the first named suspect is **travel time**. The estimate gives each approach

    room[k] = cells(k) − occupancy(k) + Q × (green seconds of link k's exit inside [t, t + Δ))

as if a vehicle sent across the stopline at time `t` could use every green second of that link's exit inside the slot. In this model the free-flow speed is one cell per second, so a vehicle entering link k at `t` cannot leave it before `t + cells(k)`. Approach B feeds B: 20 cells in `one_block`, 5 cells in `two_block`. Approach A feeds T (20 cells) and S (5 cells). At Δ 10 the slot is shorter than T's transit time, so the estimate credits exit capacity that no vehicle sent now can use, and it credits it unevenly across approaches (T 20 cells, S and B 5).

This run adds that one piece — no other change to the rule — and asks whether it recovers Δ 10.

## Design

Junction, demand and grid as gd-23: C 60 (green 20, red 40), `entry` send test, shared lane (`fifo`), short link S 5 cells, horizon 1800 s, the 8 demand cells of `timing.cells()`. Δ ∈ {10, 15, 20} s × ℓ ∈ {0, 4} s, phases on the 5 s lattice below Δ (Δ 10: 0, 5; Δ 15: 0, 5, 10; Δ 20: 0, 5, 10, 15), so each (Δ, ℓ) point averages over its phases. `ctm.py` unchanged; every variant wraps `ctm.count_pick`.

Rules (same seed, same arrivals, paired):

- **g0**: skip-only reference, unchanged.
- **gd**: the count look-ahead unchanged (wiring and replication).
- **gdT** (travel-time count): the same FIFO walk with the same budget, but link k's future exit green is counted over `[t + cells(k), t + slot)` instead of `[t, t + slot)`: a vehicle sent at the stopline needs `cells(k)` seconds to reach k's exit. Free cells at `t` are unchanged.
- **gdNT**: gdT with the `entry` skip dropped (the pick before the skip at every decision, as gdN in gd-22/23).

Seeds: **3400–3439** (40 fresh seeds, disjoint from 3100–3139, 3200–3259, 3300–3339, 1720–1759, 1400–1459, 1600–1659 and every `SEEDS` range in `research/` on 2026-12-31). Runs: 18 (Δ, ℓ, phase) points × 8 cells × 40 seeds × 4 rules = 23,040.

Outputs per run: delay (veh·s, `ctm.delay` with free-flow profiles), `blocked_s`, switches. Per (Δ, ℓ): pooled d_delay = mean over its phases × cells × seeds of paired differences, 95 % bootstrap CI (2,000 resamples), and gain/loss counts over (phase, cell) by the gd-22 rule (a cell gains when the CI of its paired mean lies below 0, loses when it lies above 0).

## Hypotheses (fixed now)

- **T1 wiring.** (a) The variant with the shift set to 0 reproduces gd's delay exactly on 3 seeds × 2 cells (difference < 1e-6). (b) gdNT's returned pick equals gdT's pre-skip pick at every logged decision on one seed. (c) gd-22 and gd-23 tests stay green.
- **T2 the Δ 10 loss replicates.** At Δ 10 (ℓ 0 and ℓ 4): pooled d_delay(gd − g0) > 0 with CI above 0.
- **T3 the travel-time count beats skip-only at Δ 10.** At Δ 10 (ℓ 0 and ℓ 4): pooled d_delay(gdT − g0) < 0 with CI below 0.
- **T4 the travel-time count beats skip-only at every point.** Pooled d_delay(gdT − g0) < 0 with CI below 0 at all 6 (Δ, ℓ) points.
- **T5 the skip still costs under the travel-time count.** Pooled d_delay(gdNT − gdT) < 0 with CI below 0 at all 6 (Δ, ℓ) points.

Claude's expectation in this plan: T1, T2, T5 held; T3 uncertain (the shift should cut the Δ 10 loss but need not turn it into a gain); T4 likely fails.

## Reading

| outcome | reading within this model |
| --- | --- |
| T1 fails | the wrapper is wrong; nothing else is read |
| T2 fails | the Δ 10 loss of gd is not there on fresh seeds and a 5 s lattice; T3/T4 are read against g0 alone |
| T3 holds | travel time was the missing piece of the count at short decisions; the S11 reading is supported by an intervention, not only by the estimate's shape |
| T3 fails, gdT − g0 CI below the gd − g0 one | the shift shrinks the loss without removing it; travel time is a part, not the whole, of the Δ 10 failure (start-up remains a suspect) |
| T3 fails, gdT not better than gd | travel time is not the lever; the Δ 10 failure belongs to the count's static one-slot view as a whole |
| T4 holds | one count rule with travel time beats skip-only at every tested interval, which gd alone does not (gd-23 R4: 6 of 8) |
| T4 fails at Δ 15/20 | the shift buys Δ 10 at a cost where the count already worked; travel time is not a free improvement |
| T5 holds | the `entry` skip is a cost under the corrected estimate too (gd-23's S22 reading survives the rule change) |
| T5 fails | the skip's value depends on the estimate; removing it was specific to the untravel-timed count |

## Tests before running

1. T1(a): the shift-0 variant's delay equals gd's delay within 1e-6 on 3 seeds × 2 cells at Δ 15, ℓ 4, phase 5.
2. T1(b): gdNT's pick equals gdT's pre-skip pick at every logged decision on one seed at Δ 10, ℓ 0, phase 0.
3. The shifted window: for a 5-cell link with green 20 / red 40, the counted green seconds over [t + 5, t + 10) are 5 at t = 10 (green 10–19) and 0 at t = 40 (red 40–59).
4. Phase lattice: 2, 3, 4 phases for Δ 10, 15, 20; 18 (Δ, ℓ, phase) points; conditions × seeds × rules = 23,040.
5. Seeds fresh and disjoint as stated.
6. `count_pick` is the original object after each run, also after an exception.
7. gd-22 and gd-23 tests stay green.

## Threats

- One rule change at one decision changes every later state, so a cell's difference is the total effect of the rule, not of single decisions.
- The shift is a crude travel-time correction: it does not model start-up, the queue already inside link k, or vehicles that reach the exit exactly at `t + cells(k)`. It is one specific account of "travel time", not the only one.
- One short link length (5 cells) and one `T` length (20 cells), so the shift bites hardest on `T` at Δ 10; with a 25-cell short link the picture would differ (S7).
- 5 s phase lattice only; one cycle (C 60), ℓ 0 and 4 only, 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Code, run and reading by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
