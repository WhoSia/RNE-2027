# Gd-24 results — does travel time in the count look-ahead fix its short-decision failure? (2026-12-31)

Plan: `PLAN.md`, committed before code and run (df3dc7c5); code and tests `gd24.py`, `test_gd24.py` (5ad51b24, 7 tests pass; gd-22's 6 and gd-23's 4 stay green; the runner's chunked CSV writer, d9d6ca1f, was added before the run and changes only how rows are written, not the rule or the simulation); summary `summarize.py`; post-run diagnostic `probe.py`. Run: 18 (Δ, ℓ, phase) points × 8 cells × 40 fresh seeds 3400–3439 × 4 rules = 23,040 runs, about 12 minutes on 4 processes in six chunks. This environment had no C linker, so `crates/rne-kernels` could not be built and every run took the pure-Python path (`RNE_KERNELS=0` behaviour); the kernel parity work of `f126ffa` is untouched. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| T1 wiring: shift 0 reproduces gd; gdNT returns the pre-skip pick; gd-22/gd-23 tests green | delay equal to gd on 3 seeds × 2 cells (Δ 15, ℓ 4, phase 5); gdNT = pre-skip pick at every decision; 6 + 4 tests pass | yes |
| T2 the Δ 10 loss replicates at both lost times | gd − g0 = +12,691 [+11,421, +14,022] (ℓ 0), +48,604 [+45,581, +51,595] (ℓ 4) | yes |
| T3 the travel-time count beats skip-only at Δ 10 (both ℓ) | +13,664 [+12,334, +15,095] (ℓ 0), +48,604 (ℓ 4) | **no** |
| T4 the travel-time count beats skip-only at all 6 points | 4 of 6; it loses at both Δ 10 points | **no** |
| T5 the skip still costs under the travel-time count, all 6 points | −6,276, −14,560, −22,788, −28,800, −31,332, −30,807; all CIs below 0 | yes |

## Pooled d_delay (veh·s per run; 95 % bootstrap CI; gain/loss over (phase, cell))

| Δ | ℓ | gdT − gd | gdNT − gdT | gdT − g0 | gdNT − g0 | gd − g0 |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 0 | +973 [+703, +1,255] 1/6 | −6,276 [−7,009, −5,577] 11/0 | +13,664 [+12,334, +15,095] 1/13 | +7,388 [+5,705, +9,029] 4/11 | +12,691 1/13 |
| 10 | 4 | 0 [0, 0] 0/0 | −14,560 [−15,672, −13,472] 16/0 | +48,604 [+45,581, +51,595] 1/14 | +34,045 [+30,595, +37,497] 3/12 | +48,604 1/14 |
| 15 | 0 | +451 [+166, +742] 2/7 | −22,788 [−24,945, −20,938] 15/8 | −6,030 [−7,208, −4,854] 10/9 | −28,818 [−31,297, −26,371] 16/8 | −6,480 12/10 |
| 15 | 4 | −198 [−479, +60] 2/3 | −28,800 [−30,857, −26,713] 21/0 | −21,515 [−23,317, −19,812] 21/2 | −50,315 [−53,310, −47,233] 22/2 | −21,317 21/2 |
| 20 | 0 | −3,045 [−3,685, −2,447] 6/10 | −31,332 [−33,260, −29,380] 23/6 | −14,338 [−15,521, −13,230] 28/0 | −45,670 [−48,016, −43,324] 28/0 | −11,293 32/0 |
| 20 | 4 | −1,799 [−2,215, −1,387] 6/3 | −30,807 [−32,423, −29,179] 27/1 | −16,610 [−17,707, −15,489] 32/0 | −47,417 [−49,131, −45,668] 32/0 | −14,810 32/0 |

Mean delay per run, all cells of the point (veh·s): g0 / gd / gdT / gdNT — Δ 10 ℓ 0: 47,585 / 60,276 / 61,249 / 54,973; Δ 10 ℓ 4: 89,162 / 137,767 / 137,767 / 123,207; Δ 15 ℓ 0: 72,551 / 66,071 / 66,521 / 43,733; Δ 15 ℓ 4: 110,601 / 89,285 / 89,086 / 60,287; Δ 20 ℓ 0: 87,622 / 76,329 / 73,284 / 41,952; Δ 20 ℓ 4: 115,960 / 101,149 / 99,350 / 68,543.

## Reading (by the plan's table)

**T3 and T4 failed: travel time in the estimate is not what fails at Δ 10.** Counting each link's exit green only from `t + cells(k)` — a vehicle sent at the stopline needs `cells(k)` seconds to reach that link's exit — did not turn the Δ 10 loss into a gain at either lost time. At ℓ 0 it made the count rule slightly *worse* (+973 veh·s per run against gd, and +13,664 against skip-only); at ℓ 4 it changed nothing at all (zero paired differences on every one of the 640 paired rows, and no pick differed in the 32 sampled cells of the diagnostic).

Where it did help is where the count already worked: gdT beat gd at Δ 20 (−3,045 and −1,799) and at Δ 15 with lost time (−198), and it carried the count rule's advantage over skip-only to 4 of 6 points with clean intervals (Δ 15 and 20, both lost times).

**T5 held: the `entry` skip is a cost under the corrected estimate too.** Dropping it (gdNT) cut delay at every point, by 6.3k–31.3k veh·s per run, so gd-23's S22 reading survives this rule change.

**The Δ 10 failure is now excluded from two suspects at once.** With both the travel-time correction and the skip removed, the count rule still loses to skip-only at Δ 10 (+7,388 at ℓ 0, +34,045 at ℓ 4). What remains is the count's static one-slot view as a whole: start-up and the way a single decision's estimate treats the whole slot (S11's other half).

## Why the shift had nothing to bite at Δ 10 (exploratory, computed after the verdicts)

At Δ 10 the estimate is budget-limited, not room-limited. Over 4 seeds × 8 cells at phase 0 (`probe.py`, `probe.csv`), the share of decisions where **both** approaches' estimates already sit at their usable-slot budget — so that the room term the shift corrects cannot decide the pick — is 0.822 (gd) and 0.821 (gdT) at Δ 10 ℓ 0, 0.849 and 0.849 at Δ 10 ℓ 4, against 0.763 / 0.776 at Δ 15 ℓ 0. The shift changed at least one pick in 9 of 32 sampled cells at Δ 10 ℓ 0, 0 of 32 at Δ 10 ℓ 4 and 25 of 32 at Δ 15 ℓ 0. A ten-second slot at Q = 0.5 veh/s can send five vehicles; the comparison between approaches is then mostly decided by that budget.

Two smaller observations, both exploratory: the loss of gd at Δ 10 ℓ 0 is +12,691 here against +14,399 in gd-23 (fresh seeds and a 5 s lattice rather than 40 seeds at phase 0), the same sign and size class; and at Δ 10 ℓ 4 gd and gdT are identical to the last digit, which is consistent with the estimates being pinned at the budget at every decision that could have differed.

## Threats

- One rule change at one decision changes every later state, so a cell's difference is the total effect of the rule.
- The shift is a crude account of travel time: no start-up, no queue already inside the link, no vehicle reaching the exit exactly at `t + cells(k)`, and `T`'s 20 cells make the shift bite hardest on that link at Δ 10.
- The diagnostic is 4 seeds × 8 cells at phase 0 only; it explains the point, it does not re-estimate it.
- 5 s phase lattice; one cycle (C 60, green 20, red 40), one short link (5 cells), 8 cells; one toy junction, Bernoulli demand, empty start, 1800 s, `fifo` only. Nothing here is about real roads.
