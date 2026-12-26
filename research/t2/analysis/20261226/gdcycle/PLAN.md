# Does the count look-ahead keep its gain and its alignment at cycles C = 50 and 75 s? — plan fixed before running (2026-12-26)

Status: PROPOSED, not yet run and with no code written for it, following `../gcdphase/RESULTS.md` (4247e1c); synthetic and uncalibrated, with plan by Claude.

## Where this comes from
The gcd-phase test measured the count look-ahead gd only at the 60 s cycle, and left the other two cycles to the penalty g1. At C 60, gd's sign was alignment-free at 20 s and 25 s decisions and phase-bound at 30 s:
- Δ 20 (g 20, L 3): n_gain 6–8 of 8 and n_loss 0 at all 20 phases of the 1 s lattice; pooled mean −4.7k to −25.9k, across-phase range 21.3k, phase-averaged −12.2k.
- Δ 25 (g 5, L 12): n_loss 0 at all 13 phases, n_gain 7–8; range 1.8k, phase-averaged −11.4k.
- Δ 30 (g 30, L 2): n_gain 1–7, n_loss 0–4; range 66.6k, phase-averaged −20.4k.
- Δ 15 (g 15, L 4): n_gain 0–8, n_loss 0–7; range 31.4k, phase-averaged −10.8k.

The summary left open "whether the count rule's alignment-free sign at 20 s survives other cycles". This plan tests gd at two cycles the rule was not run on: C 50 s (red 30) and C 75 s (red 55), with one dividing grid and one low-gcd control grid at each cycle.

## Design
Fixed: shared lane (`fifo`), short link 5 cells, green 20 s, lost time ℓ 0, `entry` send test, horizon 1800 s, the 8 demand cells of `../../20261225/timing/SLOT_PLAN.md`.

Varied: the four (cycle, Δ) classes below, each on the full 2 s phase lattice (phases 0, 2, …, Δ − 1):

| cycle C | Δ | g = gcd(Δ, C) | L = C/g | phases | role |
| --- | --- | --- | --- | --- | --- |
| 50 | 15 | 5 | 10 | 8 | low-gcd control |
| 50 | 25 | 25 | 2 | 13 | dividing grid, slot = C/2 |
| 75 | 20 | 5 | 15 | 10 | low-gcd control |
| 75 | 25 | 25 | 3 | 13 | dividing grid, slot = C/3 |

That is 44 phase points × 8 cells = 352 conditions. Rules: g0 (skip-only baseline) and gd (count look-ahead with the signal plan) at every condition. Seeds 2000–2029 (30, fresh; disjoint from every range used so far: 350–679, 700–759, 800–859, 900–959, 1000–1059, 1100–1159, 1200–1259, 1300–1359, 1400–1459, 1600–1659, 1700–1719, 1720–1759, 1800–1999). Runs: 44 × 8 × 2 × 30 = 21,120.

Reference, not re-run: g1 at the same four classes on seeds 1720–1759 (`../gcdphase/contrasts.csv`): across-phase range 7.0k (C 50 Δ 15), 51.4k (C 50 Δ 25), 4.7k (C 75 Δ 20), 63.8k (C 75 Δ 25); phase-averaged mean −1.2k, +4.7k, −1.6k, −1.6k.

## Measures
Per condition (cell × phase point) and rule: Δdelay(r) = delay(r) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples), as in `../gcdphase`:
- pooled mean Δdelay of a point (C, Δ, phase) = mean over its 8 cells.
- across-phase range of a (C, Δ) class = max over its lattice phases of the pooled mean minus min.
- phase-averaged mean of a class = mean over its lattice phases of the pooled mean (uniform 2 s lattice).
- n_gain(r), n_loss(r) of a (C, Δ, phase) point = cells (of 8) whose interval is below / above 0.

## Hypotheses (fixed now)
- **B1 the phase-averaged gain survives both cycles.** The phase-averaged pooled mean Δdelay(gd) is below 0 at all four classes, and the mean of the four phase-averaged means is ≤ −5,000 veh·s.
- **B2 the low-gcd controls stay sign-free.** At (C 50, Δ 15) and (C 75, Δ 20): n_loss(gd) = 0 at every phase, and the across-phase range is < 12,000 veh·s.
- **B3a the half-cycle grid is phase-bound.** At (C 50, Δ 25) (L 2, slot = C/2): across-phase range ≥ 20,000 veh·s, and at least one phase has n_gain ≤ 3 (of 8) or n_loss ≥ 1.
- **B3b the third-cycle grid stays sign-free.** At (C 75, Δ 25) (L 3, slot = C/3; the same L as C 60 Δ 20, where gd stayed sign-free): n_loss(gd) = 0 at every phase. Only the sign is thresholded here; the magnitude range at C 60 Δ 20 was 21.3k, so no range threshold is set for this class. This is the closest call.
- **B4 the dividing grid dominates its cycle's control.** At each cycle, the across-phase range at the dividing class is ≥ 3× the range at the low-gcd control: range(C 50 Δ 25) ≥ 3·range(C 50 Δ 15) and range(C 75 Δ 25) ≥ 3·range(C 75 Δ 20).

## Reading
| outcome | reading within this model |
| --- | --- |
| B1 holds | the count rule's phase-averaged gain is not a property of the 60 s cycle or of the 20 s green share |
| B1 fails | the gain needs the 60 s cycle, or one of the two cycles removes it |
| B2 holds | at both cycles the low-gcd grid averages over alignments, as at C 60 Δ 25 |
| B2 fails | a 5 s gcd does not self-average gd at these cycles |
| B3a/B3b hold | gd's sign lock at a dividing grid follows the coset size: L 2 binds (as C 60 Δ 30), L 3 stays free (as C 60 Δ 20) |
| B3b fails | a dividing grid binds gd at C 75 too, at L 3 |
| B4 holds | the dividing-vs-low-gcd range pattern of the penalty carries over to the count rule at both cycles |

## Tests before running
1. With no new rule and phase 0, `ctm.simulate` reproduces `../../20261225/timing/fingerprint_before.txt`.
2. Decision times: for each (cycle, Δ, phase) of the design a spy on `count_pick` sees exactly t > 0 with (t − phase) mod Δ = 0 over a 300 s run.
3. Cosets: for each (cycle, Δ) of the design and phase p, the residues {t mod cycle} of the decision times over one lcm(Δ, cycle) period number L = cycle / gcd(Δ, cycle) and equal {p + j·g mod cycle}; phases 0, 2, … give g distinct cosets.
4. Size and seeds: 44 phase points, 352 conditions, 21,120 runs; seeds 2000–2029 overlap no earlier range.
5. Wiring: for one seed, the rows of `condition` equal a direct `ctm.simulate` run and `ctm.delay` for each rule (delay within 0.01).
6. Conservation: each of the two rules at each cycle conserves vehicles (left > 0, wait > 0) on one seed.
7. Helpers: `contrast` of a rule against itself gives 0; `sd` of a constant list is 0.

## Threats
- Only four classes: one dividing and one low-gcd grid per cycle; the 2 s lattice uses even offsets only. The other two classes of the gcd-phase sweep (C 50 Δ 20, C 75 Δ 30) are not run for gd.
- 30 seeds per condition gives wider bootstrap intervals than the 40 seeds of gcdphase; a cell-level n_loss or n_gain count can miss a boundary cell.
- The plan was written after the C 60 gd phase maps of gcdphase were known; those maps supplied the thresholds and the reading. The classes here are new, the seeds fresh.
- Green is fixed at 20 s, so cycle and red length move together (C 50 red 30 s, C 75 red 55 s); a cycle effect cannot be separated from a red-length effect here.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
