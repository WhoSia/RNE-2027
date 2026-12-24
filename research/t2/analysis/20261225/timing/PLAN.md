# Is the penalty's gain a timing effect? Decision-grid phase and downstream cycle — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Follows `../../20261224/ctm/MECH_RESULTS.md`, requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
Under heavy demand the penalty g1 beat skip-only g0 when every switch cost 6 s of lost time, but not when only switches into A or only switches into B did, and not with 0 s. Futile switch-ins, green share and switch counts did not explain it (`MECH_RESULTS.md`). What is left is timing: decisions happen every 15 s from t = 0, and the short link's downstream signal runs a 60 s cycle that 15 divides, so the two can lock together. GPT's separate decision-phase runs (`../../20261224/service_window`) also found sign changes with decision-grid phase. This plan was written after seeing those results; the seeds are new.

## Manipulations
- Decision-grid phase φ: decisions at every t > 0 with (t − φ) divisible by 15, for φ = 0, 3, 6, 9, 12 s (φ = 0 is the earlier setting).
- Downstream cycle of the short link(s): 60 s (earlier), 45 and 90 s (multiples of 15), 50 and 70 s (not multiples), and an irregular cycle (each cycle 40–80 s, drawn per seed and link, as in `../../20261224/penalty_rhythm`). Green is the first third of each cycle (60 → 20 s, 45 → 15, 50 → 17, 70 → 23, 90 → 30). In `two_block` B's short link is offset by half a cycle.
- Settings: the 5 phases at 60 s, and the 5 other cycles at φ = 0, so 10 settings.

## Model and other factors
`ctm.py` as at this plan's commit, plus a grid-phase parameter and a schedule option for downstream signals; defaults must reproduce every earlier output. `entry` send test, 15 s slot, approach 20 cells.
- short link 5 cells · `one_block`, `two_block` · 650 and 700 veh/h · p 0.5, 0.75 → 8 cells
- lost time 0 or 6 s (both directions)
- lanes `fifo`, `bypass` (two lanes, shared stopline capacity) · rules `g0`, `g1`
- seeds 700–759 (60, new)

8 cells × 10 settings × 2 lost times × 2 lanes × 2 rules × 60 seeds = 38,400 runs.

## Measures
delay (primary), upstream-only vehicle-seconds, blocked green s, switches, vehicles left. Δ = delay(g1) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples). Cells share seeds; results are counts of cells.

## Hypotheses (fixed now; judged on `fifo`, `bypass` reported beside)
- T0 anchor: at φ = 0, 60 s, 6 s lost time, Δ has its interval below 0 in at least 4 of 8 cells.
- T1 phase: at 60 s and 6 s lost time, the sign of mean Δ is not the same at all five phases in a majority of the 8 cells.
- T2 lock: at φ = 0 and 6 s lost time, the average number of cells with Δ below 0 (interval) over the 45, 60 and 90 s cycles is larger than the average over 50 s, 70 s and irregular.
- T3 lost time: at 0 s lost time, Δ has its interval below 0 in no cell under any of the 10 settings.

Claude's expectation, written now: T0 and T3 hold; T2 holds; T1 is a guess, more likely to hold than not.

## Reading
| outcome | reading within this model |
| --- | --- |
| T0 fails | the gain did not reappear on these seeds; nothing else is interpreted |
| T1 and T2 hold | the gain is a timing effect of the decision grid against the downstream cycle, not a property of the penalty |
| T1 fails, T2 fails | the gain survives changes of phase and cycle; its cause stays open, but it is not this lock |
| only one of T1, T2 holds | timing matters in part; report which |

For the exhibition claim: if the gain is a timing effect, "the penalty helps under heavy demand" must not be stated as a property of the rule.

## Tests before running
1. Defaults (φ = 0, 60 s periodic) reproduce the current outputs exactly for every rule (all existing CTM tests pass, plus an explicit equality check).
2. With φ = 3 the first decision is at t = 3 and decisions are 15 s apart.
3. A periodic schedule written as windows equals the built-in periodic signal; the irregular schedule has cycles of 40–80 s with green the first third, and is identical across rules and lanes for the same seed.
4. fifo = bypass at p = 1 under a non-default phase and cycle.

## Threats
- Hypotheses written after seeing the mechanism run; fresh seeds guard only against noise.
- Cycle length changes the short link's capacity share only by rounding (green is a third of each cycle), but it also changes the time between green starts, which the queue sees.
- `bypass` doubles storage; known destinations; no route choice; one toy junction; Bernoulli demand; empty start; 1800 s.
- Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
