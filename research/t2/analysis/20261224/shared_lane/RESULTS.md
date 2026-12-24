# Results — shared-lane spillback test of the occupancy penalty (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [PLAN.md](PLAN.md), committed before the code and the run (ceccaf0); code and the five tests committed before the run (cee9812). Data: `contrasts.csv` (128 conditions), `runs.csv` (6,144 rule × slot × lane rows). Run: `python shared_lane.py` (about 40 minutes on 4 processes) · verdict: `python summarize.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/shared_lane -v`.

## Verdict
**C2 was not tested.** The validity gate failed: only 5 of the 16 focus cells reached 10 blocked-behind seconds per run (the plan needed 9). By the plan's own rule, P2 and P3 are not judged and this run neither supports nor refutes "the penalty pays when a full link blocks other movements". A new plan is needed.

| prediction | result |
| --- | --- |
| P0, implementation | Held. At p = 1, `fifo` and `bypass` are identical for every rule, slot and seed in all 32 conditions; the tests reproduce `penalty_rhythm` and `ablation` exactly. |
| P0, sign (Δ > 0 at p = 1, 5 cells) | Failed in half. `one_block`: 8 of 8 positive, interval above 0. `two_block`: the penalty waited less in 7 of 8, interval below 0 in 5. See below. |
| P1, mechanism present | Failed: 5 of 16 gated. |
| P2, P3 | Not judged (gate). In the 5 gated cells: I below 0 in none, above 0 in one; Δ_fifo below 0 in none. |
| P4 | 3 of 5 gated cells not increasing in g; too few cells to mean anything. |

## Why the gate failed
The penalty rules g0 to g1.5 tuned to the 5 s slot in every focus cell. With decisions every 5 s, skip-only leaves the blocked lane within seconds, so a stuck front vehicle rarely holds anyone for long: blocked-behind under g0 was 2–31 s per 1,800 s at the tuned slot, against 13–447 s at a 60 s slot. At p = 0.5 the short link also gets half the traffic and fills less. So in this model, fast decisions with a skip already remove most of the head-of-line blocking the test needed.

## Correction to the earlier penalty result
P0's sign clause was written from the summary in `../penalty_rhythm/RESULTS.md`. That summary pooled slots. Split by scenario and slot, the earlier data (seeds 250–289) already show the same thing as here (seeds 350–399): with two blocked links and a 5 s slot, g = 1 waited less than g = 0 in 7 of 8 cells (interval below 0 in 5), and with a 60 s slot in 6 of 8 (interval below 0 in 6). With one blocked link (5 cells) the penalty never helped, in either seed set. So "the occupancy penalty only costs" holds for one blocked link and is wrong for two blocked links at some slots in this model. This is not head-of-line blocking (p = 1, no shared lane); the cause is not isolated.

## Exploratory, not pre-registered
Across all 128 conditions, 25 pass the gate, almost all at 600–700 veh/h or p = 0.75. In those, I is below 0 in 6 and above 0 in 6 (`one_block`: 2 and 6; `two_block`: 4 and 0). Δ_fifo is below 0 in 2 of 25. Nothing here points to a regime where blocking makes the penalty worth using; it is also not a test.

## Related: separate GPT audit of this code
While this run was going, GPT audited the same code (cee9812) in `../admission_audit/` with its own seeds. It changed only the "can send" test used by the skip and the tie-break, from "link not full" (used here and in all earlier runs) to "cell 0 free", at a 15 s slot. The mean g1 − g0 contrast was positive in all 32 of its cells with the original test and negative in 14 with the other. So the sign of the penalty effect in this model, including the two-blocked-link reversal above, depends on that implementation choice. Any next plan should fix the test in advance and report both.

## Next (needs its own plan)
1. A test of C2 that puts the gate where blocking happens: hold the slot fixed at 30–60 s, or use 600–700 veh/h and p = 0.75–0.9, fixed before running.
2. Why the penalty helps with two blocked links at 5 s and 60 s slots, and not at 15–30 s.

## Limits
As in the plan's threats: known destinations, two extreme lane types, no box blocking, no route choice (so nothing here bears on Daganzo's paradox itself), waiting counts vehicles moving on links, empty start, one toy junction, cells share seeds. The upstream-only sensitivity disagreed in sign with the primary in 1 of 5 gated cells. No figure (matplotlib not installed on this machine).
