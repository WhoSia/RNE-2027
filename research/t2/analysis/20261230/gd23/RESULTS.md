# Gd-23 results — does dropping the `entry` skip keep its gain with lost time and other decision intervals? (2026-12-30)

Plan: `PLAN.md`, committed before code and run (2ca19ed); code and tests `gd23.py`, `test_gd23.py` (bc19cfd, 4 tests pass; gd-22's 6 stay green); summary `summarize.py`. Run: 30 (Δ, ℓ, phase) points × 8 cells × 40 fresh seeds 3300–3339 × 3 rules = 28,800 runs, 14 min 18 s on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| R1 replication at (Δ 20, ℓ 0): gdN − gd < 0, CI below 0 | −35,813 [−37,902, −33,658] | yes |
| R2 at Δ 10, 15, 30 (ℓ 0) | −10,412, −27,203, −54,679; all CIs below 0 | yes |
| R3 with ℓ 4 at ≥ 3 of 4 intervals | 4 of 4 (−14,171, −31,749, −32,468, −52,666) | yes |
| R4 gdN beats g0 at all 8 points | 6 of 8; at Δ 10 gdN loses to g0 (+3,987 at ℓ 0, +36,954 at ℓ 4) | **no** |
| R5 the Δ 10 failure was the skip | gd loses to g0 at Δ 10 (+14,399, +51,125) but gdN also loses | **no** |

## Pooled d_delay (veh·s per run; 95 % bootstrap CI; gain/loss over (phase, cell))

| Δ | ℓ | gdN − gd | gdN − g0 | gd − g0 |
| --- | --- | --- | --- | --- |
| 10 | 0 | −10,412 [−11,513, −9,303] 14/0 | +3,987 [+1,956, +6,025] 5/11 | +14,399 1/14 |
| 10 | 4 | −14,171 [−15,196, −13,132] 16/0 | +36,954 [+33,503, +40,426] 3/12 | +51,125 0/14 |
| 15 | 0 | −27,203 [−29,619, −24,942] 15/5 | −32,795 16/8 | −5,593 12/9 |
| 15 | 4 | −31,749 [−33,945, −29,518] 20/0 | −52,438 21/2 | −20,690 21/2 |
| 20 | 0 | −35,813 [−37,902, −33,658] 24/5 | −47,457 32/0 | −11,643 31/0 |
| 20 | 4 | −32,468 [−34,126, −30,691] 27/1 | −47,740 32/0 | −15,272 32/0 |
| 30 | 0 | −54,679 [−58,031, −51,313] 34/8 | −73,940 36/7 | −19,261 26/4 |
| 30 | 4 | −52,666 [−55,893, −49,289] 34/6 | −73,110 39/1 | −20,445 29/0 |

## Reading (by the plan's table)

**R1–R3 held: the `entry` skip is a cost for the count look-ahead across decision intervals 10–30 s and with 4 s lost time.** Dropping it cut gd's delay at every (Δ, ℓ) point, by 10–55k veh·s per run, and the gain grows with Δ. Lost time did not restore the skip's value (R3 4 of 4), which removes gd-22's main threat.

**R4 and R5 failed: the Δ 10 counterexample is not the skip.** At Δ 10 the count rule loses to skip-only with or without the skip; dropping the skip shrinks the loss (from +14.4k to +4.0k at ℓ 0, +51.1k to +37.0k at ℓ 4) but does not turn it into a gain. This leaves the earlier reading of S11 in place: at short decisions the count's neglect of travel time and start-up dominates.

## Threats

- The 5 s phase lattice under-samples the phase lock at Δ 20 and 30.
- ℓ 4 only; one cycle (C 60, green 20, red 40), one short link (5 cells), 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Nothing here is about real roads.
