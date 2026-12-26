# Why is the count look-ahead phase-bound at Δ = 30 s? — residue-level probe at C 60 (2026-12-26)

Status: PROPOSED, not yet run and with no code written for it, following `../gcdphase/RESULTS.md` (4247e1c); synthetic and uncalibrated, with plan by Claude.

## Where this comes from
At C 60 s (green 20, red 40), ℓ 0, the count look-ahead gd was alignment-free at Δ 20 (n_gain 6–8, n_loss 0 at all 20 phases) and Δ 25 (n_loss 0 at all 13 phases), and phase-bound at Δ 30: n_gain 1–7, n_loss 0–4 over the 15 phases of the 2 s lattice, across-phase range 66.6k veh·s. The pooled mean Δdelay(gd) by phase runs +0.5k (p 10) down to −66.0k (p 20), −61.9k (p 22), −55.3k (p 24), −37.6k (p 18), −23.6k (p 16), −14.0k (p 14), with all phases at p 0–12 between +0.5k and −7.5k (`../gcdphase/RESULTS.md`).

The derivation says the decision times of phase p at Δ 30 are one coset {p, p + 30 mod 60} of size L = 2. The state-level content of that lock has not been measured: which residues decide for A, how the count estimates look there, and what the link occupancy is. This probe reads the decision state by cycle residue r = t mod 60 and joins it to the sweep's phase means.

## Design
Fixed: C 60 (green 20, red 40), ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells of `../../20261225/timing/SLOT_PLAN.md`.

Probe slots and phases: Δ 30 with phases 0, 2, …, 28 (15 phases) and, as control, Δ 25 with phases 0, 2, …, 24 (13 phases). Rule: gd only. Seeds 1720–1759 (40, the same seeds as the gcdphase sweep, so the phase means join directly without a re-run of the baseline; the sweep's g0 runs supply the comparison). Runs: (15 + 13) × 8 cells × 40 seeds = 8,960. The 2 s lattice and the eight demand cells match `../gcdphase/PLAN.md` exactly: the same cells (one_block/two_block × 650/700 veh/h × p 0.5/0.75), the same junction builder and horizon, and the same `entry` send test.

At every decision point a spy wraps `ctm.count_pick` (existing function; `ctm.py` is not changed) and records: r = t mod 60, the current phase before the choice, the returned pick (after the `entry` skip), est[A], est[B], the S-link occupancy, whether the S exit is green, and the A and B approach amounts. The spy returns the rule's own result untouched, so the simulated run is the same run the sweep made. Nothing else about the run is touched.

Aggregated outputs:
- one residue row per (slot, phase, cell, r): n decisions, pick-A count, sums of est[A], est[B], S occupancy, S-green indicator, A amount, B amount;
- one phase row per (slot, phase, cell): mean delay over seeds and mean decisions per run.

Join: per (slot, phase) the sweep's pooled mean Δdelay(gd) is the mean over the 8 cells of the gd d_delay rows in `../gcdphase/contrasts.csv` at the same point (same seeds and design); the probe's mean gd delay is checked equal to the gd delay in `../gcdphase/runs.csv` for every condition.

## Measures
- Residue table pooled over the 8 cells and 40 seeds: n, pick-A share, mean est margin est[A] − est[B], mean S occupancy, S-green share, mean A and B amounts, by r.
- Coset table per (slot, phase): its residues, the sweep pooled mean Δdelay, mean pick-A share and mean est margin over its residues (weighted by n), and the number of its residues in the pre-green window [50, 60).
- Across the 15 phases of Δ 30: Spearman rank correlation between the phase pooled mean Δdelay and the phase mean est margin; the 5 phases whose residue pair contains r ∈ [50, 60) against the other 10.

## Hypotheses (fixed now)
- **M1 coset structure.** At Δ 30 the decision residues of phase p are exactly {p, (p + 30) mod 60}; at Δ 25 they are the 12 residues {p + 5j mod 60}; over a 1800 s run the spy sees exactly the times t > 0 with (t − p) mod Δ = 0.
- **M2 the pre-green decision favours A.** Pooled over the 8 cells, 40 seeds and the five pre-green residues r ∈ {50, 52, 54, 56, 58} of Δ 30: gd picks A in ≥ 0.6 of decisions and the mean est margin is ≥ +2. At the early-red residues r ∈ {20, 22, 24, 26, 28}: pick-A share ≤ 0.3 and mean margin ≤ −2.
- **M3 the phase order follows the coset's A-preference.** Across the 15 phases of Δ 30, the sweep pooled mean Δdelay(gd) and the phase mean est margin have Spearman correlation ≤ −0.6 (larger A-preference goes with a larger gain). The 5 phases whose residue pair contains r ∈ [50, 60) have at least 2× the mean |pooled Δdelay| of the other 10 phases.
- **M4 the Δ 25 control self-averages.** Every phase's coset has 12 residues including exactly 2 in [50, 60); the across-phase range of the sweep pooled mean Δdelay(gd) is < 12,000 veh·s and n_loss = 0 at all 13 phases.
- **M5 what locks Δ 30 is the pre-green share of the coset.** The fraction of a phase's decision points that fall in [50, 60) is 1/2 for the 5 pre-green phases and 0 for the other 10 at Δ 30, and 1/6 for every phase at Δ 25; the phase mean est margin is higher for the 5 pre-green phases than for the other 10 by at least +2.

## Reading
| outcome | reading within this model |
| --- | --- |
| M1 holds | the lock is a coset lock: each phase visits only its L residues of the 60 s cycle |
| M2 holds | at a decision in the pre-green window the count rule's room term (free cells + Q × green seconds in the slot) makes A the larger estimate, so it pre-positions A for the green onset |
| M3 holds | the phase-level gain tracks the coset's A-preference: the lock is the redistribution of decisions between pre-green and green/mid-red residues |
| M4 holds | with 12 residues the coset samples pre-green and other residues in the same 1/6 proportion at every phase, so the phase effect averages out |
| M2 or M3 fails | the pre-green decision is not the state event behind the Δ 30 lock; record what the residue table shows |
| M5 fails | the pre-green share does not separate the phases; another residue feature carries the lock |

## Tests before running
1. Probe wiring: for one seed and one cell, the probe's delay equals a direct `ctm.simulate("gd", …)` delay within 0.01, and the spy sees exactly the times t > 0 with (t − phase) mod slot = 0.
2. Residues: at Δ 30 the set of residues seen in one run is {p, (p + 30) mod 60}; at Δ 25 it has 12 residues equal to {p + 5j mod 60}.
3. Size and seeds: 224 conditions ((15 + 13) × 8), 8,960 runs, seeds 1720–1759 the same as gcdphase and disjoint from all earlier ranges.
4. Aggregation: the pick-A count is ≤ n; summing n over residues of a condition equals 40 × the mean decision count per run; est sums are finite.
5. Helpers: Spearman with ties gives 1 for identical lists and −1 for reversed lists; the residue mean helper on a synthetic two-row table returns the weighted mean.
6. Conservation: the probe run has left > 0 and wait > 0 on one seed.

## Threats
- The probe uses the same seeds as the sweep, so it explains the measured phase means rather than replicating them on fresh seeds.
- Decision-time state (estimates, occupancy, amounts) is an association with the phase-level delay, not an intervention; a pick difference does not say which pick was right.
- The spy reads the rule's own run; est[A], est[B] are the rule's own estimates, not realized crossings.
- One cycle (C 60), one lost time (ℓ 0), 2 s phase lattice for Δ 30 and Δ 25; 8 cells.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
