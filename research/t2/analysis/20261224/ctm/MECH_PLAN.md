# Why does lost time make the occupancy penalty pay? — plan fixed before running (2026-12-24)

Status: PROPOSED. Not run, no code written for it yet. Follows `HEAVY_RESULTS.md`, requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
Under heavy demand the penalty g1 beat skip-only g0 more often the longer the lost time (0 of 16 cells at 0 s, 11 of 16 at 6 s). It also won with the two-lane bypass, and g1 did not switch less. So the count of switches is not the cause. This plan was written after seeing those results; the seeds below are new.

## Candidate explanations
- M1 futile switch-ins (Claude's main guess): g0 switches into A while the short link S is filling, pays the lost time, and then A moves little or nothing before the next decision. g1 holds off from A while S is occupied, so fewer of its switch-ins into A are wasted. Each wasted switch-in costs lost time plus blocked green, so longer lost time makes it worse.
- M2 green share: g1 gives B more green and A less, and that alone helps under heavy demand.
- M3 timing: g1's switch-ins into A fall more often in S's downstream green, when S is draining.

## Manipulation (causal test of M1)
Lost time is paid only on some switches, everything else unchanged:
- `both`: 6 s on every switch (the earlier setting)
- `into_A`: 6 s only when switching into A, switches into B are free
- `into_B`: 6 s only when switching into B, switches into A are free
- `none`: 0 s (reference)

If M1 is right, g1's advantage comes from switches into A, so it stays under `into_A` and mostly disappears under `into_B`.

## Model and factors
`ctm.py` as at this plan's commit, plus a lost-time mode and counters that do not change the dynamics. `entry` send test, 15 s slot, as before.
- short link 5 cells · `one_block`, `two_block` · demand 600, 650, 700, 750 veh/h · p 0.5, 0.75
- lanes `fifo`, `bypass` (two lanes, shared stopline capacity) · rules `g0`, `g1`
- lost mode `both`, `into_A`, `into_B`, `none`
- seeds 600–679 (80, new)

16 cells × 2 lanes × 4 modes × 2 rules × 80 seeds = 20,480 runs.

## Measures
Per run: delay (primary), upstream-only vehicle-seconds, blocked green s, switches, and new counters:
- switch-ins into A, and **futile switch-ins**: a switch into A after which nothing crosses A's stopline before the next decision
- green seconds given to A and to B (after lost time)
- switch-ins into A that happen while S's downstream signal is red

Δ = g1 − g0, paired over seeds, 95 % percentile bootstrap (2,000 resamples). "Winning cells" W are the cells where Δ delay has its interval below 0 under `both`, decided on these seeds, per lane. Cells share seeds; results are counts of cells.

## Hypotheses (fixed now)
- K0 control: under `none`, results equal a run with lost time 0 in the earlier code path (same seed, same rule), and `both` equals lost 6.
- K1 replication: under `both`, Δ delay is below 0 in at least half of the 16 `fifo` cells (HEAVY gave 11 of 16 at 6 s).
- K2 futile switch-ins (M1, descriptive): in W, g1 has fewer futile switch-ins than g0 (interval below 0) in a majority, for each lane.
- K3 causal (M1): among W, Δ delay stays below 0 under `into_A` in a majority, and is below 0 under `into_B` in a minority, for each lane.
- K4 green share (M2): in W, g1 gives A less green than g0 (interval below 0) in a majority.
- K5 timing (M3): in W, the share of A switch-ins during S's downstream red is lower for g1 in a majority.

Claude's expectation, written now: K0, K1, K2 and K3 hold for `fifo`; for `bypass` K3 is weaker because the T lane still moves on a switch into A; K4 holds; K5 is unclear.

## Reading
| outcome | reading within this model |
| --- | --- |
| K0 fails | implementation error; nothing is interpreted |
| K2 and K3 hold | the penalty pays because it avoids paying lost time on switch-ins into A that serve nobody |
| K3 fails, K4 holds | the gain comes from moving green to B, not from avoiding wasted switches |
| K2, K3, K4 all fail | none of the three explains it; report as open |

For the T2 question: whether reducing blocked green reduces waiting, this tells which part of the blocked green matters (green wasted right after a costly switch, or green in general).

## Tests before running
1. `none` and `both` reproduce lost 0 and lost 6 of the current code exactly, for every rule (K0).
2. `into_A` charges lost time only on switches into A (hand case with a fixed plan: green available on B immediately after a switch into B).
3. Futile switch-ins: a hand case where S is full and the front vehicle is bound for S counts a switch into A as futile under `fifo`, not under `bypass` when a T vehicle is waiting.
4. Green seconds of A and B plus lost seconds add up to 1800.
5. All 24 current CTM tests still pass.

## Threats
- Hypotheses written after seeing HEAVY results; fresh seeds guard against noise, not against the choice of explanations.
- Asymmetric lost time is an artificial knob, not a real signal property; it is used only to locate the cost.
- `bypass` doubles storage; known destinations; no route choice; one toy junction; Bernoulli demand; empty start; 1800 s.
- Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
