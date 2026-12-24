# Heavy demand on the shared lane: when does the occupancy penalty beat skip-only? — plan fixed before running (2026-12-24)

Status: PROPOSED. Not run, no code written for it yet. Follows `C2_RESULTS.md` (exploratory section), requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
In the C2 run (seeds 400–449, 15 s slot, `entry` test) the penalty g1 beat skip-only g0 outright on the shared lane in 4 of 64 cells, all with the 5-cell short link, 600–700 veh/h and 4 s lost time. Looking at all 16 cells with the 5-cell link and 600–700 veh/h afterwards: with 0 s lost time the penalty waited longer in every cell (mean Δ > 0 in 8 of 8); with 4 s lost time mean Δ was below 0 in 6 of 8 and its interval below 0 in 4. In those 4, I was below 0 in 2 and above 0 in 1. So the pattern seen is tied to lost time at least as much as to head-of-line blocking. This plan was written after seeing those numbers; only the seeds below are new.

Untested explanation (Claude): with lost time, skip-only switches away from a blocked approach often and pays 4 s each time; the penalty avoids feeding the short link early and so switches less. The run records switches to check this.

## Model
`ctm.py` as at this plan's commit plus one counter (number of phase switches, no change to the dynamics). Junction, lanes `fifo` and `bypass` (two lanes, one shared stopline capacity), `entry` send test and the 15 s slot exactly as in `C2_PLAN.md`.

## Factors
- short link 5 cells · `one_block`, `two_block`
- demand 600, 650, 700, 750 veh/h per approach
- p 0.5, 0.75; control p = 1.0 at lost time 0 and 4 only
- lost time 0, 2, 4, 6 s
- lanes `fifo`, `bypass` · rules `g0`, `g0.5`, `g1`, `g1.5` · slot 15 s, not tuned
- seeds 500–579 (80, new)

64 main cells + 16 control cells, 51,200 runs.

## Measures
delay (primary, as before), upstream-only vehicle-seconds (sensitivity), blocked green s, blocked-behind s (`fifo`), phase switches, vehicles left. Δ = delay(g1) − delay(g0) per lane; I = Δ_fifo − Δ_bypass; paired over seeds, 95 % percentile bootstrap, 2,000 resamples. Cells share seeds; results are counts of cells.

## Hypotheses (fixed now)
- H0 control: at p = 1, `fifo` = `bypass` for every rule and seed.
- H1 replication: in the 4 cells where the penalty won before (`one_block` p 0.75 600 and 700; `one_block` p 0.5 700; `two_block` p 0.5 700; all at 4 s lost time), Δ_fifo has its interval below 0 in at least 3 of 4 on the new seeds.
- H2 lost time: for `fifo`, across the 16 (scenario, p, demand) series, mean Δ_fifo decreases from 0 to 6 s lost time (0 > 2 > 4 > 6, strictly) in a majority, and Δ_fifo has its interval below 0 in no cell with 0 s lost time.
- H3 head-of-line: among cells with lost time ≥ 4 s, blocked-behind under g0 ≥ 10 s, and Δ_fifo interval below 0, I has its interval below 0 in a majority.
- H4 switching: in the same cells as H3's, g1 switches less than g0 (paired mean of switches per run lower, interval below 0) in a majority.

Claude's expectation, written now: H0, H1, H2 and H4 hold; H3 fails.

## Reading
| outcome | reading within this model |
| --- | --- |
| H0 fails | implementation error; nothing is interpreted |
| H1 fails | the earlier 4 cells were noise; stop here |
| H1, H2 hold, H3 fails | the penalty pays under heavy demand because it saves lost time, not because it prevents head-of-line blocking; C2 stays unsupported |
| H1, H3 hold | the penalty pays under heavy demand when a full link blocks other movements (C2, limited to this region) |
| H4 fails | switching is not the mechanism; cause stays open |

The answer to the T2 question this bears on: does a rule that wastes less blocked green also wait less? Blocked green seconds and delay are reported side by side for every cell.

## Tests before running
1. Switch counter: a fixed 30/30 plan over 1800 s records 59 switches, and adding the counter leaves every existing output unchanged (the 21 current tests pass).
2. H0 equality on a few seeds at the new demands and lost times.
3. Conservation and density bounds at 750 veh/h (asserted inside `simulate`).

## Threats
- Region and hypotheses chosen after seeing the C2 data; replication on new seeds is the guard.
- At 700–750 veh/h per approach the two approaches ask for 1,400–1,500 veh/h from one stopline that serves at most 1,800 veh/h minus lost time, and the short link releases at most 600 veh/h (20 s of green per 60 s); with p = 0.75 its demand is 525–563 veh/h. Queues may grow all run, so the 1800 s horizon and empty start shape the result.
- `bypass` doubles storage; known destinations; no route choice; one toy junction; Bernoulli demand.
- Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
