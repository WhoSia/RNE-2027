# Precision results — is the phase-10 one_block excess of the exact oracle real, and how large? (2026-12-26)

Plan: `PLAN.md`, committed before code and run (b8c2febc); code and tests `precise.py`, `summarize.py`, `test_precise.py` (a6a2ad84). Run: 6,400 runs, seeds 1800–1999 (200 fresh), about 6 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Point: cycle C 60 s (green 20, red 40), decision interval Δ 20 s, grid phase 10 s, lost time ℓ 0, `entry` send test, shared lane (`fifo`), short link 5 cells, the 8 demand cells of `../../20261225/timing/SLOT_PLAN.md`. Rules g0 (baseline), g1 (penalty), g★ (`oracle`, exact one-slot look-ahead), gd (count look-ahead). Each rule is compared with g0, paired over 200 seeds, 95 % percentile bootstrap (2,000 resamples) per cell; the pooled interval is the independent-cell interval mean ± 1.96·√(Σ se²)/4.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| P1 the one_block excess is real: pooled one_block mean d_delay(g★) > 0 with the 95 % interval above 0 | pooled +845.5 [+462.5, +1,228.5] veh·s (se 195.4) | yes |
| P2 it is small: pooled < 2,500 and ≤ half of \|pooled gd\| | 845.5 < 2,500; gd pooled one_block −3,741.3, half 1,870.7 | yes |
| P3 40–60 seeds resolve it only part of the time: ≥ 2 of 4 cells with power < 0.5 at n = 40; P(1 of 4 at n = 40) ≥ 0.05; P(3 of 4 at n = 60) ≥ 0.05 | powers at n 40: 0.212, 0.165, 0.107, 0.414; n 60: 0.295, 0.225, 0.140, 0.570; P(1 of 4 at 40) = 0.445; P(3 of 4 at 60) = 0.068 | yes |
| P4 the two earlier samples agree with the 200-seed estimate: every one_block cell and the pooled mean within 1.96 SE | two cell comparisons exceed 1.96: 650 p 0.50 old60 − new z = +2.77; 650 p 0.75 old40 − new z = +2.01; pooled z = +1.43 (old60) and +0.24 (old40) | **no** |
| P5 gd replicates: 8 gains / 0 losses; pooled one_block ≤ −2,500; pooled two_block < 0 | gd 8 gain / 0 loss; one_block −3,741.3 [−4,121.1, −3,361.5]; two_block −29,767.1 [−31,525.0, −28,009.2] | yes |

The plan stated P1–P5 as expectations: P1–P3 and P5 held, and P4 failed on two of the eight cell comparisons.

## 200-seed contrasts (veh·s vs g0)

| scenario | vph | p | g1 | g★ | gd |
| --- | --- | --- | --- | --- | --- |
| one_block | 650 | 0.50 | +482.0 [+310.7, +674.2] | −234.7 [−405.4, −66.0] | −559.1 [−717.7, −401.6] |
| one_block | 650 | 0.75 | −2,919.0 [−3,745.5, −2,049.3] | +1,080.6 [+144.6, +2,066.8] | −6,684.6 [−7,685.0, −5,625.0] |
| one_block | 700 | 0.50 | +438.5 [+141.7, +738.3] | +371.1 [−42.8, +837.2] | −965.2 [−1,268.4, −667.0] |
| one_block | 700 | 0.75 | −4,437.5 [−5,354.3, −3,502.1] | +2,164.9 [+1,091.8, +3,233.3] | −6,756.2 [−7,796.1, −5,705.8] |
| two_block | 650 | 0.50 | +3,581.3 [+2,390.1, +4,713.6] | −19,254.8 [−22,700.8, −15,865.6] | −40,696.5 [−44,570.6, −37,021.4] |
| two_block | 650 | 0.75 | +43,914.9 [+41,759.8, +45,938.6] | −8,631.1 [−11,033.6, −6,447.0] | −13,448.3 [−16,124.1, −10,923.2] |
| two_block | 700 | 0.50 | +6,871.4 [+5,542.8, +8,124.1] | −26,427.8 [−30,350.6, −22,409.0] | −49,656.3 [−53,923.4, −45,444.5] |
| two_block | 700 | 0.75 | +53,951.0 [+51,932.7, +56,123.4] | −10,829.1 [−13,313.5, −8,425.4] | −15,267.3 [−18,181.5, −12,464.0] |

Pooled: g★ one_block +845.5 [+462.5, +1,228.5], two_block −16,285.7; gd one_block −3,741.3, two_block −29,767.1; g1 one_block −1,609.0 [−1,939.2, −1,278.8], two_block +27,079.7. Gains / losses of 8 cells: g1 2 / 6, g★ 5 / 3, gd 8 / 0. The four one_block cell outcomes of g★: one gain (650 p 0.50, −235), two losses (650 p 0.75 +1,081; 700 p 0.75 +2,165), one neutral (700 p 0.50 +371).

## The two earlier samples against the 200-seed estimate

Cell seed sd (200 seeds) and the z of each earlier estimate minus the 200-seed mean (disjoint seeds, SE of the earlier samples from their interval half-width):

| one_block cell | new 200-seed mean (sd) | old 60-seed mean | z | old 40-seed mean | z |
| --- | --- | --- | --- | --- | --- |
| 650 p 0.50 | −234.7 (1,278.4) | +383.4 | +2.77 | −377.3 | −0.71 |
| 650 p 0.75 | +1,080.6 (6,945.6) | +2,373.7 | +1.20 | +3,126.4 | +2.01 |
| 700 p 0.50 | +371.1 (3,260.7) | +399.2 | +0.07 | +206.7 | −0.28 |
| 700 p 0.75 | +2,164.9 (7,852.6) | +2,615.7 | +0.38 | +821.1 | −1.16 |
| pooled one_block | +845.5 (se 195.4) | +1,443.0 | +1.43 | +944.2 | +0.24 |

The inverse-variance weighted means over the three independent samples (60 + 40 + 200 = 300 seeds) are −176.3, 1,693.1, 360.4, 1,993.9 per cell and +971.1 pooled one_block.

## Power and the 60 / 40 divergence

From the 200-seed cell mean and sd, the normal-theory power of the loss test at n = 40 is 0.212, 0.165, 0.107, 0.414 (cells 650 p 0.50, 650 p 0.75, 700 p 0.50, 700 p 0.75) and at n = 60 is 0.295, 0.225, 0.140, 0.570. The exact Poisson-binomial law of the number of one_block cells with an interval above 0 is
- at n = 40: P(0…4) = 0.344, 0.445, 0.180, 0.029, 0.002;
- at n = 60: P(0…4) = 0.202, 0.444, 0.281, 0.068, 0.005.

The 40-seed count seen in gcdphase (1 of 4) has probability 0.445; the 60-seed count seen in grid-phase (3 of 4) has probability 0.068. Both are ordinary draws from the same small-effect law; no cell-level effect differs between the samples beyond the two z values above (2 of 8 comparisons exceed 1.96, with the pooled z at 1.43 and 0.24).

## Reading (by the plan's table)

The one_block excess of the exact oracle at phase 10 is real and small: +846 veh·s pooled (95 % interval +463 to +1,229) on 200 fresh seeds, 23 % of the count rule's pooled one_block gain on the same seeds (−3,741). Its sign is not uniform across the four one_block cells: one cell is a significant gain, two are significant losses, one is neutral. The 60-seed and 40-seed samples measured the same small effect; the 40-seed count of 1 of 4 and the 60-seed count of 3 of 4 sit at 0.445 and 0.068 in the count law predicted from the 200-seed mean and sd, and the per-cell power at 40 seeds is 0.11–0.41. The disagreement between the two earlier samples is a power boundary, not a different effect. P4 failed in detail: the 60-seed estimate at 650 p 0.50 (+383, an interval above 0) lies 2.77 SE above the 200-seed estimate (−235), and the 40-seed estimate at 650 p 0.75 lies 2.01 SE above it; the pooled means agree within 1.43 SE.

## Threats

- One point only (C 60, Δ 20, phase 10, ℓ 0); the four one_block cells are fixed, not a random sample of workloads.
- Power uses the normal approximation with the 200-seed mean and sd; the earlier decision rule is a percentile bootstrap interval, so the match is close and not exact. The earlier SEs are approximated from published interval widths.
- The three samples use disjoint seeds and the same code; a code path that differed between grid-phase and gcd-phase would not show in the seeds.
- Two of eight cell-level comparisons exceed 1.96; the plan's P4 put no multiplicity allowance on them.
- 200 seeds gives a standard error of about 1/14 of the seed sd; a real effect of a few hundred veh·s can still sit inside the interval.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.
