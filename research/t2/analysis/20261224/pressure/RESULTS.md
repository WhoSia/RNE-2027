# Results — pressure rules under finite storage (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic. Plan: [PLAN.md](PLAN.md), committed before the run (cb284db). Data: `summary.csv`, 108 rows, seeds 0–99.

Run: `python pressure_experiment.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/pressure`

Mean total waiting, vehicle-seconds, slot 15 s:

| scenario | veh/h | fixed | linear | normalized | gregoire |
| --- | --- | --- | --- | --- | --- |
| open | 300 | 9,577 | 8,230 | 8,230 | 8,230 |
| open | 500 | 17,139 | 15,134 | 15,134 | 15,134 |
| open | 700 | 31,050 | 33,118 | 33,118 | 32,697 |
| one_block | 300 | 8,786 | 8,793 | 8,853 | 8,850 |
| one_block | 500 | 18,182 | 21,146 | 24,318 | 23,961 |
| one_block | 700 | 72,177 | 133,844 | 85,315 | 84,014 |
| two_block | 300 | 7,953 | 9,338 | 9,468 | 9,450 |
| two_block | 500 | 19,093 | 29,970 | 24,358 | 24,252 |
| two_block | 700 | 114,081 | 143,863 | 117,231 | 116,976 |

## Predictions
1. Held: in `open`, `normalized` equals `linear` for every seed (by construction).
2. Held: in `one_block` at 500 and 700, both capacity-aware rules have fewer blocked green seconds than `linear`. At 300 they do not.
3. Held, and larger than expected: in `one_block` at 500, both capacity-aware rules increase total waiting over `linear` (normalized +3,172 [2,430, 3,920]; gregoire +2,815 [2,074, 3,541]). Waiting rises on the blocked approach and falls on the other. At 700 they reduce it (-48,529 and -49,830).

## Not predicted
- The unoptimised 30 s fixed plan beats every adaptive rule in `one_block` and `two_block` at 500 and 700. So these adaptive controllers are not good controllers in this model, and no result here supports replacing a fixed plan.
- `gregoire` and `normalized` differ little at these capacities.
- The sign and size of the effect depend on the slot length (10, 15, 20 s).

## Open (exploratory, not yet run)
Why adaptive loses to fixed: lost time from switching, decision epochs against the 60 s downstream cycle, or counting moving vehicles as downstream queue. Each needs its own ablation before any claim.
