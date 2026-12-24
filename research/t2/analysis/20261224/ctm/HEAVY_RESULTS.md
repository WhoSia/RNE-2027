# Results — heavy demand on the shared lane (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [HEAVY_PLAN.md](HEAVY_PLAN.md), committed before the code and the run (040bec7); code and tests before the run (68831f1). Data: `heavy_contrasts.csv` (80 rows), `heavy_runs.csv` (640 rows of means). 80 cells × 80 seeds (500–579) × 2 lanes × 4 rules, 51,200 runs, about 30 min on 4 processes.

Run: `python heavy.py` · verdict: `python summarize_heavy.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/ctm -v` (24 pass).

SHA-256: `heavy_contrasts.csv` e3c82685e17c58c095361712940a8a185f3059bf79f5e17607f61963caeae823, `heavy_runs.csv` 72fc549bb547d0a5b0a434a188524dbf184efae50dd26fb188f37acea7d07d33.

## Verdict
**Under heavy demand the occupancy penalty can beat skip-only, but the gain comes with lost time, not with head-of-line blocking. C2 stays unsupported. The switching explanation was wrong.**

| hypothesis | result |
| --- | --- |
| H0 `fifo` = `bypass` at p = 1 | Held: 16 of 16 |
| H1 replication of the 4 earlier cells | Held: Δ_fifo below 0 in 3 of 4 (`one_block` p 0.75 600 was −1,563, interval crosses 0) |
| H2 Δ_fifo falls with lost time; never below 0 at 0 s | Held: strictly decreasing in 13 of 16 series; below 0 at 0 s in 0 cells |
| H3 I below 0 where the penalty wins | Failed: of 19 qualifying cells, I below 0 in 4 and above 0 in 14 |
| H4 g1 switches less than g0 there | Failed: lower in 6 of 19, higher in 8 |
| upstream-only sensitivity | Same sign as Δ_fifo in 64 of 64 |

Claude's written expectation was H0, H1, H2 and H4 hold, H3 fails. H4 also failed.

Δ_fifo (g1 − g0 delay, vehicle-seconds) by lost time, 16 cells each:

| lost time | interval below 0 | above 0 | mean |
| --- | --- | --- | --- |
| 0 s | 0 | 7 | +8,383 |
| 2 s | 3 | 5 | +5,006 |
| 4 s | 8 | 4 | −1,371 |
| 6 s | 11 | 3 | −11,835 |

## What the 19 winning cells show
- The penalty also wins with the bypass lanes in 15 of 19, so it is not removing head-of-line blocking. I above 0 means it gains even more when there is no shared lane.
- g1 does not switch less: mean switches per run, all p < 1 `fifo` cells, g0 68.0–74.3 and g1 72.5–75.9 across lost times.
- Blocked green fell with g1 in 16 of the 19.
- The cells are `one_block` p 0.75 (7), `two_block` p 0.5 (7) and `one_block` p 0.5 (5).

## The T2 question
Over all 64 main cells, g1 cut blocked green against g0 (interval below 0) in 52. In those 52, delay fell in 19 and rose in 13; in the rest it was unclear. Less blocked green did not reliably mean less waiting, and where it did, lost time was 4–6 s.

## Not explained
Why lost time makes the penalty pay is open. Switch counts rule out the simplest story. Candidates, each needing its own plan: where in the cycle switches happen relative to the downstream green; how much green each approach gets; how long the short link stays full.

## Limits
Region chosen after seeing the C2 data (replication on fresh seeds is the guard). At 700–750 veh/h queues grow through the run, so the 1800 s horizon and empty start shape the numbers. `bypass` doubles storage. Known destinations, no route choice, slot fixed at 15 s, one toy junction, Bernoulli demand, cells share seeds. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.
