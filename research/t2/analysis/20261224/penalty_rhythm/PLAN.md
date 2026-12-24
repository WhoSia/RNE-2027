# Occupancy penalty and fixed-plan rhythm — plan fixed before running (2026-12-24)

Status: PROPOSED. Follows `../blocked_green/RESULTS.md`. New seeds (200–289). Synthetic, uncalibrated.

## A. Is the occupancy penalty what hurts?
Every rule here skips a full link. Weight of approach a = max(Q_a - (C_u / C_b,a)^g * occupied_a, 0).
g = 0 is `linear_skip`; g = 1 is `normalized`; g = 0.5 and 1.5 fill in the dose. `queue_only` drops the downstream term (weight Q_a) and keeps the skip.

Prediction A: with the 5-cell link and demand <= 500, mean waiting rises with g in most conditions, and g = 0 is within noise of or better than g = 1.

## B. Does the tuned fixed plan win by locking to the downstream rhythm?
Downstream signal either periodic (60 s, green first 20 s) or irregular: each cycle length drawn uniformly from 40–80 s, green the first third. Irregular cycles differ by seed, are the same for every policy, and cannot be matched by a fixed plan. Fixed plans (greens {10..50}^2) and `linear_skip` slots are tuned on seeds 200–219, compared on 250–289, separately for each downstream kind.

Prediction B: `linear_skip` beats the tuned fixed plan in more conditions under irregular than under periodic downstream signals.

## Factors
demand 400–700 veh/h · short link 5 or 10 · one or two blocked links · lost time 0 or 4 s · slots 5, 15, 30, 60 s.
