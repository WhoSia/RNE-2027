# Gd-30 results — why is the count look-ahead phase-bound at Δ = 30 s? (2026-12-26)

Plan: `PLAN.md`, committed before code and run (f2287bbb); code and tests `gd30.py`, `summarize.py`, `test_gd30.py` (84a95abf). Run: 224 conditions × 40 seeds = 8,960 probe runs, seeds 1720–1759 (the gcdphase sweep seeds), about 6 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Probe: C 60 (green 20, red 40), ℓ 0, `entry`, shared lane (`fifo`), short link 5 cells, 8 demand cells, rule gd only, spy on `ctm.count_pick` at every decision point. Slots Δ 30 (15 phases 0, 2, …, 28) and Δ 25 (13 phases 0, 2, …, 24). At each decision: r = t mod 60, returned pick (after the entry skip), est[A], est[B], S occupancy, S-green flag, A and B amounts. The probe's mean delay equals the gcdphase gd delay in every condition (max |difference| 0.0000 over 224 conditions), so the sweep's pooled d_delay joins directly.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| M1 coset structure: Δ 30 residues {p, p+30}; Δ 25 residues {p + 5j mod 60} | all 15 + 13 phase cosets exact; 2 and 12 residues; every residue n > 0 | yes |
| M2 the pre-green decision favours A: at r 50–58 pick-A ≥ 0.6 and margin ≥ +2; at r 20–28 pick-A ≤ 0.3 and margin ≤ −2 | pre-green margin +6.50 (yes) but pick-A 0.480 (no); early-red margin −2.78 (yes) but pick-A 0.517 (no) | **no** |
| M3 the phase order follows the coset's A-preference: Spearman(d_delay, phase margin) ≤ −0.6; pre-green cosets ≥ 2× the others | Spearman −0.150 (no); ratio 4.16 (41.5k vs 10.0k, yes) | **no** |
| M4 the Δ 25 control self-averages: 12 residues with 2 in [50, 60); range < 12k; n_loss 0 at all phases | 13 phases, 12 residues, 2 in [50, 60); sweep range 1,813; n_loss total 0 | yes |
| M5 the pre-green share separates the phases: 1/2 vs 0 at Δ 30, 1/6 at Δ 25; phase-mean margin gap ≥ +2 | shares 0.5 vs 0 at Δ 30 and 0.167 at Δ 25 (yes); phase-mean margin pre +1.86 vs other +1.77, gap +0.09 (no) | **no** |

The plan stated M1–M5 as expectations. M1 and M4 held; M2, M3 and M5 failed.

## Delta 30 residue table (pooled 8 cells × 40 seeds)

| r | n | pick-A | margin estA − estB | S occ | S green | A q | B q |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 9,280 | 0.227 | +6.32 | 3.82 | 1.00 | 40.8 | 47.7 |
| 2 | 9,600 | 0.171 | +5.21 | 3.01 | 1.00 | 42.7 | 48.0 |
| 4 | 9,600 | 0.904 | +6.46 | 1.50 | 1.00 | 12.1 | 14.6 |
| 6 | 9,600 | 0.895 | +6.24 | 0.98 | 1.00 | 13.6 | 18.1 |
| 8 | 9,600 | 0.882 | +6.02 | 0.44 | 1.00 | 17.4 | 25.0 |
| 10 | 9,600 | 0.865 | +5.51 | 0.13 | 1.00 | 22.5 | 31.5 |
| 12 | 9,600 | 0.853 | +4.69 | 0.13 | 1.00 | 28.7 | 37.0 |
| 14 | 9,600 | 0.788 | +3.25 | 0.19 | 1.00 | 34.5 | 39.0 |
| 16 | 9,600 | 0.722 | +1.59 | 0.24 | 1.00 | 36.8 | 38.2 |
| 18 | 9,600 | 0.614 | −0.52 | 0.33 | 1.00 | 32.8 | 35.4 |
| 20 | 9,600 | 0.400 | −3.35 | 0.67 | 0.00 | 22.8 | 29.7 |
| 22 | 9,600 | 0.393 | −3.37 | 0.96 | 0.00 | 22.3 | 29.2 |
| 24 | 9,600 | 0.387 | −3.53 | 1.23 | 0.00 | 22.8 | 30.4 |
| 26 | 9,600 | 0.689 | −1.95 | 0.78 | 0.00 | 35.6 | 46.0 |
| 28 | 9,600 | 0.717 | −1.67 | 0.74 | 0.00 | 39.4 | 46.2 |
| 30 | 9,600 | 0.745 | −1.55 | 0.72 | 0.00 | 42.4 | 46.3 |
| 32 | 9,600 | 0.836 | +0.46 | 0.53 | 0.00 | 46.6 | 47.4 |
| 34 | 9,600 | 0.106 | −5.55 | 3.36 | 0.00 | 7.7 | 19.3 |
| 36 | 9,600 | 0.114 | −4.85 | 3.62 | 0.00 | 9.4 | 22.7 |
| 38 | 9,600 | 0.125 | −3.94 | 3.83 | 0.00 | 13.6 | 29.4 |
| 40 | 9,600 | 0.144 | −2.54 | 3.94 | 0.00 | 19.4 | 35.7 |
| 42 | 9,600 | 0.158 | −0.85 | 4.02 | 0.00 | 26.2 | 41.1 |
| 44 | 9,600 | 0.222 | +1.36 | 3.81 | 0.00 | 33.3 | 42.5 |
| 46 | 9,600 | 0.286 | +3.29 | 3.59 | 0.00 | 36.6 | 40.9 |
| 48 | 9,600 | 0.393 | +4.86 | 3.24 | 0.00 | 33.5 | 36.9 |
| 50 | 9,600 | 0.605 | +6.51 | 2.58 | 0.00 | 25.2 | 29.0 |
| 52 | 9,600 | 0.609 | +6.81 | 2.85 | 0.00 | 24.6 | 28.4 |
| 54 | 9,600 | 0.614 | +7.03 | 3.09 | 0.00 | 25.2 | 29.5 |
| 56 | 9,600 | 0.307 | +6.05 | 4.07 | 0.00 | 35.7 | 48.2 |
| 58 | 9,600 | 0.265 | +6.08 | 4.17 | 0.00 | 39.3 | 48.7 |

Each even residue 0–58 is visited by exactly one phase: r = p as the first residue for p ≤ 28, or r = p + 30 as the second; the pooled row is that decision's state.

## Delta 30 phase table (sweep pooled d_delay, probe pick-A and margin at each residue)

| p | residues | d_delay | n_gain | n_loss | margin r=p | margin r=p+30 | pick-A r=p | pick-A r=p+30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0, 30 | −6,281 | 5 | 0 | +6.32 | −1.55 | 0.23 | 0.75 |
| 2 | 2, 32 | −3,246 | 2 | 0 | +5.21 | +0.46 | 0.17 | 0.84 |
| 4 | 4, 34 | −7,483 | 2 | 2 | +6.46 | −5.55 | 0.90 | 0.11 |
| 6 | 6, 36 | −3,590 | 2 | 4 | +6.24 | −4.85 | 0.89 | 0.11 |
| 8 | 8, 38 | −1,045 | 1 | 0 | +6.02 | −3.94 | 0.88 | 0.12 |
| 10 | 10, 40 | +516 | 1 | 2 | +5.51 | −2.54 | 0.86 | 0.14 |
| 12 | 12, 42 | −2,393 | 3 | 0 | +4.69 | −0.85 | 0.85 | 0.16 |
| 14 | 14, 44 | −14,045 | 4 | 0 | +3.25 | +1.36 | 0.79 | 0.22 |
| 16 | 16, 46 | −23,630 | 5 | 0 | +1.59 | +3.29 | 0.72 | 0.29 |
| 18 | 18, 48 | −37,555 | 5 | 0 | −0.52 | +4.86 | 0.61 | 0.39 |
| 20 | 20, 50 | −66,048 | 7 | 0 | −3.35 | +6.51 | 0.40 | 0.60 |
| 22 | 22, 52 | −61,939 | 7 | 0 | −3.37 | +6.81 | 0.39 | 0.61 |
| 24 | 24, 54 | −55,262 | 6 | 0 | −3.53 | +7.03 | 0.39 | 0.61 |
| 26 | 26, 56 | −13,870 | 6 | 0 | −1.95 | +6.05 | 0.69 | 0.31 |
| 28 | 28, 58 | −10,559 | 5 | 0 | −1.67 | +6.08 | 0.72 | 0.27 |

## Delta 25 phase table (control)

13 phases (0, 2, …, 24); each coset has 12 residues {p + 5j mod 60} with exactly 2 in [50, 60), a pre-green share of 0.167 for every phase. Phase pooled d_delay −10,717 to −12,530 (range 1,813; n_gain 7–8, n_loss 0 at all 13 phases); phase mean est margin +0.67 to +1.05; pick-A share 0.511–0.527.

## Reading (by the plan's table)

**The coset lock is confirmed and the pooled form of the pre-green story is not.** At Δ 30 each phase visits exactly two residues, {p, p + 30}; at Δ 25 each phase visits 12 residues with the same 1/6 pre-green share. The control behaves as the coset argument says: phase means are flat (pick-A 0.511–0.527, margin +0.67 to +1.05, range 1,813) and no phase loses. The pre-registered predictions M2, M3 and M5 failed: the returned pick does not follow the estimate margin at the pre-green residue (pick-A 0.480 against the ≥ 0.6 threshold; the margin itself is +6.50 against −2.78 at early red, as predicted), the phase mean margin does not order the phase means (Spearman −0.150) and the phase-mean margin gap between the 5 pre-green cosets and the other 10 is +0.09, not ≥ +2.

**What the probe shows instead (exploratory).** The phase order is carried by the split of the count margin across the two residues of the pair, while the pair's average margin is flat across phases. Across the 15 phases of Δ 30, Spearman(d_delay, margin at r = p) = +0.761, Spearman(d_delay, margin at r = p + 30) = −0.796 and Spearman(d_delay, margin(r = p + 30) − margin(r = p)) = −0.800; the sum of the two margins is flat (Spearman −0.150). The two margins are almost complementary across phases (Spearman(margin at r = p, margin at r = p + 30) = −0.971): phases 0–16 have the estimate preferring A at r = p (+1.59 to +6.46) and B at r = p + 30 (−5.55 to +0.46), while phases 18–28 have it preferring B at r = p (−0.52 to −3.53) and A at r = p + 30 (+4.86 to +7.03). The four largest gains sit at p 20–24 (−66.0k, −61.9k, −55.3k; −37.6k at p 18), where the A-preferring estimate falls at the pre-green decision r = p + 30 = 50–54. A trace probe on 20 seeds (exploratory, not in the plan) found the A-green seconds in the S-green window do not order the phases (p 4: 452 of 600 s against d_delay −7.5k; p 20: 380 of 600 s against −66.0k; Spearman −0.16), so the share of green alone does not carry the phase effect.

**The entry skip caps the pre-green gain at r = 56–58.** At the pre-green residues the estimate margin is +6.05 to +7.03 in all five, but the returned pick is A in 0.605, 0.609, 0.614 at r = 50, 52, 54 (S occupancy 2.58, 2.85, 3.09 of 5) and falls to 0.307, 0.265 at r = 56, 58, where S occupancy is 4.07 and 4.17 of 5. With est[A] above est[B] the only way `count_pick` returns B is the `entry` skip: `can_send(A)` is false when the S link's first cell has no room and `can_send(B)` is true. This matches the gain falling from −55k to −66k at p 20–24 to −10.6k and −13.9k at p 28 and p 26. In the early-red residues r = 20–24 the margin is negative (−3.35 to −3.53) yet pick-A is 0.39–0.40, the same skip acting in the other direction with B blocked.

**Why Δ 25 (and not Δ 30) self-averages.** With L = 12 every coset carries the same share of pre-green, green and red residues (2 of 12 pre-green), so the estimate margin split has no phase-level hook: the phase means stay within 1.8k veh·s. With L = 2 the coset is a single pair and the margin split is fixed by where p falls in the cycle; the sign lock (n_gain 0–3, n_loss up to 4 in the sweep) is the phase-mean of that split.

## Threats

- The probe uses the same 40 seeds as the gcdphase sweep; it explains the sweep means and does not replicate them on fresh seeds.
- Decision-time state (estimates, occupancy, amounts) is an association with the phase-level delay, not an intervention; the spy reads the rule's own run.
- The exploratory correlations (margin split, skip, trace) were computed after the pre-registered verdicts and are not judged by the plan.
- Delta 20 (L = 3) was not probed; the comparison with its alignment-free sign rests on the gcdphase sweep only.
- One cycle (C 60), one lost time (ℓ 0), 2 s phase lattice for Δ 30 and Δ 25; 8 cells.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.
