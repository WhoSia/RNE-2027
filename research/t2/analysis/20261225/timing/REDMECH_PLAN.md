# Why does a long red on the short link remove the penalty's gain? — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Follows `REDGREEN_RESULTS.md` (bdda545, 8ebb992), requested by the user. Synthetic, uncalibrated. Plan by Claude.

## Where this comes from
On the shared lane (`fifo`), with 6 s lost time per switch, the penalty g1 beat skip-only g0 in 4–6 of 8 cells when the short link's downstream red was 40 s, and in 1 of 8 when it was 60 s, at every green length (`REDGREEN_RESULTS.md`). The results say when the gain goes, not why. This plan measures what the two rules do differently at red 40, 50 and 60 s. It was written after seeing those results; the seeds are new.

## How the rules differ (from `../../20261224/ctm/ctm.py`)
Both rules weigh each approach by its queue minus the occupancy of the link each vehicle is bound for, and both skip an approach whose head cannot enter its link. g0 counts the occupancy once; g1 multiplies the short link's occupancy by 4 (20 / 5 cells). So g1 turns away from A earlier while the short link S holds vehicles, and both rules are forced the same way when S is completely full.

## Manipulation
Short-link downstream signal: green 20 s, red 40, 50 or 60 s (cycle 60, 70, 80 s), as in `REDGREEN_PLAN.md`. Decision phase 0, 15 s decisions, lost time 6 s on every switch, `entry` send test.
- the same 8 cells: `one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75; short link 5 cells
- lanes `fifo` (judged), `bypass` (beside) · rules g0, g1
- seeds 900–959 (60, new)

8 cells × 3 reds × 2 lanes × 2 rules × 60 seeds = 5,760 runs (a few minutes).

## New measures (added to `ctm.simulate`, defaults and all earlier outputs unchanged)
- `disagree`: on each run, at every decision point, the other rule's choice is computed on the same state without acting on it. `disagree_share` = decision points where the two rules would choose differently ÷ decision points. Reported on the g1 runs (g0 as shadow).
- `s_full_s`: seconds the short link S is completely full.
- existing: share of switch-ins to A that happen while S is red (`switchins_A_Sred / switchins_A`), blocked green seconds `blocked_s`, green seconds given to A, delay.

Δ = g1 − g0, paired over seeds, 95 % percentile bootstrap (2,000 resamples). "Below 0" means the whole interval is below 0. Results are counts of cells.

## Hypotheses (fixed now; judged on `fifo`)
- V0 anchor: Δdelay is below 0 in at least 4 of 8 cells at red 40 s and in at most 2 of 8 at red 60 s.
- V1 nothing to choose: mean `disagree_share` on the g1 runs is lower at red 60 s than at red 40 s in at least 6 of 8 cells.
- V2 return timing: at red 40 s, g1's share of switch-ins to A during S red is lower than g0's (Δ below 0) in at least 4 of 8 cells, and at red 60 s that Δ is smaller in size than at red 40 s in at least 6 of 8 cells.
- V3 blocked green: Δ`blocked_s` is below 0 in at least 4 of 8 cells at red 40 s and is not below 0 in at least 6 of 8 cells at red 60 s.

Claude's expectation, written now: V0 holds; V1 holds (with a long red, S stays full long enough that both rules are forced to the same choice); V3 holds; V2 is a guess either way.

## Reading
| outcome | reading within this model |
| --- | --- |
| V0 fails | the red effect did not reappear on these seeds; nothing else is interpreted |
| V1 holds | under a long red the two rules mostly make the same choices, so the penalty has little room to act |
| V2 holds | the gain at red 40 s comes from g1 waiting for S's green before returning to A, and a long red erases that difference |
| V3 holds | the gain at red 40 s comes with less blocked green, and a long red removes that |
| V1, V2, V3 all fail | none of these accounts for it; the cause stays open |

More than one may hold; they are not exclusive. V1–V3 describe what goes with the gain, not proof of cause.

## Tests before running
1. Defaults reproduce the outputs recorded before the change (`fingerprint_before.txt`), and every earlier CTM, timing and green/red test passes.
2. Computing the shadow rule does not change the run: every earlier output is identical with and without it.
3. With the shadow equal to the running rule, `disagree_share` is 0.
4. `s_full_s` equals the count of full seconds read from the run's trace.
5. 5,760 runs in the condition list; seeds 900–959 overlap no earlier seeds.

## Threats
- Hypotheses written after seeing the red effect; fresh seeds guard only against noise.
- The disagreement share is taken on g1's own path; on g0's path it could differ.
- Green share falls as red grows (0.33 → 0.25), as in the green/red test.
- `two_block` carries most sign changes; 4 cells is small.
- One toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
