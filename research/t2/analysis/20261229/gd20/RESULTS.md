# Gd-20 results — does the Δ 30 coset account extend to Δ 20 (L = 3)? (2026-12-29)

Plan: `PLAN.md`, committed before code and run (3bb95c1d); code and tests `gd20.py`, `summarize.py`, `test_gd20.py` (eedb95a8; the N1 residue-row check in `summarize.py` was corrected before this record, the data unchanged). Run: 80 conditions × 40 seeds = 3,200 probe runs, seeds 1720–1759 (the gcdphase sweep seeds), about 2 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Probe: C 60 (green 20, red 40), ℓ 0, `entry`, shared lane (`fifo`), short link 5 cells, 8 demand cells, rule gd only, spy on `ctm.count_pick` at every decision point (the `gd30.probe_seed` code, imported unchanged). Δ 20 on the 2 s lattice: 10 phases 0, 2, …, 18, each visiting the coset {p, p + 20, p + 40} mod 60 (all 30 even residues). At each decision: r = t mod 60, returned pick (after the entry skip), est[A], est[B], S occupancy, S-green flag, A and B amounts. The probe's mean delay equals the gcdphase gd delay in every condition (max |difference| 0.0000 over 80 conditions), so the sweep's pooled d_delay joins directly.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| N1 coset and join: phase p visits {p, p + 20, p + 40} mod 60, the 10 cosets partition the 30 even residues, all n > 0, probe delay = sweep gd delay within 0.01 | all 10 cosets exact, 30 residues, every residue n ≥ 1,160; max join difference 0.0000 over 80 conditions | yes |
| N2 pre-green share: phases 10, 12, 14, 16, 18 have share 1/3 (±0.02), the other 5 have 0 | shares 0.333 × 5 and 0 × 5 exactly | yes |
| N3 pre-green phases gain more: at the 10 probed phases n_loss 0, range < 25,000, pre-green mean ≤ other − 3,000 | n_loss 0, range 19,363 (−4,653 at p 4 to −24,016 at p 18), pre-green −15,922 vs other −8,431 (gap 7,491) | yes |
| N4 pre-green decision favours A: pooled over r 50–58, pick-A ≥ 0.5 and margin ≥ +2 | pick-A 0.459 (no) though margin +4.43 (yes); r 50/52/54 pick-A 0.371/0.287/0.418, r 56/58 0.603/0.617 | **no** |
| N5 the entry-skip cap does not recur at Δ 20: pick-A(56,58) ≥ 0.5 and ≥ pick-A(50–54) − 0.05; mean \|d\| p 16,18 ≥ p 10–14 | pick-A 0.610 vs 0.359 (S occ 3.79 vs 3.89); \|d\| 20,536 vs 12,847 | yes |

The plan stated N1–N5 as expectations. N1, N2, N3 and N5 held; N4 failed.

## Delta 20 residue table (pooled 8 cells × 40 seeds, even residues)

| r | n | pick-A | margin estA − estB | S occ | S green | A q | B q |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 9,280 | 0.634 | +5.94 | 3.37 | 1.00 | 24.2 | 29.8 |
| 2 | 9,600 | 0.607 | +5.77 | 2.56 | 1.00 | 24.6 | 35.6 |
| 4 | 9,600 | 0.867 | +4.92 | 1.59 | 1.00 | 11.2 | 42.1 |
| 6 | 9,600 | 0.857 | +4.84 | 1.09 | 1.00 | 12.1 | 42.3 |
| 8 | 9,600 | 0.842 | +4.64 | 0.66 | 1.00 | 14.4 | 36.1 |
| 10 | 9,600 | 0.840 | +4.53 | 0.34 | 1.00 | 18.6 | 29.2 |
| 12 | 9,600 | 0.840 | +4.58 | 0.23 | 1.00 | 25.4 | 28.5 |
| 14 | 9,600 | 0.841 | +3.76 | 0.31 | 1.00 | 30.5 | 15.1 |
| 16 | 9,600 | 0.887 | +2.68 | 0.52 | 1.00 | 23.8 | 17.8 |
| 18 | 9,600 | 0.867 | +1.63 | 0.52 | 1.00 | 22.9 | 24.1 |
| 20 | 9,600 | 0.819 | +0.36 | 0.67 | 0.00 | 22.6 | 30.9 |
| 22 | 9,600 | 0.832 | −0.13 | 0.91 | 0.00 | 23.9 | 37.4 |
| 24 | 9,600 | 0.600 | −3.22 | 1.88 | 0.00 | 7.9 | 45.0 |
| 26 | 9,600 | 0.547 | −4.16 | 2.32 | 0.00 | 8.7 | 45.0 |
| 28 | 9,600 | 0.448 | −5.00 | 2.72 | 0.00 | 11.2 | 38.8 |
| 30 | 9,600 | 0.321 | −5.78 | 3.04 | 0.00 | 15.7 | 31.9 |
| 32 | 9,600 | 0.312 | −6.01 | 3.36 | 0.00 | 22.6 | 31.3 |
| 34 | 9,600 | 0.109 | −6.12 | 3.40 | 0.00 | 28.5 | 18.0 |
| 36 | 9,600 | 0.093 | −6.27 | 3.45 | 0.00 | 22.3 | 20.8 |
| 38 | 9,600 | 0.101 | −6.16 | 3.45 | 0.00 | 21.6 | 26.9 |
| 40 | 9,600 | 0.129 | −5.81 | 3.38 | 0.00 | 21.8 | 33.3 |
| 42 | 9,600 | 0.145 | −4.45 | 3.58 | 0.00 | 23.1 | 40.0 |
| 44 | 9,600 | 0.279 | −2.11 | 3.26 | 0.00 | 9.2 | 45.5 |
| 46 | 9,600 | 0.303 | −0.96 | 3.52 | 0.00 | 10.2 | 45.2 |
| 48 | 9,600 | 0.340 | +0.43 | 3.70 | 0.00 | 13.1 | 38.2 |
| 50 | 9,600 | 0.371 | +2.13 | 3.78 | 0.00 | 18.0 | 30.2 |
| 52 | 9,600 | 0.287 | +3.12 | 4.10 | 0.00 | 24.9 | 29.4 |
| 54 | 9,600 | 0.418 | +5.23 | 3.79 | 0.00 | 31.5 | 14.1 |
| 56 | 9,600 | 0.603 | +5.75 | 3.78 | 0.00 | 25.4 | 16.9 |
| 58 | 9,600 | 0.617 | +5.93 | 3.81 | 0.00 | 24.7 | 23.6 |

The four rows with A q above B q at r 4–12 (green) and r 52–56 (pre-green) are where the A queue is being pre-served; the entries are pooled state, not per-decision.

## Delta 20 phase table (sweep pooled d_delay, probe pick-A, margin, pre-green share)

| p | residues | d_delay | n_gain | n_loss | pick-A | margin | pre share |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0, 20, 40 | −11,055 | 8 | 0 | 0.526 | +0.10 | 0.000 |
| 2 | 2, 22, 42 | −9,819 | 8 | 0 | 0.528 | +0.40 | 0.000 |
| 4 | 4, 24, 44 | −4,653 | 8 | 0 | 0.582 | −0.14 | 0.000 |
| 6 | 6, 26, 46 | −5,873 | 8 | 0 | 0.569 | −0.09 | 0.000 |
| 8 | 8, 28, 48 | −10,754 | 7 | 0 | 0.543 | +0.02 | 0.000 |
| 10 | 10, 30, 50 | −15,685 | 8 | 0 | 0.511 | +0.30 | 0.333 |
| 12 | 12, 32, 52 | −8,932 | 8 | 0 | 0.480 | +0.57 | 0.333 |
| 14 | 14, 34, 54 | −13,923 | 8 | 0 | 0.456 | +0.95 | 0.333 |
| 16 | 16, 36, 56 | −17,056 | 8 | 0 | 0.528 | +0.72 | 0.333 |
| 18 | 18, 38, 58 | −24,016 | 8 | 0 | 0.529 | +0.47 | 0.333 |

## Reading (by the plan's table)

**The coset lock and the pre-green share extend to L = 3, and the phase-mean gain separates by pre-green share.** Each of the 10 even phases visits exactly its three residues {p, p + 20, p + 40} (the 10 cosets partition the 30 even residues), and the probe reproduces the sweep's gd delay to 0.0000. The five phases whose coset contains one pre-green residue (10, 12, 14, 16, 18) gain 7,491 veh·s more than the other five (−15,922 against −8,431), with n_loss 0 at all 10; the sweep's across-phase range on the probed phases is 19,363 (full 20-phase 1 s lattice: 21,270, −4,653 at p 4 to −25,923 at p 19). This is the separation by pre-green share that failed at Δ 30 (M5): there L = 2 gave the five pre-green phases share 1/2 and no phase-mean margin gap; here the share is 1/3 against 0 and the phase means separate.

**The returned pick does not follow the A-preferring estimate across the pre-green residues, and the skip sits in the opposite place from Δ 30.** N4 failed: pooled over r 50–58, gd picks A in 0.459 of decisions though the mean estimate margin is +4.43. The residue table shows why: at r 50, 52, 54 the margin is already positive (+2.13, +3.12, +5.23) but pick-A is only 0.371, 0.287, 0.418 (S occupancy 3.78, 4.10, 3.79); at r 56, 58 pick-A rises to 0.603 and 0.617 (margin +5.75, +5.93, occupancy 3.78, 3.81). At Δ 30 the split was the other way (pick-A 0.605–0.614 at r 50–54, 0.27–0.31 at r 56–58). N5 held: pick-A at r 56, 58 is 0.610 against 0.359 at r 50–54, and the mean |d_delay| of p 16, 18 (20,536) is above p 10–14 (12,847). The probe logs the returned pick, not the skip flag; reading the low pick-A at r 50–54 as the `entry` skip (`can_send(A)` false while `can_send(B)` true, the only route by which `count_pick` returns B when est[A] > est[B]) is an inference from the rule's code.

**Exploratory: the margin walk across the three residues is still nearly deterministic, and the phase-mean margin now tracks the gain.** Across the 10 phases the three residue margins are almost perfectly paired: Spearman(margin at r = p, r = p + 20) = +0.976, (r = p, r = p + 40) = −0.988, (r = p + 20, r = p + 40) = −0.988. The margin is positive at the green residue r = p (+4.5 to +5.9 at r 0–12), negative at the mid-red residue r = p + 20 (−5.0 to −6.3 at r 28–42) and positive again at the pre-green residue r = p + 40 (+2.1 to +5.9 at r 50–58). Spearman between sweep pooled d_delay and the phase-mean margin is −0.612 (Δ 30: −0.150, and the pre-registered M3 threshold ≤ −0.6 failed there); with the margin at r = p +0.709, at r = p + 20 +0.636, at r = p + 40 −0.648, and with the difference margin(p + 40) − margin(p) −0.648. The correlations were computed after the verdicts and are not judged by the plan.

## Threats

- The probe uses the same 40 seeds as the gcdphase sweep and the gd30 probe; it explains the sweep means and does not replicate them on fresh seeds.
- Decision-time state (estimates, occupancy, amounts) is an association with the phase-level delay, not an intervention; a pick difference does not say which pick was right, and the skip itself is not logged (only the returned pick).
- The probe covers the 2 s lattice (10 even phases, 30 even residues); the odd phases and odd residues of the sweep's 1 s lattice at Δ 20 are not read.
- One cycle (C 60), one lost time (ℓ 0), one slot (Δ 20), 8 cells; the sweep's range is quoted on the probed even phases (19,363) and the full 20-phase value (21,270) only as context.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.
