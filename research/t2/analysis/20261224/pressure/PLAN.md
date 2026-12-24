# Three pressure rules under finite storage — plan fixed before running (2026-12-24)

Status: PROPOSED. Synthetic model, not calibrated, not Varaiya's multi-turn max pressure.

## Model
Two conflicting one-lane approaches, one signal. Each discharges into its own finite link (`receiving_cells_v15.ReceivingCells`, unchanged). Upstream storage C_u = 20 vehicles; arrivals beyond it wait outside and still count as waiting. Saturation headway 2 s, lost time 4 s per switch, demand period 1800 s. Arrivals are Bernoulli per second, generated once per seed and reused by every policy.

## Policies
Decision every `slot` seconds. Weight of approach a = max(P(Q_a, C_u) - P(Q_b, C_b), 0), zero if Q_a = 0.
- `linear`: P = Q
- `normalized`: P = Q / C
- `gregoire`: eq. (5) of Gregoire et al. (arXiv 1309.6484v3), m = 2, C_inf = 200 (their simulation values)
- `fixed`: alternate every 30 s (reference only, not optimised)

All adaptive rules share one tie-break: prefer an approach that can actually send (Q_a > 0 and Q_b < C_b), then keep the current phase. Gregoire's Theorem 2 needs the first part.

## Scenarios
| name | link cells (C_b) | downstream green / 60 s |
| --- | --- | --- |
| open | 20, 20 | 60, 60 (negative control) |
| one_block | 5, 20 | 20, 60 |
| two_block | 5, 5 | 20, 20 (offset 30 s) |

Demand per approach: 300, 500, 700 veh/h. Slot: 10, 15, 20 s. Seeds 0–99.

## Endpoints
Primary: total waiting vehicle-seconds (upstream, outside, link), paired difference from `linear`, in `one_block`, slot 15, demand 500 and 700. 95 % percentile bootstrap over seeds (10,000 resamples). Secondary: vehicles leaving the links, blocked green seconds (green, queue present, entry refused), waiting per approach.

## Predictions
1. `open`: `normalized` makes exactly the same decisions as `linear` (equal capacities).
2. `one_block`: both capacity-aware rules waste fewer blocked green seconds than `linear`.
3. Lower blocked green need not mean lower total waiting; approach 1 may wait longer.

No parameter is changed after seeing results. Any follow-up is labelled exploratory.
