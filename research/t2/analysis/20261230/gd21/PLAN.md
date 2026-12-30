# Is the low pre-green pick-A at Δ 20 r 50–54 the `entry` skip? — skip-flag probe on fresh seeds (2026-12-30)

Status: PROPOSED, committed before code and run, following `../../20261229/gd20/RESULTS.md` (61ecf60b); synthetic and uncalibrated, plan by Claude (dispatch DSP-079).

## Where this comes from
Gd-20 (seeds 1720–1759) failed N4: pooled over the pre-green residues r 50–58, gd picked A in 0.459 of decisions though the mean estimate margin est[A] − est[B] was +4.43. The split was r 50/52/54 pick-A 0.371/0.287/0.418 (margin +2.13/+3.12/+5.23, S occupancy 3.78/4.10/3.79) against r 56/58 0.603/0.617. The gd-20 probe logged only the returned pick, so reading the low pick-A at r 50–54 as the `entry` skip of `ctm.count_pick` (`can_send(A)` false while `can_send(B)` true) was an inference from the code. A rival reading is that the pre-skip pick was already B in those decisions: a positive mean margin can hide many decisions with est[A] ≤ est[B] + EPS, where the rule keeps or picks B before any skip.

## Design
Same as `../../20261229/gd20/PLAN.md` except the seeds and the spy: C 60 (green 20, red 40), ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells; Δ 20 on the 2 s lattice, phases 0, 2, …, 18; rule gd only. `ctm.py` and `gd30.py` are unchanged.

Seeds: **3100–3139** (40 fresh seeds; disjoint from gd-20's 1720–1759 and from every `SEEDS` range found in `research/` on 2026-12-30). Runs: 10 × 8 × 40 = 3,200.

Spy: wraps `ctm.count_pick` as gd-20 did, returns its result untouched, and additionally records at each decision the current phase argument, the pre-skip pick (recomputed from the returned estimates by the rule's own line: other if est[other] > est[phase] + EPS else phase), `can_send(A)`, `can_send(B)` (calling `ctm.can_send` with the same test), and the skip flag = (returned pick ≠ pre-skip pick).

Aggregated outputs: one residue row per (phase, cell, r) with gd-20's sums plus counts of pre-skip A, skip, skip from A (pre A, returned B), skip from B, can_send A false, can_send B false; one phase row per (phase, cell) with mean delay and mean decisions.

## Hypotheses (fixed now)
- **K1 wiring.** For every decision, skip = 1 only when can_send(pre) is false and can_send(other) is true, and returned pick = pre otherwise; one-seed probe delay equals a direct `ctm.simulate("gd", ...)` delay within 0.01.
- **K2 the gd-20 split replicates on fresh seeds.** Pooled returned pick-A at r ∈ {50, 52, 54} ≤ 0.45 and at r ∈ {56, 58} ≥ 0.55.
- **K3 the skip carries the low pick-A.** Pooled over r ∈ {50, 52, 54}: pre-skip pick-A ≥ 0.55, and skip-from-A decisions are ≥ 0.5 of the returned-B decisions.
- **K4 the skip is concentrated at r 50–54.** The skip-from-A rate (skip-from-A / decisions) at r ∈ {50, 52, 54} exceeds that at r ∈ {56, 58} by ≥ 0.15.

## Reading
| outcome | reading within this model |
| --- | --- |
| K1 fails | the probe is wrong; nothing else is read |
| K2 fails | the gd-20 r 50–54 / 56–58 split is seed-specific; K3–K4 are reported but not read as explaining gd-20 |
| K2, K3, K4 hold | the gd-20 inference is confirmed: the estimate prefers A at r 50–54 and the `entry` skip turns it to B |
| K3 fails on pre-skip pick-A | the rival holds: the pre-skip pick is already B in most r 50–54 decisions, so the low pick-A is the estimate/phase-keep rule, not the skip |
| K3 holds, K4 fails | the skip turns A to B at r 50–54 but just as often at r 56–58; the split comes from elsewhere |

## Tests before running
1. Wiring (K1 subset): one seed, one cell: probe delay = direct `ctm.simulate("gd", ...)` delay within 0.01; every logged decision satisfies the K1 relation.
2. Pre-skip recompute matches the rule on synthetic estimates (ties keep the phase).
3. Seeds: 40, 3100–3139, disjoint from 1720–1759.
4. Aggregation: skip-from-A + skip-from-B = skip ≤ n; pick-A ≤ n; pre-A ≤ n.
5. gd-20 tests stay green.

## Threats
- Decision-time state is an association with the phase-level delay, not an intervention; a skip does not say which pick was right.
- Fresh seeds give no join to the gcdphase sweep means; only delay per phase from this probe is reported.
- 2 s lattice only; one cycle, one lost time, one slot, 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Code, run and reading by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
