# Does the Δ 30 coset account extend to Δ 20 (L = 3)? — residue-level probe at C 60 (2026-12-29)

Status: PROPOSED, not yet run and with no code written for it, following `../../20261226/gd30/RESULTS.md` (67600217) and `../../20261226/gcdphase/RESULTS.md` (4247e1c); synthetic and uncalibrated, with plan by Claude.

## Where this comes from
At C 60 s (green 20, red 40), ℓ 0, the gcd-phase sweep (`../../20261226/gcdphase/contrasts.csv`) measured the count look-ahead gd at 1 s phase lattice for Δ 10–30. For Δ 20 (1 s lattice, 20 phases, 40 seeds, 8 cells) gd gains in 6–8 of 8 cells at every phase and loses in none (n_loss 0 at all 20 phases), with phase pooled mean Δdelay from −4,653 (p 4) to −25,923 (p 19), across-phase range 21,270 veh·s, phase average −12.2k. On the 10 even phases (p 0, 2, …, 18) the mean is −8,431 for p 0–8 and −15,922 for p 10–18: the 5 phases whose coset contains a pre-green residue (p 10, 12, 14, 16, 18) gain 7,491 veh·s more.

The Δ 30 probe (`../../20261226/gd30/RESULTS.md`, seeds 1720–1759) showed that with L = 2 each phase visits the pair {p, p + 30}; the coset structure was exact, while the pre-registered M2, M3 and M5 failed. Exploratorily the phase order was carried by the split of the count margin across the pair (Spearman(d_delay, margin at r = p) +0.76, at r = p + 30 −0.80, difference −0.80; the two margins anti-correlated −0.97), and at r 56–58 the entry skip overrode the A-preferring estimate at S occupancy 4.1 of 5 (pick-A 0.27–0.31, gain falling to −11k to −14k). At Δ 25 (L = 12) every coset has the same 1/6 pre-green share and the phases are flat (range 1.8k). The summary's open question is "whether the Δ 20 (L 3) residue structure matches the Δ 30 margin split" (`../../20261225/SUMMARY.md`).

At Δ 20, g = gcd(20, 60) = 20 and L = C / g = 3: the decision residues of phase p are the coset {p, (p + 20) mod 60, (p + 40) mod 60}. On the 2 s lattice (phases 0, 2, …, 18) the 10 cosets partition the 30 even residues; the 5 even pre-green residues r ∈ {50, 52, 54, 56, 58} each fall in one of the 5 phases p ∈ {10, 12, 14, 16, 18} as its third residue r = p + 40, giving those phases a pre-green share of 1/3 against 0 for the other 5. This is the first L = 3 coset at C 60 to be read at residue level, and the sweep says its sign stays free while the magnitude spans 19.4k on the probed even phases.

## Design
Fixed exactly as `../../20261226/gd30/PLAN.md`: C 60 (green 20, red 40), ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, horizon 1800 s, the 8 demand cells of `../../20261225/timing/SLOT_PLAN.md` (one_block/two_block × 650/700 veh/h × p 0.5/0.75).

Probe slot and phases: Δ 20 on the 2 s lattice, phases 0, 2, …, 18 (10 phases). Rule: gd only. Seeds 1720–1759 (40, the same seeds as the gcdphase sweep and the gd30 probe, so the phase means join directly; the sweep's g0 runs supply the comparison). Runs: 10 × 8 cells × 40 seeds = 3,200. The probe is the gd30 probe unchanged (`gd30.probe_seed`, imported): at every decision point a spy wraps `ctm.count_pick` (existing function; `ctm.py` is unchanged) and records r = t mod 60, the returned pick (after the `entry` skip), est[A], est[B], S-link occupancy, S-green flag, and the A and B approach amounts; the spy returns the rule's own result untouched.

Aggregated outputs: one residue row per (phase, cell, r): n, pick-A count, sums of est[A], est[B], S occupancy, S-green indicator, A amount, B amount; one phase row per (phase, cell): mean delay over seeds and mean decisions per run.

Join: per phase the sweep pooled mean Δdelay(gd) is the mean over the 8 cells of the gd d_delay rows in `../../20261226/gcdphase/contrasts.csv` at cycle 60, slot 20, that phase; the probe mean delay must equal the gd delay in `../../20261226/gcdphase/runs.csv` within 0.01 at all 80 conditions.

## Measures
- Residue table pooled over the 8 cells and 40 seeds for the even residues r = 0, 2, …, 58: n, pick-A share, mean est margin est[A] − est[B], mean S occupancy, S-green share, mean A and B amounts.
- Phase coset table per (phase): its residues, sweep pooled d_delay, n_gain, n_loss, probe pick-A share, est margin, pre-green share.
- Across the 10 phases: Spearman rank correlation between sweep pooled d_delay and the phase mean est margin, and (exploratory) with the margin at r = p, r = p + 20 and r = p + 40 and with the difference margin(r = p + 40) − margin(r = p).

## Hypotheses (fixed now)
- **N1 coset and join.** Each phase p ∈ {0, 2, …, 18} visits exactly the residues {p, (p + 20) mod 60, (p + 40) mod 60}; the 10 cosets partition the 30 even residues; every residue n > 0; probe mean delay equals gcdphase gd delay within 0.01 at all 80 conditions.
- **N2 pre-green share.** The 5 phases p ∈ {10, 12, 14, 16, 18} each have exactly one residue in [50, 60), share 1/3 (±0.02); the other 5 phases have share 0.
- **N3 pre-green phases gain more.** On the sweep at the 10 probed phases: n_loss 0 at all 10, across-phase range < 25,000 veh·s, and the mean pooled d_delay of the 5 pre-green phases is at least 3,000 veh·s below that of the other 5 (the sweep reads −15,922 against −8,431).
- **N4 the pre-green decision favours A.** Pooled over the 5 even pre-green residues r ∈ {50, 52, 54, 56, 58}, gd picks A in ≥ 0.5 of decisions and the mean est margin is ≥ +2.0.
- **N5 the entry-skip cap does not recur at Δ 20.** Pooled pick-A at r ∈ {56, 58} is ≥ 0.5 and no more than 0.05 below pick-A at r ∈ {50, 52, 54}; and the mean |sweep pooled d_delay| over p ∈ {16, 18} is ≥ that over p ∈ {10, 12, 14} (the sweep reads 20,536 against 12,847).

## Reading
| outcome | reading within this model |
| --- | --- |
| N1 holds | the coset lock holds for L = 3 too and the probe is the same run as the sweep |
| N2, N3 hold | the pre-green share of the coset separates the phase gains at L = 3 (it did not at L = 2, where M5 failed), so the phase map is the pre-green share's doing |
| N3 fails | the pre-green share does not carry the phase gains at L = 3; record what the residue table shows |
| N4 holds | at the pre-green residues the count rule pre-positions A as at Δ 30's r 50–54 (where pick-A was 0.605–0.614) |
| N4 fails | the Δ 30 M2 failure recurs: the returned pick does not follow the A-preferring estimate at pre-green residues |
| N5 holds | no entry-skip cap at r 56–58 when the coset has 3 residues (the Δ 30 cap does not generalise) |
| N5 fails | the entry-skip cap recurs at Δ 20: the pre-green A-preference is overridden when the S link is near full |

## Tests before running
1. Probe wiring: for one seed and one cell, the probe delay equals a direct `ctm.simulate("gd", ...)` delay within 0.01, and the spy sees exactly the times t > 0 with (t − phase) mod 20 = 0.
2. Residues: at Δ 20 with phase 14 the set of residues seen in one run is {14, 34, 54}; its 3 residues are the coset of `gcdphase` summarizer's `coset(20, 14)`.
3. Size and seeds: 80 conditions (10 × 8), 3,200 runs, seeds 1720–1759, disjoint from all earlier ranges except the gcdphase sweep and gd30 probe they join.
4. Aggregation: the pick-A count is ≤ n; summing n over residues of a condition equals 40 × the mean decision count per run; est sums are finite.
5. Helpers: the summarizer's coset, residue means, phase margin and Spearman behave on synthetic rows (Spearman 1 for identical, −1 for reversed lists).
6. Conservation: the probe run has left > 0 and wait > 0 on one seed.

## Threats
- The probe uses the same seeds as the sweep, so it explains the measured phase means rather than replicating them on fresh seeds.
- Decision-time state (estimates, occupancy, amounts) is an association with the phase-level delay, not an intervention; a pick difference does not say which pick was right.
- The probe runs on the 2 s lattice (even residues only, 10 phases): the odd phases and odd residues of the sweep's 1 s lattice at Δ 20 are not read.
- One cycle (C 60), one lost time (ℓ 0), one slot (Δ 20), 8 cells; the sweep's 20-phase range 21,270 is quoted only through the 10 probed phases.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
