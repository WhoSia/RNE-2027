# Results — why lost time favours the penalty (run 2026-12-24)

Status: RUN (one machine, not independently reproduced). Synthetic, uncalibrated. Plan: [MECH_PLAN.md](MECH_PLAN.md), committed before the code and the run (0f31524); code and tests before the run (b6ca4d2). Data: `mech_contrasts.csv` (128 rows), `mech_runs.csv` (256 rows of means). 16 cells × 2 lanes × 4 lost-time modes × 2 rules × 80 seeds (600–679), 20,480 runs, about 10 min on 4 processes.

Run: `python mech.py` · verdict: `python summarize_mech.py` · tests: `python -m unittest discover -s research/t2/analysis/20261224/ctm -v` (28 pass).

SHA-256: `mech_contrasts.csv` de8464cedfc340f9c14590398972491727ae74e861c8e810d8100e92d7145d2b, `mech_runs.csv` df3009f053f10db7866d44f2f6342edc09710bbc3470f98c6b53d293fbb74a29.

## Verdict
**None of the three planned explanations accounts for the gain. The futile-switch explanation was wrong from its premise: with the skip and the `entry` test, futile switch-ins into A almost never happen for either rule.** The gain needs lost time on both directions at once, which points to timing; that was not tested here.

| hypothesis | `fifo` | `bypass` |
| --- | --- | --- |
| K0 modes reproduce lost 0 and lost 6 | Held (test) | Held (test) |
| K1 Δ delay below 0 under `both` in at least half | Held: 11 of 16 | Held: 16 of 16 |
| K2 fewer futile switch-ins with g1 in W | Failed: 0 of 11 (both rules near 0) | Failed: 0 of 16 |
| K3 gain stays under `into_A`, mostly gone under `into_B` | Failed: 5 of 11 and 6 of 11 | Failed, reversed: 0 of 16 and 9 of 16 |
| K4 less green to A with g1 in W | Failed: 5 of 11 | Failed: 1 of 16 (g1 gives A more green) |
| K5 fewer A switch-ins during S's red with g1 in W | Failed: 4 of 11 | Held: 10 of 16 |

Claude's written expectation (K2 and K3 hold for `fifo`) was wrong.

Mean Δ delay (g1 − g0, vehicle-seconds) over the 16 cells:

| lost-time mode | `fifo` | `bypass` |
| --- | --- | --- |
| `both` (6 s each switch) | −12,100 | −29,369 |
| `into_A` only | +2,198 | +7,916 |
| `into_B` only | +25,692 | −10,422 |
| `none` | +8,317 | +11,548 |

The effect is not additive. With `fifo`, lost time on only one direction leaves the penalty worse than skip-only on average, and lost time on switches into B alone makes it much worse; only lost time on both directions makes it better. Upstream-only waiting agrees in sign with delay in every winning cell.

## What this rules out, within this model
- The penalty does not win by avoiding switches into a blocked approach. The skip already prevents those for both rules.
- It does not win by giving A less green (with the bypass it gives A more).
- It does not win by switching less (`HEAVY_RESULTS.md`).

## Left open
Because the gain appears only when both directions cost lost time, the most likely remaining cause is how the switch times line up with the 15 s decision grid and the 60 s downstream cycle. The separate decision-phase work in `../service_window` already found that results change sign with decision-grid phase. Testing that needs its own plan.

## Limits
Asymmetric lost time is an artificial knob used only to locate the cost. Hypotheses written after the heavy-demand run; fresh seeds guard only against noise. `bypass` doubles storage. Known destinations, no route choice, one toy junction, Bernoulli demand, empty start, 1800 s, cells share seeds. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.
