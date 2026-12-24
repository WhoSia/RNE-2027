# Results — occupancy penalty and downstream rhythm (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [PLAN.md](PLAN.md), committed before the run (204ddd5). Data: `dose.csv`, `rhythm.csv`. Run: `python penalty_rhythm.py`.

![penalty and rhythm](penalty_and_rhythm.png)

## A. The occupancy penalty
Mean change in total waiting from skip-only (g = 0), percent:

| short link | veh/h | g 0.5 | g 1 (normalized) | g 1.5 |
| --- | --- | --- | --- | --- |
| 5 cells | 400 | 12.2 | 23.6 | 29.6 |
| 5 cells | 500 | 15.3 | 34.5 | 53.2 |
| 5 cells | 600 | 13.4 | 30.3 | 51.3 |
| 5 cells | 700 | 3.8 | 9.8 | 21.3 |
| 10 cells | 400–700 | 0.2 to 2.1 | 0.4 to 1.6 | 0.6 to 2.1 |

Prediction A held in the main: in the focus set (5 cells, demand <= 500), g = 1 waits longer than g = 0 in 55 of 64 cells, and waiting rises monotonically with g in 46 of 64. It was not monotone everywhere. Removing the downstream term altogether (`queue_only`) was clearly better than g = 0 in 32 focus cells and clearly worse in 16, and about 12 % worse on average with a 10-cell link at 700 veh/h. So some downstream information can help; the storage-scaled penalty on a short link is what hurts here.

## B. Downstream rhythm
Tuned `linear_skip` against the tuned fixed plan, 32 conditions each:

| downstream | skip wins | unclear | fixed wins |
| --- | --- | --- | --- |
| periodic 60 s | 6 | 7 | 19 |
| irregular 40–80 s | 30 | 2 | 0 |

Prediction B held. In this model the fixed plan's advantage depended on a repeating downstream signal. With irregular cycles the median waiting of `linear_skip` was 16 % (no lost time) and 18 % (4 s) below the fixed plan.

## Limits
Irregular cycles are a stylised stand-in, drawn per seed; the fixed plan cannot react to them by construction. In `irregular`, the two blocked links of `two_block` have independent schedules, so the 30 s offset no longer applies. Cells share seeds. One toy junction; no claim about real roads.
