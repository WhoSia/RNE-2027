# Gd-cycle results — does the count look-ahead keep its gain and its alignment at cycles C = 50 and 75 s? (2026-12-26)

Plan: `PLAN.md`, committed before code and run (ec837025); code and tests `gdcycle.py`, `summarize.py`, `test_gdcycle.py` (ed01a141). Run: 21,120 runs, seeds 2000–2029 (30 fresh), about 11.5 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, green 20 s, lost time 0, `entry` send test, 1800 s, the 8 demand cells of `SLOT_PLAN.md`. Four (cycle, Δ) classes on the full 2 s phase lattice: C 50 Δ 15 (g 5, L 10, 8 phases), C 50 Δ 25 (g 25, L 2, 13 phases), C 75 Δ 20 (g 5, L 15, 10 phases), C 75 Δ 25 (g 25, L 3, 13 phases). Rules g0 and gd (count look-ahead with the signal plan). Each point is compared with g0, paired over 30 seeds, 95 % percentile bootstrap (2,000 resamples). "Gain" (down) and "loss" (up) mean the interval is below or above 0.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| B1 the phase-averaged gain survives both cycles: phase-averaged mean < 0 at all four classes; mean of the four ≤ −5,000 | −19.8k (C 50 Δ 15), −18.9k (C 50 Δ 25), −22.3k (C 75 Δ 20), −22.1k (C 75 Δ 25); mean −20.8k | yes |
| B2 the low-gcd controls stay sign-free: n_loss 0 at every phase and range < 12k at C 50 Δ 15 and C 75 Δ 20 | C 75 Δ 20: 80 gain / 0 loss, range 5.8k; C 50 Δ 15: range 8.0k but n_loss 1–2 at 5 phases (6 of 64 cells) | **no** |
| B3a the half-cycle grid is phase-bound: C 50 Δ 25 range ≥ 20k and some phase n_gain ≤ 3 or n_loss ≥ 1 | range 56.5k; n_gain 0–8 (min 0 at p 6, p 12); n_loss up to 3 (p 4, p 6) | yes |
| B3b the third-cycle grid stays sign-free: C 75 Δ 25 n_loss 0 at every phase | n_loss 0 at all 13 phases; n_gain 6–8; range 36.5k | yes |
| B4 the dividing grid dominates its cycle's control: ratio ≥ 3 at each cycle | 56.5 / 8.0 = 7.1×; 36.5 / 5.8 = 6.3× | yes |

The plan stated B1–B4 as expectations (B3b the closest call). B1, B3a, B3b and B4 held; B2 failed on the C 50 Δ 15 part.

## Class table (gd, 30 fresh seeds)

| C | Δ | g | L | phases | range (k) | phase-avg (k) | min..max (k) | gain/loss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 15 | 5 | 10 | 8 | 8.0 | −19.8 | −23.7..−15.7 | 48/6 |
| 50 | 25 | 25 | 2 | 13 | 56.5 | −18.9 | −56.3..+0.1 | 49/8 |
| 75 | 20 | 5 | 15 | 10 | 5.8 | −22.3 | −24.9..−19.1 | 80/0 |
| 75 | 25 | 25 | 3 | 13 | 36.5 | −22.1 | −42.4..−5.9 | 96/0 |

Reference g1 on the same classes from gcdphase (seeds 1720–1759): range 7.0k, 51.4k, 4.7k, 63.8k; phase-averaged −1.2k, +4.7k, −1.6k, −1.6k.

## Phase maps (pooled mean d_delay(gd) by phase, k veh·s; n_gain / n_loss of 8 cells)

**C 50, Δ 15 (8 phases):** phase means −19.4, −22.1, −15.7, −20.1, −23.7, −18.9, −22.3, −16.1 at p 0, 2, …, 14.
n_gain [6, 6, 6, 6, 6, 6, 6, 6]; n_loss [0, 1, 0, 0, 1, 1, 1, 2].

**C 50, Δ 25 (13 phases):** phase means −14.0, −2.8, −7.5, −2.3, −0.0, +0.1, −0.6, −7.9, −15.2, −32.1, −51.8, −56.3, −54.7 at p 0, 2, …, 24.
n_gain [7, 1, 2, 0, 2, 3, 0, 2, 2, 7, 8, 8, 7]; n_loss [0, 0, 3, 3, 1, 1, 0, 0, 0, 0, 0, 0, 0].

**C 75, Δ 20 (10 phases):** phase means −19.1, −24.8, −24.9, −21.3, −23.0, −19.2, −23.6, −24.9, −20.2, −22.1 at p 0, 2, …, 18.
n_gain [8, 8, 8, 8, 8, 8, 8, 8, 8, 8]; n_loss [0] × 10.

**C 75, Δ 25 (13 phases):** phase means −13.2, −10.5, −5.9, −11.0, −14.0, −14.4, −14.6, −26.0, −32.3, −30.2, −34.0, −38.6, −42.4 at p 0, 2, …, 24.
n_gain [8, 8, 6, 7, 7, 7, 8, 7, 6, 8, 8, 8, 8]; n_loss [0] × 13.

## Reading (by the plan's table)

**The count rule's phase-averaged gain carries to both new cycles and is larger there.** At C 50 and C 75 the phase-averaged mean Δdelay(gd) is −18.9k to −22.3k veh·s (against cap −5k), where C 60 read −10.8k to −12.2k at the corresponding classes; averaged over all 44 phase points gd gains in 273 of 352 cells and loses in 14. With green fixed at 20 s the red grows from 30 to 55 s across the cycles, and the larger red gives the look-ahead more to save.

**The lock follows the grid's coset size at these cycles too.** At C 50 Δ 25 (L 2, slot = C/2, the analogue of C 60 Δ 30) the sign is phase-bound: the pooled mean runs from +0.1k at p 10 down to −56.3k at p 22 (range 56.5k), with n_gain 0–3 at p 2–12 and n_loss up to 3 at p 4 and p 6. At C 75 Δ 25 (L 3, slot = C/3, the analogue of C 60 Δ 20) the sign stays free: n_loss 0 at all 13 phases, n_gain 6–8, while the magnitude still spans 36.5k (−5.9k at p 4 to −42.4k at p 24), the same pattern as C 60 Δ 20 (n_loss 0, range 21.3k). The low-gcd control at C 75 (Δ 20, g 5, L 15) is cleanly sign-free: 80 gains, 0 losses, range 5.8k, as at C 60 Δ 25. The dividing-vs-control range ratio is 7.1× at C 50 and 6.3× at C 75 (B4).

**The strict sign-free reading fails for the C 50 low-gcd control.** At C 50 Δ 15 (g 5, L 10) the range is small (8.0k) and the phase-averaged mean is strongly negative (−19.8k), but 5 of the 8 phases have 1–2 loss cells (6 of 64 cells: n_loss 1 at p 2, 8, 10, 12 and 2 at p 14). So a small gcd does not make the interval sign-free in every cell at this cycle; it makes the phase means flat.

## Threats

- Four classes only: one dividing and one low-gcd grid per cycle on the 2 s lattice (even offsets); C 50 Δ 20 and C 75 Δ 30 are not run for gd.
- 30 seeds per condition gives wider intervals than the 40 seeds of gcdphase; cell-level n_gain and n_loss counts can miss a boundary cell.
- The plan followed the C 60 gd phase maps of gcdphase; those maps supplied the thresholds and reading. The classes are new and the seeds fresh.
- Green is fixed at 20 s, so cycle and red move together (C 50 red 30 s, C 75 red 55 s); a cycle effect cannot be separated from a red-length effect.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.
