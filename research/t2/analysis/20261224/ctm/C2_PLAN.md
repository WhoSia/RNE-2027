# C2 on the CTM: does the occupancy penalty pay when a full link blocks other movements? — plan fixed before running (2026-12-24)

Status: PROPOSED. Not run. Rerun of `../shared_lane/PLAN.md` (C2) on the CTM junction, chosen by the user after `RESULTS.md`. Synthetic, uncalibrated. Plan by Claude.

## Why again
The shared-lane run failed its validity gate: blocked-behind time under g0 reached 10 s per run in only 5 of 16 focus cells, because the rules tuned to the 5 s slot. The same-seed comparison (`RESULTS.md`, seeds 350–399) showed that in the CTM the gate is passed at a fixed 15 s slot in 15 of 16 focus cells. That observation is why this plan fixes the slot at 15 s; it was made on other seeds, so the gate is not independent of it.

## Claims
- C1: the penalty only costs, because a full link blocks nobody but its own approach.
- C2 (Claude's reading of Daganzo 1998, not his result): the penalty may pay where a full link also stops vehicles going elsewhere.

## Model
`ctm.py` as committed with this plan, approach A 20 cells, links as in `../blocked_green` (`one_block`: B to an open 20-cell link; `two_block`: B to its own short link, offset 30 s). Arrivals `ablation.demand(seed, vph)`, destinations `shared_lane.dest_draws(seed)` (S if below p), identical across rules and lanes.

Lane types (the manipulation):
- `fifo`: one shared lane to the stopline (`pocket = 0`). A front vehicle for a full link holds everyone behind it.
- `bypass`: the whole approach is two lanes, one per movement (`pocket = 20`), and the stopline serves both lanes together at most Q = 0.5 veh/s, split in proportion to what each lane can send (`shared_stopline = True`). Same discharge capacity as `fifo`, no head-of-line blocking at the stopline. It has twice the storage, and the entrance diverge from the outside queue is still FIFO, so blocking can still occur there if the S lane fills all 20 cells. Both are reported (threats).

At p = 1 the two must give identical results (T lane always empty).

## Rules
`linear` (no skip, reference), `g0`, `g0.5`, `g1`, `g1.5` as in `ctm.weight`. Send test fixed: `entry` (head vehicle's link has R > 0 in its first cell). Sensitivity: g0 and g1 also with `not_full`.

## Factors
lane `fifo`, `bypass` · p 1.0, 0.75, 0.5 · `one_block`, `two_block` · short link 5 or 10 cells · 400, 500, 600, 700 veh/h · lost time 0 or 4 s → 96 conditions × 2 lanes. Slot: 15 s primary, 60 s secondary, not tuned. Seeds 400–449 (new).

## Measures
- Primary: delay = vehicle-seconds in the system minus free-flow vehicle-seconds of the same arrivals (each geometry's own free-flow profile).
- Sensitivity: upstream-only vehicle-seconds (outside queue + approach).
- blocked green seconds, blocked-behind seconds (`fifo` only), vehicles left.
- Δ = delay(g1) − delay(g0) per lane; I = Δ_fifo − Δ_bypass, paired over seeds. 95 % percentile bootstrap, 2,000 resamples. Cells share seeds; results are counts of cells.

## Focus set and gate (fixed)
Focus: short link 5 cells, 400 and 500 veh/h, p 0.5 and 0.75, both scenarios, both lost times: 16 cells, slot 15 s.
Gate: a focus cell counts for P2–P4 only if mean blocked-behind under `fifo`, g0, `entry`, 15 s is at least 10 s per run. If fewer than 9 of 16 pass, C2 is not tested by this run.

## Predictions (hypotheses from the original plan)
- P0 (control): at p = 1, `fifo` and `bypass` give identical results for every rule and seed.
- P1: the gate passes in at least 9 of 16 focus cells.
- P2 (main): among gated focus cells, I has its interval below 0 in a majority.
- P3 (boundary): in at least one gated focus cell, Δ_fifo has its interval below 0 (penalty beats skip-only outright).
- P4: under `fifo`, delay is not increasing in g (0, 0.5, 1, 1.5) in most gated focus cells.

Claude's own expectation, written now: P1 holds; P2 fails and P3 fails, because in the comparison run g1 waited longer than g0 at 15 s in almost every cell of both models.

## Reading
| outcome | reading within this model |
| --- | --- |
| P0 fails | implementation error; nothing is interpreted |
| P1 fails | blocking too rare here; C2 untested |
| P2 and P3 hold | the penalty can pay when a full link blocks other movements |
| P2 holds, P3 fails | blocking narrows the penalty's cost, skip-only stays at least as good |
| P2 fails | C2 not supported; C1 extends to the shared lane in this model |

The 60 s slot and the `not_full` sensitivity are reported next to the verdict and do not change it. If upstream-only waiting disagrees in sign with the primary in more than a quarter of gated cells, that is reported next to the verdict.

## Tests before running
1. p = 1: `fifo` and `bypass` identical for every rule (P0, a few seeds).
2. `bypass` stopline never sends more than Q per second.
3. Hand case: front S vehicle, S full: `fifo` holds T, `bypass` serves T.
4. Conservation and density bounds (asserted inside `simulate`).
5. The existing 17 CTM tests still pass.

## Threats
- Designed after seeing the shared-lane run and the CTM comparison; only the seeds are fresh.
- `bypass` doubles storage and splits capacity proportionally between lanes, an idealisation.
- Known destinations, no route choice (nothing here bears on Daganzo's paradox itself), one toy junction, Bernoulli demand, fixed slots, empty start, 1800 s.
- Code and plan by Claude, not independently reproduced.

No parameter is changed after seeing results. Anything else is labelled exploratory.
