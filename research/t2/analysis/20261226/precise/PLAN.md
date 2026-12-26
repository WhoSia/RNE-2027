# Is the phase-10 one_block excess of the exact oracle real, and how large? — precision re-test with 200 fresh seeds (2026-12-26)

Status: PROPOSED, not yet run and with no code written for it, following `../gcdphase/RESULTS.md` (4247e1c); synthetic and uncalibrated, with plan by Claude.

## Where this comes from
The L4 failure of the grid-phase test is one point: (C 60, Δ 20, phase 10, ℓ 0), where the exact one-slot oracle g★ lost against skip-only g0 in the one_block cells. Two samples of the same point disagreed on how many of the four one_block cells clear 0:
- grid-phase, seeds 1600–1659 (60 seeds): g★ one_block d_delay +383 [+11, +811], +2,374 [+591, +4,350], +399 [−221, +1,093], +2,616 [+582, +4,677]; 3 of 4 intervals above 0; pooled one_block mean +1,443 veh·s.
- gcd-phase anatomy, seeds 1720–1759 (40 seeds): g★ one_block d_delay −377 [−699, +1], +3,126 [+1,318, +4,817], +207 [−727, +1,352], +821 [−1,085, +2,918]; 1 of 4 intervals above 0; pooled mean +945 veh·s.

The state signature behind the failure replicated (gcdphase A2–A5 held on 40 seeds), and the pooled delay over all eight cells is still a gain for g★ because every two_block cell gains. The question left open is whether the one_block excess is a small real effect that 40–60 seeds resolve only intermittently, or a sampling accident of the significance boundary. This plan settles it with a larger fresh sample and reads the two earlier counts through the power they had.

## Design
Fixed point: cycle C 60 s (green 20, red 40), decision interval Δ 20 s, grid phase 10 s, lost time ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells of `../../20261225/timing/SLOT_PLAN.md`.

Rules: g0 (skip-only baseline), g1 (occupancy penalty), g★ (code name `oracle`, the exact one-slot oracle), gd (count look-ahead with the signal plan).

Seeds 1800–1999: 200 fresh seeds, disjoint from every range used so far (350–679, 700–759, 800–859, 900–959, 1000–1059, 1100–1159, 1200–1259, 1300–1359, 1400–1459, 1600–1659, 1700–1719, 1720–1759).

Runs: 8 cells × 4 rules × 200 seeds = 6,400. Each rule is compared with g0 paired over seeds, as in the earlier runs.

## Measures
- Per cell and rule: d_delay = mean over seeds of delay(rule) − delay(g0), its 95 % percentile bootstrap interval (2,000 resamples) and the seed standard deviation sd of the paired differences.
- Pooled one_block mean of a rule: mean of its four one_block cell means. Its 95 % interval is the mean ± 1.96·√(Σ se_c²)/4 with se_c = sd_c/√200 (the four cells are independent samples).
- Power at n = 40 and n = 60 for each one_block cell: Φ(|δ|√n/σ − 1.96) with δ and σ the 200-seed cell mean and sd (normal-theory power of a two-sided 5 % test that matches the bootstrap decision rule of the earlier runs). The predicted distribution of the count of one_block cells with an interval above 0 is the Poisson-binomial law over the four cells with those powers; report the probability of the counts seen earlier (1 of 4 at n = 40; 3 of 4 at n = 60).
- Compatibility of each earlier sample with the 200-seed estimate: z = (old − new)/√(se_old² + se_new²), with se_new = sd/√200 and se_old from the published interval half-width/1.96; per cell and for the pooled mean (pooled se from the four cells' se). Report the inverse-variance weighted mean of the three independent samples (60 + 40 + 200 = 300 seeds) per cell and pooled, as an exploratory summary.

## Hypotheses (fixed now)
- **P1 the one_block excess is real.** The pooled one_block mean d_delay(g★) is above 0 with its 95 % interval entirely above 0.
- **P2 it is small.** The pooled one_block mean d_delay(g★) is below 2,500 veh·s and at most half of |pooled one_block mean d_delay(gd)| on the same 200 seeds.
- **P3 40–60 seeds resolve it only part of the time.** At least 2 of the 4 one_block cells have normal-theory power below 0.5 at n = 40; and in the predicted count distribution from the 200-seed δ and σ, each of the two earlier counts (1 of 4 at n = 40, 3 of 4 at n = 60) has probability ≥ 0.05.
- **P4 the two earlier samples agree with the 200-seed estimate.** For every one_block cell both earlier estimates satisfy |old − new| ≤ 1.96·√(se_old² + se_new²), and the same holds for the pooled one_block mean.
- **P5 gd replicates on the larger sample.** gd has 8 gains and 0 losses of 8 cells; its pooled one_block mean d_delay is ≤ −2,500 veh·s and its pooled two_block mean is below 0.

Exploratory, not judged: g1's per-cell and pooled signs at the point; g★'s two_block means; the 300-seed weighted estimates.

## Reading
| outcome | reading within this model |
| --- | --- |
| P1 holds | the one_block excess of g★ at phase 10 is a real small loss against skip-only, not a zero effect |
| P1 fails | with 200 seeds the excess is indistinguishable from 0; the L4 failure is an alignment point where g★ fails to gain, not a measurable loss |
| P2 holds | the excess is small in absolute size and far below the count rule's gain on the same cells |
| P3 holds | the 60-seed 3 of 4 and the 40-seed 1 of 4 are both likely draws from the same small effect: the disagreement is a power boundary, not a different effect |
| P4 holds | no evidence that the three samples measure different effects; the spread is sampling noise |
| P5 holds | the count rule's advantage at this point is stable at 200 seeds |

## Tests before running
1. With no new rule and phase 0, `ctm.simulate` reproduces `../../20261225/timing/fingerprint_before.txt`.
2. Decision times: at phase 10 a spy on `oracle_pick` sees exactly t > 0 with (t − 10) mod 20 = 0 over a 300 s run.
3. Size and seeds: 8 cells × 4 rules × 200 seeds = 6,400 runs; seeds 1800–1999 overlap no earlier range.
4. Wiring: for one seed, the rows of `condition` equal a direct `ctm.simulate` run and `ctm.delay` for each rule (delay within 0.01).
5. Helpers: `contrast` of a rule against itself gives 0; `sd` of a constant list is 0; `normal_power(δ, σ, n)` equals Φ(|δ|√n/σ − 1.96); the Poisson-binomial probability of all counts sums to 1.
6. Conservation: each of the four rules at the point conserves vehicles (left > 0, wait > 0) on one seed.

## Threats
- One point only (C 60, Δ 20, phase 10, ℓ 0) and one workload family; the 8 cells span two scenarios, two arrival rates and two shares.
- Power uses the normal approximation with the 200-seed mean and sd as truth; the earlier decision rule is a percentile bootstrap interval, so the match is close but not exact. The earlier SEs are approximated from published interval widths.
- The three samples use disjoint seeds and the same code, so their independence is the basis of the z comparison; a code path that differs between grid-phase and gcd-phase would not show in the seeds.
- 200 seeds gives a standard error of about 1/√200 of the seed spread; a real effect of a few hundred veh·s can still be inside the interval.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
