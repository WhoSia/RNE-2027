# Does switching back into A during the short link's red remove the penalty's gain? — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Follows `REDMECH_RESULTS.md` (93ac3e9, b6012e0), requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
With the short link's downstream red at 60 s, the penalty g1 no longer beat skip-only g0 on the shared lane (0 of 8 cells), and the three planned accounts failed (`REDMECH_RESULTS.md`). One exploratory difference held in all 8 `fifo` cells at red 60 s: a larger share of g1's switch-ins to A happened while the short link S was red (Δ +0.05 to +0.40), and every switch costs 6 s of lost time. This plan removes those switch-ins and asks whether the gain comes back. It was written after seeing that result; the seeds are new.

## Manipulation: a hold variant of each rule
- `g1h`: g1, except that at a decision point a switch from B into A is refused while S's downstream signal is red, as long as approach B has vehicles. If B is empty the switch goes ahead.
- `g0h`: the same hold applied to g0, as a control, so that a gain from the hold itself is not read as a gain of the penalty.
- Nothing else changes: same weights, same skip, same lost time, same decision grid. The hold is a hypothetical rule for this test, not a proposal.

## Model and other factors
`../../20261224/ctm/ctm.py` with the hold added as an option of `simulate` (defaults and every earlier output unchanged). Green 20 s, red 40, 50 or 60 s on the short link; decision phase 0; 15 s decisions; lost time 6 s on every switch; `entry` send test.
- the same 8 cells: `one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75; short link 5 cells
- lanes `fifo` (judged), `bypass` (beside) · rules g0, g1, g0h, g1h
- seeds 1000–1059 (60, new)

8 cells × 3 reds × 2 lanes × 4 rules × 60 seeds = 11,520 runs (a few minutes).

## Measures
delay (primary), blocked green s, switches, share of switch-ins to A during S red, green seconds to A, vehicles left. Paired differences over seeds, 95 % percentile bootstrap (2,000 resamples). "Below 0" means the whole interval is below 0. Results are counts of cells.

## Hypotheses (fixed now; judged on `fifo`)
- W0 anchor: g1 − g0 is below 0 in at least 4 of 8 cells at red 40 s and in at most 2 of 8 at red 60 s.
- W1 restore: at red 60 s, g1h − g0 is below 0 in at least 4 of 8 cells.
- W2 the penalty, not the hold: at red 60 s, g1h − g0h is below 0 in at least 4 of 8 cells.

Claude's expectation, written now: W0 holds; W1 holds; W2 is a guess, slightly more likely to fail than hold.

## Reading
| outcome | reading within this model |
| --- | --- |
| W0 fails | the red effect did not reappear on these seeds; nothing else is interpreted |
| W1 and W2 hold | g1's switch-ins to A during a long red are what removes its gain; without them the penalty helps again |
| W1 holds, W2 fails | holding A during S red helps by itself, for either rule; the penalty adds nothing at red 60 s |
| W1 fails | switch-ins to A during S red are not what removes the gain; the cause stays open |

## Tests before running
1. Defaults reproduce the outputs recorded before the change (`fingerprint_before.txt`); every earlier CTM, timing, green/red and long-red test passes.
2. With S always green, `g1h` = g1 and `g0h` = g0 exactly.
3. On `g1h` and `g0h` runs no switch into A happens while S is red and B has vehicles (checked on the run's trace).
4. 11,520 runs in the condition list; seeds 1000–1059 overlap no earlier seeds.

## Threats
- Hypotheses written after the exploratory switch-in finding; fresh seeds guard only against noise.
- The hold also changes how long B keeps green and how A's queue grows, so a restored gain does not isolate lost time alone.
- Green share falls as red grows. `two_block` carries most sign changes; 4 cells is small.
- One toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
