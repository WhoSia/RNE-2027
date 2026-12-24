# Results — C2 on the CTM (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [C2_PLAN.md](C2_PLAN.md), committed before the code and the run (6172a97); code and tests committed before the run (4cbc3e8). Data: `c2_contrasts.csv` (288 rows), `c2_runs.csv` (2,304 rows of means). 96 conditions × 50 seeds (400–449) × 24 lane–rule–slot–test combinations, 115,200 runs, about 50 min on 4 processes.

Run: `python c2.py` · verdict: `python summarize_c2.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/ctm -v` (21 pass).

SHA-256: `c2_contrasts.csv` 55a3eabb138957bfa9e6f52388a76a2e205a5b11c517f84fbeade0d6742aae38, `c2_runs.csv` 5efe03ba283acdda5defa97b84b466a66a5b44db25c7d5378caa51a0cc9be218.

## Verdict
**C2 is not supported in this model; C1 extends to the shared lane.** The gate passed this time (14 of 16), so the test ran. Among the 14 gated focus cells, I = Δ_fifo − Δ_bypass was below 0 in 2 and above 0 in 4, and the penalty never beat skip-only outright under `fifo`.

| prediction | result |
| --- | --- |
| P0 `fifo` = `bypass` at p = 1 | Held: 64 of 64 cells, every rule, slot and seed |
| P1 gate, at least 9 of 16 | Held: 14 of 16 (the two `two_block`, p 0.5, 400 veh/h cells failed) |
| P2 I below 0 in a majority of gated cells | Failed: 2 below, 4 above, 8 unclear, of 14 |
| P3 Δ_fifo below 0 in at least one gated cell | Failed: 0 of 14 |
| P4 delay not increasing in g in most gated cells | Failed: 2 of 14 |
| upstream-only sensitivity | Agrees in sign with I in 13 of 14 |

Claude's written expectation (P1 holds, P2 and P3 fail) was right.

The two cells with I clearly below 0 (`one_block`, p 0.75, 500 veh/h) are cases where the penalty hurt much more with the bypass (Δ_bypass +9,304 and +12,930 vehicle-seconds) than with the shared lane, not cases where it helped. Full table: `python summarize_c2.py`.

## Secondary, does not change the verdict
- 60 s slot, `entry` test: in every focus cell g0 and g1 make identical decisions under `fifo` (Δ_fifo = 0), as already seen in `RESULTS.md`. So the 8 of 14 cells with I below 0 at 60 s only say that the penalty costs with the bypass. Uninformative for C2.
- 15 s, `not_full` test: I below 0 in 6 of 14, above 0 in none; Δ_fifo below 0 in none. The direction of I depends on the send test, the outright answer does not.

## Exploratory, not pre-registered
Over all 64 cells with p < 1 at 15 s, the penalty beat skip-only outright under `fifo` in 4 cells, all with the 5-cell link, 600–700 veh/h and 4 s lost time, where blocked-behind under g0 was 106–241 s per run. In two of them (`one_block` p 0.75 600; `two_block` p 0.5 700) it did not help with the bypass, so I is below 0; in the other two it helped with the bypass as well, so the gain there is not about head-of-line blocking. Heavy demand with heavy blocking is the only place left where C2 could hold in this model. Testing it needs its own plan and fresh seeds.

## Limits
`bypass` doubles storage and shares stopline capacity in proportion, an idealisation. Known destinations, no route choice (nothing here bears on Daganzo's paradox), slots fixed not tuned, one toy junction, Bernoulli demand, empty start, cells share seeds. The gate and the 15 s slot were chosen after seeing the comparison run on seeds 350–399. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.
