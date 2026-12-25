# Where should the penalty's gain end? Boundaries derived from the model, then tested by moving them — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Requested by the user: the red lengths 40/50/60 s used so far have no justification of their own, so the boundary should be derived from the model's quantities and then tested where the derivations disagree. Synthetic, uncalibrated. Derivations and plan by Claude.

## What is known (fresh-seed replications)
On the shared lane (`fifo`) with 6 s lost time per switch and 15 s decisions, the occupancy penalty g1 beat skip-only g0 when the short link S's downstream red was 40 s and mostly not at 50–60 s, at every green length tried (`REDGREEN_RESULTS.md`, `REDMECH_RESULTS.md`, `HOLD_RESULTS.md`). Four mechanisms were ruled out. A red length in seconds is not a property of the problem; it has to be some combination of the model's own quantities.

## Model quantities
Cell length 1, free speed v = 1 cell/s, wave speed w = 1 cell/s, jam density N = 1 veh/cell, capacity Q = 0.5 veh/s. Short link S: L cells, downstream green G and red R (cycle G + R). Arrivals on A: λ_A = vph / 3600 veh/s (Bernoulli each second), share p bound for S. Decision interval Δ, lost time ℓ per switch.

## Three derived quantities and the boundary each implies

**(a) Entrance-blocked time per S cycle (storage and waves).** When S is red and fed at capacity, its inflow state has density Q / v = 0.5. The jam shock between that state and N moves at (0 − Q) / (N − Q / v) = −1 cell/s, so S is full 2L s after red onset (L s for the front to reach the stopline, L s for the shock to reach the entrance). After S turns green the first vacancy reaches the entrance after L / w = L s (the start-up wave; also `../../20261224/service_window/BLIND_RESULTS.md`). So S's entrance is closed for

 B = R − 2L + L = R − L seconds per cycle (for R ≥ 2L; 0 otherwise).

While it is closed, an S-bound vehicle at the head of A holds the whole shared lane. Law **D3**: the gain ends when B reaches a fixed value, so R* = L + c₃. It predicts R* rises by 1 s per extra cell of S and does not depend on Δ, G or demand.

**(b) Downstream saturation of S.** S can discharge at most QG vehicles per cycle, so its long-run capacity is QG / (G + R) and its degree of saturation is

 x_S = p λ_A (G + R) / (Q G).

Law **D2**: the gain ends when x_S reaches x*, so R* = Q G x* / (p λ_A) − G. It predicts R* falls with S-bound demand, rises with G, and does not depend on L or Δ.

**(c) Decisions inside one red.** The controller decides every Δ s, so one red holds R / Δ decision points. Law **D4**: the gain ends when R / Δ reaches k, so R* = k Δ. It predicts R* scales with Δ and does not depend on L, G or demand.

**Null D1**: R* is a fixed number of seconds, R* = R₀, whatever L, Δ, G or demand.

These are candidate laws, not proofs that any of them governs the penalty; the run decides between them.

## One constant per law, fixed now from existing data
From `redgreen_contrasts.csv` (`fifo`, G = 20 s, L = 5, Δ = 15 s; seeds 800–859), the per-cell boundary (definition below) is 45 s in 5 cells and 55 s in 1; 2 cells (`two_block`, p 0.75) never gain. Mean R* = 46.7 s. Fitting each law to that mean:

| law | constant | predicted R* in the new run (G = 30 s) |
| --- | --- | --- |
| D1 | R₀ = 46.7 s | 46.7 everywhere |
| D3 | c₃ = 41.7 s | L = 5: 46.7 · L = 15: 56.7 · L = 25: 66.7 |
| D4 | k = 3.11 | Δ = 10: 31.1 · Δ = 15: 46.7 · Δ = 20: 62.2 |
| D2 | x* = 0.727 | 650 p 0.5: 90.8 · 650 p 0.75: 50.5 · 700 p 0.5: 82.2 · 700 p 0.75: 44.8 |

D2 already fits the calibration data poorly (with G = 20 s it implies R* from about 30 to 61 s across those cells, while they all sat at 45–55 s); it is kept because it makes a clear prediction.

## Run
Vary the quantities the laws disagree on:
- L = 5, 15, 25 cells (short links in both scenarios; G = 30 s keeps G > L / w)
- Δ = 10, 15, 20 s
- R = 20, 30, 40, 50, 60, 70, 80 s; G = 30 s
- the same 8 demand cells: `one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75
- lost time 6 s, decision phase 0, `entry` send test, shared lane (`fifo`) only, rules g0 and g1
- seeds 1100–1159 (60, new)

8 × 3 × 3 × 7 × 2 rules × 60 seeds = 60,480 runs (about 30 minutes on 4 processes, judging by earlier runs).

## Measurement
Δdelay = delay(g1) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples). For each (cell, L, Δ): R*_obs = the smallest R in the grid at which the interval is not below 0, minus 5 s. If it is below 0 at every R, R*_obs = 85 (censored). If it is not below 0 at R = 20, the combination has no gain and is left out of the error and counted separately.

## Hypotheses (fixed now)
- E0 the gain exists: at L = 5, Δ = 15 s, at least 4 of 8 cells have a boundary (gain at R = 20).
- E_L (storage): mean R*_obs(L = 25) − R*_obs(L = 5) at Δ = 15 s is at least +10 s. D3 predicts +20; D1, D2, D4 predict 0.
- E_Δ (decisions): mean R*_obs(Δ = 20) − R*_obs(Δ = 10) at L = 5 is at least +15 s. D4 predicts +31; D1, D2, D3 predict 0.
- E_λ (saturation): mean R*_obs over p 0.75 cells minus over p 0.5 cells (L = 5, Δ = 15 s) is at most −10 s. D2 predicts about −36 after clipping to 85; D1, D3, D4 predict 0.
- Scoring: mean absolute error of each law's predicted R* (clipped to 15–85) against R*_obs over all combinations with a boundary. The law with the smallest error is reported as the best of the four; any law with error above 10 s (one grid step) is reported as not fitting.

Claude's expectation, written now: E0 holds; D2 fails (it already misfits); between D1, D3 and D4 there is no strong reason, with a slight lean to D3 because it is the only law built from the shared lane's own blocking.

## Reading
| outcome | reading within this model |
| --- | --- |
| E0 fails | no gain to place a boundary on in this setting; nothing else is interpreted |
| only E_L holds, D3 best and within 10 s | the boundary is set by the entrance-blocked time R − L; the earlier "40 s" was 5 cells plus a fixed allowance |
| only E_Δ holds, D4 best | the boundary is set by how many decisions fit in one red |
| only E_λ holds, D2 best | the boundary is set by S's downstream saturation |
| E_L and E_Δ both hold | both storage and decision count shift it; a combined law is the next question (not fitted here) |
| none holds, D1 best | the boundary stays near a fixed number of seconds in this model; none of the derived quantities explains it |
| no law within 10 s | none of the four describes the boundary; report the observed R* table |

## Tests before running
1. With L = 5, G = 20, Δ = 15 s the new code builds the same junctions and gives the same results as the earlier runs; `fingerprint_before.txt` and all earlier tests still pass.
2. For L = 15 and 25, the short links in both scenarios have L cells, and the green/red schedule is G then R in every cycle.
3. The fill time and start-up delay used in (a) hold in the CTM: with S red and fed at capacity, S is full 2L s after red onset (±1 s); after green onset, the entrance first has room L s later (±1 s); for L = 5, 15, 25.
4. 60,480 runs in the condition list; seeds 1100–1159 overlap no earlier seeds.

## Threats
- The constants come from one earlier run (6 cells, 3 red values, step 10 s); the boundary there is known only to ±5 s.
- The grid step is 10 s, so differences below about 10 s are not resolved.
- G = 30 s here against G = 20 s in the calibration. The green/red test found green length did not matter at L = 5 (`REDGREEN_RESULTS.md`), which D1, D3 and D4 assume; D2 includes G explicitly.
- Longer short links also add storage to B's link in `two_block`.
- The derivation in (a) assumes S is fed at capacity from red onset; with a mixed shared lane it is fed less, so the fill takes longer than 2L. This biases D3 but not its direction.
- One toy junction; Bernoulli demand; empty start; 1800 s. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
