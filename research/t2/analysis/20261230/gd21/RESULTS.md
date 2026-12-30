# Gd-21 results — is the low pre-green pick-A at Δ 20 r 50–54 the `entry` skip? (2026-12-30)

Plan: `PLAN.md`, committed before code and run; code and tests `gd21.py`, `test_gd21.py` (5 tests pass, gd-20's 6 stay green); summary `summarize.py`. Run: 80 conditions × 40 fresh seeds 3100–3139 = 3,200 probe runs, 97 s on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| K1 wiring: skip only when can_send(pre) false and can_send(other) true; probe delay = direct gd delay | 0 violating decisions over 3,200 runs; one-seed delay match to 0.01 (test 1) | yes |
| K2 gd-20 split replicates: pick-A r 50–54 ≤ 0.45, r 56–58 ≥ 0.55 | 0.359 and 0.610 (gd-20: 0.359 and 0.610) | yes |
| K3 skip carries the low pick-A: pre-skip pick-A r 50–54 ≥ 0.55 and skip-from-A ≥ 0.5 of returned B | pre-skip pick-A 0.809; skip-from-A is 0.702 of returned-B decisions | yes |
| K4 skip concentrated at r 50–54: skip-from-A rate exceeds r 56–58 by ≥ 0.15 | 0.450 vs 0.305, difference 0.145 | **no** (by 0.005) |

## Pre-green residues (pooled 8 cells × 40 seeds)

| r | pick-A | pre-skip A | skip A→B | margin | S occ | can_send A false | can_send B false |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 0.360 | 0.747 | 0.387 | +2.06 | 3.78 | 0.473 | 0.005 |
| 52 | 0.291 | 0.789 | 0.498 | +3.11 | 4.06 | 0.562 | 0.004 |
| 54 | 0.424 | 0.890 | 0.466 | +5.26 | 3.75 | 0.502 | 0.005 |
| 56 | 0.608 | 0.909 | 0.300 | +5.64 | 3.71 | 0.474 | 0.469 |
| 58 | 0.612 | 0.921 | 0.309 | +5.84 | 3.80 | 0.490 | 0.478 |

Full 30-residue table: `python summarize.py`.

## Reading (by the plan's table)

**The gd-20 inference is confirmed on fresh seeds: at r 50–54 the estimate prefers A and the `entry` skip turns it to B.** The split replicates to three decimals (0.359 / 0.610), the pre-skip pick is A in 0.809 of r 50–54 decisions, and 0.702 of the returned-B decisions there are skips from A. The rival reading (pre-skip pick already B) fails.

**K4 failed narrowly: the skip from A also fires at r 56–58 (0.305), so its concentration at r 50–54 is 0.145, not ≥ 0.15.** Exploratory, not judged by the plan: can_send(A) is false about equally often at r 50–54 (0.47–0.56) and r 56–58 (0.47–0.49); what differs is can_send(B), false in 0.004–0.005 of r 50–54 decisions but 0.47–0.48 at r 56–58. Since the skip needs the other approach able to send, B's own blocking at r 56–58 removes about half of the A→B skips there. The phase-level delay is not joined to the gcdphase sweep (fresh seeds); per-phase mean delays are in `phase.csv`.

## Threats

- Decision-time state is an association, not an intervention; a skip does not say which pick was right.
- 2 s lattice only; one cycle (C 60), ℓ 0, Δ 20, 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Nothing here is about real roads.
