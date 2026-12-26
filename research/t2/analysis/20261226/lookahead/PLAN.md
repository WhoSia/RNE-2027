# Does cutting blocked green by looking one decision ahead cut total delay? — plan fixed before running (2026-12-26)

Status: PROPOSED. Not run, no code written for it yet. Follows `../../20261225/timing/SLOT_RESULTS.md` (10e4bfa), requested by the user. Synthetic, uncalibrated. Derivation and plan by Claude.

## Where this comes from
The research question is "못 가는 녹색을 줄이면 전체 대기도 줄까?": if a controller cuts blocked green (green given to a lane that cannot move), does total delay fall?

Earlier answer: not reliably. The occupancy penalty g1 cut blocked green in 52 of 64 cells but delay in only 19 (`../../20261224/ctm/HEAVY_RESULTS.md`).

On 2026-12-25 an exploratory result pointed the other way. A controller g★ that runs the next decision interval forward in an exact copy of the model, once with each pick, and takes the pick that lets more vehicles cross, cut blocked green in 124 of 128 combinations. Delay fell in 114 of those. g1, on the same runs, cut blocked green in 93 but delay in only 42 (`SLOT_RESULTS.md`, exploratory).

g★ knows the exact model, so it cannot settle the question. This plan tests the result as a hypothesis on new seeds. It adds two look-ahead rules that use only what a detector and the downstream signal plan could give. It also adds the long red (60 s), where the penalty cut blocked green and still lost.

## Derivation: a look-ahead from counts
The rule gd estimates each pick's crossings over the next slot from counts, with no copy of the model. It uses the same commitment argument as `SLOT_PLAN.md`.

At decision second t, with slot Δ, current phase φ and lost time ℓ:
- **Usable green.** u = Δ − ℓ for a pick that switches. For keeping φ, u = t + Δ − max(ready, t), where ready is when any lost time still running ends.
- **Room on each downstream link k during the slot.** R_k = (N·L_k − occupancy_k) + Q·g_k. Here g_k is the number of seconds link k's exit is green in [t, t + Δ). For gd that comes from the signal plan. For **gd0**, g_k = Δ if the exit is green at t and 0 otherwise (it knows only the current signal).
- **Pick A.** Walk A's vehicles in queue order with a budget of Q·u vehicles. Each vehicle bound for k takes min(its amount, budget, R_k) and uses up budget and R_k. The walk stops at the first vehicle that does not fit (FIFO: it holds everyone behind it). The estimate is the total taken. This is the block time t_b = r/(pQ) of `SLOT_PLAN.md`, written as a count.
- **Pick B.** min(B's amount, Q·u, R_B).
- **Choice.** The larger estimate wins; ties go to φ. Then the same skip as the other rules: if the pick cannot send now and the other can, take the other.

Simplifications, fixed now: travel time inside the approach and on the links is ignored (the queue is treated as standing at the stopline); arrivals during the slot are ignored.

## Run
Fixed: shared lane (`fifo`), short link 5 cells, short-link green 20 s, decision phase 0, `entry` send test. The same 8 demand cells (`one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75).

Varied: decision interval Δ = 10, 15, 20 s × lost time ℓ = 0, 6 s × short-link red 40, 60 s (12 points).

Rules:
- g0: skip-only
- g1: occupancy penalty
- g★: one-slot oracle in an exact copy (`ctm.oracle_pick`)
- gd: count look-ahead with the signal plan
- gd0: count look-ahead with the current signal only

Seeds 1400–1459 (60, new).

12 points × 8 cells × 5 rules × 60 seeds = 28,800 runs. That is roughly 20 minutes on 4 processes, an estimate from the 2026-12-25 run.

## Measures
For each rule r against g0, paired over seeds, 95 % percentile bootstrap (2,000 resamples):
- Δdelay(r) = delay(r) − delay(g0)
- Δblocked(r) = blocked green seconds(r) − blocked green seconds(g0)
- n_gain(r) = cells (of 8) whose Δdelay interval is below 0
- "blocked down" = Δblocked interval below 0; "delay down" = Δdelay interval below 0

## Hypotheses (fixed now)
- **K0 replication.** g★ has delay down in ≥ 80 % of the 48 red-40 combinations (point × cell).
- **K1 research question, look-ahead.** Pool g★, gd and gd0 over all 96 combinations each. Among combinations with blocked down, the share with delay down is ≥ 0.8. Untestable if fewer than 30 combinations have blocked down.
- **K2 penalty contrast.** For g1, the same share is at least 0.3 below the K1 share. Untestable if g1 has fewer than 10 combinations with blocked down.
- **K3 counts are enough.** n_gain(gd) ≥ n_gain(g★) − 1 at ≥ 9 of the 12 points.
- **K4 the current signal is enough to help.** gd0 has delay down in ≥ 50 % of the 96 combinations.
- **K5 long red.** At red 60 s, gd has n_gain ≥ 6 at ≥ 4 of the 6 points. (g1 won in 0–1 of 8 cells at red 60 s on 2026-12-25.)

Claude's expectation, written now: K0, K1 and K2 hold; K3 probably holds; K4 and K5 are uncertain.

## Reading
| outcome | reading within this model |
| --- | --- |
| K0 fails | the exploratory g★ result did not replicate; nothing else is interpreted |
| K1 and K2 hold | cutting blocked green lowers delay when it is done by looking at what the next decision will let through, and not when it is done by penalising occupancy; the answer to the research question depends on how blocked green is cut |
| K1 holds, K2 fails | look-ahead and penalty cut delay alike when they cut blocked green; the difference on 2026-12-25 was not about method |
| K1 fails | cutting blocked green does not reliably cut delay even with look-ahead |
| K3 holds | a rule built from counts and the signal plan does about as well as the exact copy |
| K4 holds / fails | knowing only the current downstream signal is / is not enough |
| K5 holds / fails | the long-red failure of the penalty is / is not shared by look-ahead |

## Tests before running
1. With the new rules unused, `ctm.simulate` reproduces `../../20261225/timing/fingerprint_before.txt`.
2. On the built states of `test_slot.py` (S red and full with B queued; S green and empty with A queued, B empty), gd picks what the oracle picks.
3. On a built state with S red and empty, A all bound for S, Δ 15 s, ℓ 0: gd's estimate for A is 5 vehicles (the room), and for A all bound for T it is Q·Δ = 7.5 vehicles.
4. gd0 equals gd at every decision point where the short link's signal does not change within the slot.
5. The red-60 junction has green 20 s, red 60 s (80 s cycle); the red-40 junction is the one of the 2026-12-25 runs.
6. 28,800 runs in the condition list; seeds 1400–1459 overlap no earlier seeds.

## Threats
- K1 and K2 were written after seeing the exploratory result; new seeds guard only against noise.
- "blocked down" and "delay down" are counted per cell; the share mixes rules and cells.
- gd ignores travel time and arrivals; gd and gd0 know the signal plan or the current signal of a link one block away.
- g★ knows the exact model and is not a proposal.
- One green length, two reds, decision phase 0. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
