# Gcd-phase results — is the phase locking of the decision-interval effect set by gcd(Δ, C)? (2026-12-26)

Plan: `PLAN.md`, committed before code and run (2318067); code and tests `gcdphase.py`, `anatomy.py`, `test_gcdphase.py` (252c8c7). Run: sweep 108,480 runs and anatomy 2,560 runs, seeds 1720–1759 (40), about 70 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, green 20 s, lost time 0, cycles 50 / 60 / 75 s (red 30 / 40 / 55 s), decision interval Δ 10–30 s on a 1–2 s phase lattice (136 phase points), the 8 demand cells of `SLOT_PLAN.md`. Each rule is compared with skip-only g0, paired over 40 seeds, 95 % percentile bootstrap (2,000 resamples). "Gain" (down) and "loss" (up) mean the interval is below or above 0. g★ is the exact one-slot oracle; gd is the count look-ahead with the signal plan.

No parameter or threshold was changed after the run. The sweep ran in 17 slices of conditions on 4 processes and was assembled in condition order.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| G1 cycle-generalised divisor rule (dividing grid ≥ 3× low-gcd range at each cycle; low-gcd range < 12k) | C 60: Δ 30 46,925 and Δ 20 39,621 vs Δ 25 5,308 (8.8×, 7.5×); C 50: Δ 25 51,360 vs Δ 15 6,962 (7.4×); C 75: Δ 25 63,752 vs Δ 20 4,732 (13.5×) | yes |
| G2 gcd dose–response at C 60 (g ≥ 20 ≥ 25k; g ≤ 15 < 20k; Spearman ≥ 0.8) | g 20: 39,621; g 30: 46,925; g 10: 2,472; g 12: 8,986; g 15: 13,413; g 5: 5,308; Spearman 0.943 | yes |
| G3 the 1 s lattice at (C 60, Δ 20): range ≥ 1.5 × 23.4k; max and min off the 5 s lattice | 39,621 (1.69×); max p 9 (+18,126), min p 19 (−21,494) | yes |
| G4 phase averaging removes the penalty's gains (all 12 phase-averaged means ≥ −4k; ≥ 4 classes have a phase ≤ −12k) | phase-averaged min −1,634; 4 classes reach ≤ −12k (C 50 Δ 25 −12.7k, C 60 Δ 20 −21.5k, C 75 Δ 25 −34.5k, C 75 Δ 30 −17.2k) | yes |
| G5 gd's sign alignment-free where the penalty's is not | Δ 20: n_gain 6–8, n_loss 0 at all 20 phases; Δ 25: n_loss 0 at all 13 phases; Δ 30: n_gain 1 to 7; phase-averaged Δ 20 −12,209 | yes |
| G6 the gcd-15 exception | C 75 Δ 30 (g 15) 33,221; C 60 Δ 15 (g 15) 13,413 | yes |
| A1 replication on fresh seeds (gd 8/0; g★ interval above 0 in ≥ 2 of 4 one_block cells) | gd 8 gain / 0 loss; g★ significant loss in 1 of 4 one_block cells (650 p 0.75: +3,126 [+1,318, +4,817]; others +207, +821, −377) | **no** |
| A2 g★ cedes the first half of the S-green window | A_h1 gap gd − g★ 8.2, 40.8, 26.5, 36.8 s (mean 28.1); second-half share higher for g★ in 4 of 4 | yes |
| A3 disagreement sits at r = 50 | 1,212 of 2,424 (0.500); g★ keeps B / gd picks A 838 vs 374 (2.24×); mean S occupancy 4.43, 82 % ≥ 4 | yes |
| A4 the one-slot window undervalues A at r = 50 | gotA 3.31 against estA 8.17; gotB 5.39 against estB 4.75; gotA < estA in 4 of 4 cells; estB < estA in 4 of 4 | yes |
| A5 cutting blocked green more does not lower delay | g★ lower blocked_s 4 of 4 (e.g. 102 vs 152 s at 650 p 0.75), lower green_A 4 of 4, higher delay 4 of 4 | yes |
| A6 phase-0 control | A_h1 = A_h2 for every rule and cell at phase 0; mean one_block delay(g★) − delay(gd) 1,932 at phase 0 and 4,598 at phase 10 | yes |

Claude's expectation in the plan was that all twelve hold. G1–G6 held; A1 failed.

## Reading (by the plan's table)

**The phase lock follows gcd(Δ, C).** In all three cycles the interval that divides the cycle is locked to the signal and the low-gcd interval averages out: at C 60, Δ 30 and Δ 20 span 46.9k and 39.6k veh·s against 5.3k at Δ 25; at C 50, Δ 25 spans 51.4k against 7.0k at Δ 15; at C 75, Δ 25 spans 63.8k against 4.7k at Δ 20 (G1). Within C 60 the spread rises with g = gcd(Δ, C) across six intervals: 2.5k (g 10), 9.0k (g 12), 13.4k (g 15), 39.6k (g 20), 46.9k (g 30), with the one inversion at g 5 (5.3k, Δ 25) (Spearman 0.943, G2). The 1 s lattice at (C 60, Δ 20) spreads wider than the 5 s lattice (39.6k against 23.4k): the peak sits at p 9 (9 s into the green) and the trough at p 19 (1 s before the red onset), both off the 5 s lattice (G3). The grid-phase picture of the 60 s cycle is thus a special case of a rule that survives a change of cycle, and a 5 s lattice understated the spread.

**Phase-averaged evaluation removes the penalty's gains.** Averaged over the full phase lattice, the penalty's mean Δdelay(g1) lies between −1.6k and +4.9k veh·s at all 12 classes, well above the −4k floor (G4); the phase-0 point at Δ 20 reads −5.9k and its best phase −21.5k, and the penalty signs negative at some single phase in 5 classes. But averaged over alignments the penalty does not gain anywhere. In the same runs the count look-ahead gd keeps its gain: phase-averaged −12.2k at Δ 20, with n_loss 0 at all 20 phases of the 1 s lattice (n_gain 6–8) and at all 13 phases of Δ 25, while at Δ 30 it too is phase-bound (n_gain 1 to 7) (G5). The phase map therefore separates a controller whose sign is robust (gd) from one whose gains are alignment-specific (g1).

**gcd alone does not fix the amplitude.** At the same g 15, C 75 Δ 30 spans 33.2k while C 60 Δ 15 spans 13.4k (G6): the longer red (55 s against 40 s) enlarges the phase spread at an unchanged coset structure.

**L4 anatomy: the state, and why A1 failed on fresh seeds.** At (C 60, Δ 20, phase 10, ℓ 0) the decisions fall at r = 10 (10 s into the green), r = 30 (mid-red) and r = 50 (10 s before the green onset). The two look-ahead rules agree at most decision times; their disagreements concentrate at r = 50: 1,212 of 2,424 disagreements over the four one_block cells (0.500), and there g★ keeps B while gd picks A 2.24× more often than the reverse (838 against 374), at a mean S occupancy of 4.43 of 5 (82 % ≥ 4). The link is near full and the A queue is long (25–41 vehicles at p 0.75 against B 4–5). At those points the oracle's 20 s slot starts 10 s before the green onset, so it contains only the first 10 s of the S-green window; from a near-full S link it counts gotA = 3.31 stopline crossings against gotB = 5.39 and keeps B. The count rule adds Q × the 10 green seconds to the room and estimates estA = 8.17 against estB = 4.75, so it picks A. The trace shows the consequence: g★ gives A less of the first half of the S-green window (A_h1 51.8–154.2 s of 300 against gd 88.5–167.5; gap 8.2–40.8 s, mean 28.1) and pushes its A-green share into the second half (0.81–0.85 against 0.72–0.76 at p 0.75); it also cuts blocked green much further (102–104 s against 146–152 s at p 0.75) and gives A less green, yet its delay is higher in all four one_block cells (by 238 to 8,782 veh·s). At phase 0 a decision falls on the green onset (r = 0): the window is symmetric (A_h1 = A_h2 for every rule and cell) and the mean g★−gd gap over the one_block cells is 1,932 against 4,598 at phase 10 (A6).

But A1 failed: on the 40 fresh seeds g★'s excess over skip-only in the one_block cells clears 0 in only one cell (650 veh/h, p 0.75: +3,126 [+1,318, +4,817]; the others +207, +821 and −377), where the 60-seed gridphase run had three of four clearing 0. Pooled over all eight cells g★ still gains at this point (mean −6.5k veh·s; gridphase −7.2k), because it wins in every two_block cell (−5.5k to −23.1k). So the state signature behind the L4 failure (A2–A5) replicates, but its delay size in this workload sits at the edge of significance and is smaller than the 60-seed run showed: "the oracle loses at phase 10" holds for one one_block cell here, not for three.

## What held
- G1–G6 as above.
- Replication anchor on fresh seeds: at (C 60, Δ 20, phase 0) g1 has n_gain 5, n_loss 0, pooled −5,948 (gridphase 5, 0, −5.4k); at Δ 30 phase 0, n_gain 0, n_loss 5, +6,188 (gridphase 0, 7, +7.1k).
- A2–A6 as above.

## What failed
- A1: on fresh seeds only 1 of 4 one_block cells has g★'s interval above 0 (threshold ≥ 2).

## Exploratory (not in the plan; not judged)
- Phase map of g1 at (C 60, Δ 20), 1 s lattice (pooled mean Δdelay, k veh·s): p 0–3 −5.9 to −6.0; p 4 +3.7 rising to p 9 +18.1; p 10 +12.6 falling to p 12 +2.5, p 13 −0.3, p 14 −6.6, p 19 −21.5. The peak sits 9 s into the green and the trough 1 s before the red onset.
- Phase map of gd at the same point: −11.1 at p 0, −4.7 at p 4, −12.4 at p 9, −15.7 at p 10, −25.9 at p 19; negative at all 20 phases (range 21.3k).
- Across-phase ranges of gd at C 60: Δ 10 15.6k (phase-averaged +11.5k, gd loses at 10 s decisions), Δ 12 21.2k, Δ 15 31.4k, Δ 20 21.3k, Δ 25 1.8k, Δ 30 66.6k. At Δ 25 gd is as self-averaging as g1 (1.8k); at Δ 15 its spread (31.4k) exceeds Δ 20's, so gd's spread does not order cleanly by g.
- Phase-averaged means of g1 by class (k veh·s): C 50: Δ 15 −1.2, Δ 20 +0.3, Δ 25 +4.7; C 60: Δ 10 +2.2, Δ 12 +1.1, Δ 15 +0.8, Δ 20 −1.5, Δ 25 −1.1, Δ 30 +4.9; C 75: Δ 20 −1.6, Δ 25 −1.6, Δ 30 +2.4.
- Classes reaching a single-phase pooled mean ≤ −12k: C 50 Δ 25 (p 14, −12.7k), C 60 Δ 20 (p 19, −21.5k), C 75 Δ 25 (p 24, −34.5k), C 75 Δ 30 (p 28, −17.2k). C 60 Δ 30 stops at −11.7k (p 16). These four put their minimum in the tail of the red and their maximum in the early green (p 4, 9, 12, 6).
- Two_block cells at phase 10 keep g★'s gain: −17.4k, −10.1k, −23.1k, −5.5k (gd −36.8k, −11.6k, −52.5k, −10.0k) against g1's losses of +5.3k to +53.1k.
- Totals over the sweep: g1 251 gain and 420 loss of 1,088 cells (mean +787 veh·s); gd 382 gain and 74 loss of 536 cells (mean −11,514).

## Threats
- The plan followed a 16-seed sweep pilot (seeds 1700–1715) and a 20-seed anatomy pilot (1700–1719) on the same grid; fresh seeds guard only against noise, and thresholds sit close to the pilot values (G4's count of 4 classes is exactly on its threshold; C 60 Δ 30 misses −12k by 0.3k).
- Only ℓ 0. Green is fixed at 20 s, so cycle and red length move together (C 50 red 30 s, C 75 red 55 s); G6 is the only test that puts two cycles at the same g, and it holds one point per cycle.
- The 2 s lattice uses even offsets only; odd offsets are sampled only at C 60 Δ 20.
- The 40 seeds give wider bootstrap intervals than the 60 seeds of earlier runs; A1's failure is a cell-level significance count, not a reversal of the pooled means.
- Anatomy measures decision-time choices (A_h1, A_h2 in controller-seconds), not crossings; the link from "more A green in the first half" to lower delay is an association over four cells and one workload pair (p 0.75 carries the size), not an intervention. The disagreement statistics pair the two rules' own runs by seed and decision time; a pick difference does not say which pick was right.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

## Tables

Sweep, g1 (gd at C 60 only): range = across-phase range of the pooled mean Δdelay, phase-avg = mean over the lattice phases, phase 0 = the phase-0 pooled mean, min..max = smallest and largest phase means (k veh·s); gain/loss = cells below / above 0 summed over the class's phases (of 8 × phases).

| C | Δ | g | L | phases | range (k) | phase-avg (k) | phase 0 (k) | min..max (k) | g1 gain/loss | gd range (k) | gd phase-avg (k) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 15 | 5 | 10 | 8 | 7.0 | −1.2 | +0.0 | −5.0..+2.0 | 19/24 | | |
| 50 | 20 | 10 | 5 | 10 | 4.9 | +0.3 | −1.2 | −2.2..+2.7 | 14/44 | | |
| 50 | 25 | 25 | 2 | 13 | 51.4 | +4.7 | +6.8 | −12.7..+38.6 | 15/47 | | |
| 60 | 10 | 10 | 6 | 5 | 2.5 | +2.2 | +2.7 | +0.9..+3.3 | 2/31 | 15.6 | +11.5 |
| 60 | 12 | 12 | 5 | 6 | 9.0 | +1.1 | −2.0 | −2.0..+6.9 | 12/28 | 21.2 | −7.2 |
| 60 | 15 | 15 | 4 | 8 | 13.4 | +0.8 | +8.1 | −5.3..+8.1 | 7/29 | 31.4 | −10.8 |
| 60 | 20 | 20 | 3 | 20 | 39.6 | −1.5 | −5.9 | −21.5..+18.1 | 57/57 | 21.3 | −12.2 |
| 60 | 25 | 5 | 12 | 13 | 5.3 | −1.1 | +0.2 | −3.3..+2.0 | 26/13 | 1.8 | −11.4 |
| 60 | 30 | 30 | 2 | 15 | 46.9 | +4.9 | +6.2 | −11.7..+35.3 | 17/52 | 66.6 | −20.4 |
| 75 | 20 | 5 | 15 | 10 | 4.7 | −1.6 | +1.0 | −3.7..+1.0 | 17/11 | | |
| 75 | 25 | 25 | 3 | 13 | 63.8 | −1.6 | −4.3 | −34.5..+29.3 | 40/40 | | |
| 75 | 30 | 15 | 5 | 15 | 33.2 | +2.4 | +5.3 | −17.2..+16.0 | 25/44 | | |

Anatomy at phase 10, one_block cells (means over 40 seeds): delay, A_h1 and A_h2 (seconds with A green in the first and second half of the S-green window), second-half share h2, blocked_s, green_A, left.

| vph | p | rule | delay | A_h1 | A_h2 | h2 share | blocked_s | green_A | left |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 650 | 0.50 | g0 | 10,857 | 156.8 | 166.8 | 0.515 | 72 | 916 | 626 |
| 650 | 0.50 | oracle | 10,480 | 154.2 | 177.2 | 0.535 | 62 | 891 | 625 |
| 650 | 0.50 | gd | 10,242 | 162.5 | 176.5 | 0.521 | 68 | 906 | 626 |
| 650 | 0.75 | g0 | 39,997 | 65.0 | 267.2 | 0.804 | 186 | 809 | 592 |
| 650 | 0.75 | oracle | 43,124 | 62.8 | 274.0 | 0.814 | 102 | 707 | 590 |
| 650 | 0.75 | gd | 35,339 | 103.5 | 265.5 | 0.720 | 152 | 785 | 600 |
| 700 | 0.50 | g0 | 15,565 | 154.8 | 179.5 | 0.537 | 99 | 922 | 676 |
| 700 | 0.50 | oracle | 15,772 | 141.0 | 209.0 | 0.597 | 73 | 887 | 676 |
| 700 | 0.50 | gd | 14,184 | 167.5 | 197.0 | 0.540 | 96 | 925 | 677 |
| 700 | 0.75 | g0 | 68,848 | 42.2 | 279.0 | 0.869 | 188 | 787 | 614 |
| 700 | 0.75 | oracle | 69,669 | 51.8 | 285.5 | 0.847 | 104 | 698 | 614 |
| 700 | 0.75 | gd | 60,887 | 88.5 | 279.8 | 0.760 | 146 | 765 | 625 |

Paired d_delay against g0 (veh·s, 95 % bootstrap interval):

| phase | vph | p | g1 | oracle | gd |
| --- | --- | --- | --- | --- | --- |
| 10 | 650 | 0.50 | +262 [+15, +561] | −377 [−699, +1] | −615 [−920, −326] |
| 10 | 650 | 0.75 | −1,466 [−3,448, +515] | +3,126 [+1,318, +4,817] | −4,658 [−6,643, −2,611] |
| 10 | 700 | 0.50 | +442 [−99, +887] | +207 [−727, +1,352] | −1,381 [−2,249, −707] |
| 10 | 700 | 0.75 | −6,430 [−8,372, −4,474] | +821 [−1,085, +2,918] | −7,961 [−9,935, −6,054] |
| 0 | 650 | 0.50 | −4,676 [−7,478, −2,403] | −6,450 [−9,922, −3,637] | −5,839 [−9,044, −3,169] |
| 0 | 650 | 0.75 | +17 [−1,641, +1,700] | −6,729 [−10,028, −3,483] | −9,735 [−13,217, −6,336] |
| 0 | 700 | 0.50 | −5,383 [−7,580, −3,148] | −10,262 [−13,150, −7,418] | −10,800 [−14,390, −7,361] |
| 0 | 700 | 0.75 | −1,272 [−2,822, +97] | −8,585 [−12,026, −5,372] | −13,377 [−17,871, −9,330] |

Decision disagreements at phase 10, one_block cells (sums over 40 seeds; BA = g★ keeps B, gd picks A; AB = the reverse; means over the BA decisions):

| vph | p | decisions | disagreements | at r 50 | BA | AB | BA S occ | BA ≥ 4 | gotA | estA | gotB | estB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 650 | 0.50 | 3,600 | 719 | 274 | 155 | 119 | 3.95 | 0.68 | 3.58 | 8.31 | 6.62 | 4.68 |
| 650 | 0.75 | 3,600 | 396 | 279 | 223 | 56 | 4.65 | 0.91 | 3.00 | 7.62 | 4.11 | 4.30 |
| 700 | 0.50 | 3,600 | 893 | 368 | 241 | 127 | 4.27 | 0.74 | 3.70 | 8.78 | 6.56 | 5.26 |
| 700 | 0.75 | 3,600 | 416 | 291 | 219 | 72 | 4.71 | 0.93 | 3.00 | 7.95 | 4.55 | 4.71 |
