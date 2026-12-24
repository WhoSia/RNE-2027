# Why does the penalty's gain vanish at a 90 s downstream cycle? Green and red length varied apart — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Extends the timing test (`PLAN.md`, results `RESULTS.md`, 37cba79), requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
In the timing test, with 6 s lost time per switch, the penalty g1 beat skip-only g0 in most cells at 45 s, 50 s, 60 s and irregular downstream cycles, in half the cells at 70 s, and in 1 of 8 at 90 s (4 of 8 against it, all `two_block`). That 90 s result was exploratory. In that test green was always a third of the cycle, so the 90 s cycle had both a longer green (30 s) and a longer red (60 s) than the 60 s cycle (20 s and 40 s). This plan separates the two. It was written after seeing those results; the seeds are new.

## Manipulation
Short-link downstream signal with green G and red R set apart, cycle G + R, green at the start of each cycle (as before). In `two_block` B's short link is offset by half a cycle (rounded down), as before.
- G = 20, 25, 30 s × R = 40, 50, 60 s → 9 settings.
- (20, 40) is the earlier 60 s cycle; (30, 60) is the earlier 90 s cycle.

## Model and other factors
`../../20261224/ctm/ctm.py` as at this plan's commit (no change needed: `LinkSpec(cells, green, offset, cycle)` already takes any G and cycle). Runner added to `timing.py`. `entry` send test, 15 s slot, decision-grid phase 0, approach 20 cells, lost time 6 s on every switch.
- short link 5 cells · `one_block`, `two_block` · 650 and 700 veh/h · p 0.5, 0.75 → the same 8 cells as the timing test
- lanes `fifo`, `bypass` · rules `g0`, `g1`
- seeds 800–859 (60, new)

8 cells × 9 settings × 2 lanes × 2 rules × 60 seeds = 17,280 runs (about 8 minutes on 4 processes, judging by the last run).

## Measures
delay (primary), upstream-only vehicle-seconds, blocked green s, switches, vehicles left. Δ = delay(g1) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples). "Below 0" means the whole interval is below 0. Results are counts of cells (cells share seeds).

## Hypotheses (fixed now; judged on `fifo`, `bypass` reported beside)
- U0 anchor: at (20, 40) Δ is below 0 in at least 4 of 8 cells, and at (30, 60) in at most 2 of 8.
- U1 red: at each green length, going from R = 40 to R = 60 lowers the number of cells below 0 by at least 3, at 2 or more of the 3 green lengths.
- U2 green: at each red length, going from G = 20 to G = 30 lowers the number of cells below 0 by at least 3, at 2 or more of the 3 red lengths.

Claude's expectation, written now: U0 holds; U1 holds; U2 fails. This is a guess with little behind it.

## Reading
| outcome | reading within this model |
| --- | --- |
| U0 fails | the 90 s exception did not reappear on these seeds, or the 60 s gain did not; nothing else is interpreted |
| U1 holds, U2 fails | a long red on the short link removes the gain; green length does not |
| U2 holds, U1 fails | a long green removes the gain; red length does not |
| both hold | either lengthening removes it; total cycle length (or both) matters |
| neither holds | the loss needs a long green and a long red together; it is a corner effect, not a single cause |

For the exhibition claim: the result says which downstream signal settings the "penalty helps with lost time" statement covers.

## Tests before running
1. (20, 40) builds the same junction as the timing test's 60 s cycle, and (30, 60) the same as its 90 s cycle, for both scenarios and lanes.
2. For each (G, R): the short link is green for G s and red for R s in every cycle, and B's offset in `two_block` is (G + R) // 2.
3. fifo = bypass at p = 1 for (25, 50) and (30, 60).
4. 17,280 runs in the condition list; all earlier CTM and timing tests still pass.

## Threats
- Green share G / (G + R) also changes (0.25 to 0.43), so the short link's capacity share moves with both factors; a red effect and a share effect are not fully apart.
- The 90 s exception was found in an exploratory look; the hypotheses were written after it. Fresh seeds guard only against noise.
- The exception sat in `two_block`, where both short links share the cycle; with 4 `two_block` cells the counts are small.
- `bypass` doubles storage; known destinations; no route choice; one toy junction; Bernoulli demand; empty start; 1800 s.
- Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
