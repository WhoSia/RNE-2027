# Is the penalty's gain set by the share of each decision interval lost to switching? — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Follows `DEDUCE_RESULTS.md` (f45714f), requested by the user. Synthetic, uncalibrated. Derivation and plan by Claude.

## Where this comes from
With 6 s lost time the penalty g1 beat skip-only g0 at 15 s decisions, lost almost everywhere at 10 s, and won only in places at 20 s (`DEDUCE_RESULTS.md`). At 15 s decisions it never won without lost time and won more as lost time grew from 0 to 6 s (`../../20261224/ctm/HEAVY_RESULTS.md`). So the gain depends on lost time ℓ and decision interval Δ together. This plan derives which combination should matter and tests it where the candidates disagree. It was written after seeing those results; the seeds are new.

## Derivation: the switching budget
If the controller switches at a share s of its decision points, it loses s·ℓ/Δ of every second to lost time, so the junction can serve at most Q(1 − s·ℓ/Δ) veh/s. With total arrivals Λ = λ_A + λ_B (both approaches at the same vph, λ = vph/3600), the junction keeps up only if

 s < s* = (1 − Λ/Q) · Δ/ℓ.

At 650 veh/h, 1 − Λ/Q = 0.278; at 700 veh/h, 0.222. Both rules switch at s ≈ 0.5–0.87 of decision points at Δ = 15 s (`hold_runs.csv`, red 40 s), and s* = 0.56–0.69 at ℓ = 6, Δ = 15 s, so the earlier gains sat where the switching budget is close to binding. A rule that spends the budget better should matter most there: well below s* (ℓ/Δ small) switching is cheap and the two rules differ little; well above (ℓ/Δ large) the junction is oversaturated whatever the rule does.

Law **F1 (ratio)**: the sign and size of the gain depend on ℓ and Δ only through ℓ/Δ (for fixed demand), because s* does. Prediction: equal ℓ/Δ gives the same outcome; ℓ/Δ = 0.6 (s* 0.37–0.46, below the observed s) gives no gain, as at ℓ = 6, Δ = 10 s.

Alternatives, each also built from model quantities:
- **F2 (usable green)**: what matters is the green left in one interval after a switch, Δ − ℓ, against the short link's start-up time L/w = 5 s. Prediction: gain when Δ − ℓ ≥ 5 s and ℓ > 0; equal Δ − ℓ gives the same outcome.
- **F3 (lost time alone)**: only ℓ matters. Equal ℓ gives the same outcome whatever Δ.
- **F4 (decision interval alone)**: only Δ matters.

## Run
Points (ℓ, Δ) chosen so that each candidate has groups of equal value and F1 and F2 disagree at two points:
- ℓ/Δ = 0: (0, 10), (0, 15), (0, 20)
- ℓ/Δ = 0.2: (2, 10), (3, 15), (4, 20)
- ℓ/Δ = 0.4: (4, 10), (6, 15), (8, 20)
- ℓ/Δ = 0.6: (6, 10), (9, 15), (12, 20)
- also (2, 15), (4, 15), (2, 20), (6, 20), (8, 10) so that ℓ = 2, 4, 6, 8 each appear at more than one Δ
- 17 points in all. F1 and F2 disagree at (9, 15) and (12, 20): ℓ/Δ = 0.6 but Δ − ℓ = 6 and 8 s.

Fixed: shared lane (`fifo`), short link 5 cells, green 20 s, red 40 s (the setting where the gain is known), decision phase 0, `entry` send test; the same 8 demand cells (`one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75); rules g0, g1; seeds 1200–1259 (60, new).

17 points × 8 cells × 2 rules × 60 seeds = 16,320 runs (about 8 minutes on 4 processes).

## Measures
Δdelay = delay(g1) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples). For each point, n_gain = number of the 8 cells whose interval is below 0. Also recorded: each rule's switch share s = switches ÷ decision points, to compare with s*.

## Hypotheses (fixed now)
- F0 anchor: at (6, 15), n_gain ≥ 4.
- F1 ratio: (a) within each equal-ratio group (0, 0.2, 0.4, 0.6) the n_gain values differ by at most 1; and (b) n_gain ≤ 1 at both (9, 15) and (12, 20).
- F2 usable green: n_gain ≥ 4 at both (9, 15) and (12, 20); and within each equal-(Δ − ℓ) pair, (4, 10) and (9, 15) at 6 s, (2, 10) and (12, 20) at 8 s, (3, 15) and (8, 20) at 12 s, n_gain differs by at most 1.
- F3 lost time alone: within each equal-ℓ group (ℓ = 0, 2, 4, 6, 8), n_gain differs by at most 1.
- F4 interval alone: within each Δ, n_gain differs by at most 1 across its ℓ values.

A law "holds" only if all its parts hold. F1 and F2 cannot both hold.

Claude's expectation, written now: F0 holds; F1 holds in part (b) and possibly (a); F2, F3 and F4 fail. F3 is expected to fail because ℓ = 6 already gave opposite results at Δ = 10 and 15 s.

## Reading
| outcome | reading within this model |
| --- | --- |
| F0 fails | the anchor gain did not reappear; nothing else is interpreted |
| F1 holds | the gain is governed by the share of each decision interval lost to switching, consistent with the switching-budget derivation |
| F1 (b) holds, (a) fails | high lost-time share removes the gain as derived, but equal ratios are not equivalent elsewhere |
| F2 holds | what matters is the green left after a switch against the short link's start-up time |
| F3 or F4 holds | one quantity alone governs the gain |
| none holds | none of these combinations of ℓ and Δ governs it; report the n_gain table |

## Tests before running
1. The (6, 15) point builds the same junction and gives the same runs as the green/red test's (20, 40) setting for the same seed.
2. Lost time ℓ and interval Δ reach `ctm.simulate` as given: green lost per switch equals ℓ (checked as in `../../20261224/ctm/test_mech.py`), decisions are Δ apart.
3. With ℓ = 0 the run equals the earlier no-lost-time behaviour.
4. 16,320 runs in the condition list; seeds 1200–1259 overlap no earlier seeds.

## Threats
- Hypotheses written after seeing the decision-interval results; fresh seeds guard only against noise.
- n_gain counts cells, 0 to 8; "differ by at most 1" is a coarse test.
- One red/green setting (20 s / 40 s) and one link length (5 cells); the derivation of s* ignores the short link entirely, so it cannot explain the red-length effect.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
