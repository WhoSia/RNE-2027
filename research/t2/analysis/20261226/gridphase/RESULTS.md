# Grid-phase results — is the decision interval's effect the alignment of the decision grid with the short link's signal? (2026-12-26)

Plan: `PLAN.md`, committed before code and run (f5549f9); code and tests `gridphase.py`, `test_gridphase.py` (70b17aa). Run: 46,080 runs, seeds 1600–1659, about 25 minutes on 4 processes. Synthetic, uncalibrated; code, run and reading by Claude, not independently reproduced.

Shared lane (`fifo`), short link 5 cells, short-link green 20 s, red 40 s (60 s cycle), decision phase 0/5/10/15, decision interval Δ 20/25/30 s, lost time ℓ 0/4 s. Each rule is compared with skip-only g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). "Gain" (down) and "loss" (up) mean the interval is below or above 0. g★ is the exact one-slot oracle; gd is the count look-ahead with the signal plan.

No parameter or threshold was changed after the run. The run was done in seven slices of conditions on 4 processes and assembled in condition order.

## Verdicts

| hypothesis | result | held? |
| --- | --- | --- |
| L0 replication: n_gain(g1) ≥ 4 at (20, 0, ℓ 0), ≥ 6 at (20, 0, ℓ 4) | 5 and 8 | yes |
| L1 phase flips g1's sign at 20 s (at each ℓ, some phase n_gain ≥ 4 and some phase n_loss ≥ 4) | ℓ 0: n_gain 5, 0, 2, 4 and n_loss 0, 8, 5, 1; ℓ 4: n_gain 8, 1, 2, 7 and n_loss 0, 6, 4, 0 (phases 0, 5, 10, 15) | yes |
| L2 phase flips g1's sign at 30 s | ℓ 0: n_gain 0, 0, 0, 6 and n_loss 7, 8, 0, 0; ℓ 4: n_gain 0, 0, 6, 6 and n_loss 7, 8, 1, 0 | yes |
| L3 across-phase range of mean Δdelay(g1) is smaller at 25 s than at 20 s and at 30 s | ℓ 0: 2.4k vs 23.4k and 34.7k veh·s; ℓ 4: 1.5k vs 36.8k and 26.2k | yes |
| L4 at Δ 20, at all 8 (phase, ℓ) points: n_gain(g★) ≥ 4 and n_loss(g★) ≤ 2 | 7 of 8 points yes; at (phase 10, ℓ 0) 4 gain, 3 loss | no |
| L5 at Δ 30: some point n_gain(g★) ≤ 2 and some point ≥ 6 | n_gain 5, 8, 2, 3, 0, 3, 7, 8 (phases 0, 5, 10, 15 × ℓ 0, 4) | yes |
| L6 gd and g★ have the same sign of pooled mean Δdelay at ≥ 22 of 24 points | 24 of 24 | yes |

Claude's expectation in the plan was L0, L1, L2, L3, L5, L6 hold and L4 uncertain. L4 failed.

## Reading (by the plan's table)
**The sign of the penalty's gain is set by where the decision grid sits in the short link's signal cycle, not by Δ alone.** At 20 s and 30 s decisions — both divide the 60 s cycle, so every decision falls at one of a fixed few positions in the 60 s cycle — the penalty gains in one phase and loses in another, at both lost times (L1, L2). At 25 s, which visits all twelve 5 s alignments in twelve decisions, the outcome is the same small effect at every phase: the across-phase range is 2.4k and 1.5k veh·s against 23–37k at 20 s and 26–35k at 30 s (L3). So the SLOT sequence at phase 0 (gain 6 and 8 of 8 at 20 s, loss at 25–30 s) is what a phase-0 grid does when it divides the cycle: the 20 s peak is the phase where that grid sits well; 25 s averages over alignments; 30 s at phase 0 sits badly. "The decision interval is the strongest factor" (S8) and "the gain ends at 25–30 s" (N9) are both qualified by the alignment.

**The look-ahead's lead is only partly alignment-free.** gd wins in 8 of 8 cells at every phase of 20 s (all 8 points, 0 losses), yet the exact oracle loses in 3 of 8 cells at phase 10 with no lost time, so L4 failed. At 30 s the look-ahead is phase-bound like the penalty: g★ gains in 0 of 8 cells at (phase 10, ℓ 0) and 2–3 of 8 at phase 5, but 7–8 of 8 at phase 15 (L5). Over the whole 24-point map, g★ gains in 150 of 192 cells (17 losses), gd in 159 (6 losses) and g1 in 56 (79 losses). gd and g★ share the sign of the pooled mean at every point (L6).

## What held
- L0 replicated SLOT on fresh seeds: phase 0 at 20 s gave 5 and 8 of 8 gains for g1 (SLOT: 6 and 8), 0 and 0 at 30 s (SLOT: 0 and 0), and g★ gained in 8, 8 of 8 at 20 s (SLOT: 8, 8).
- L1–L3 as above. Phase 15 gains for g1 at 20 s (4 and 7 of 8) and at 30 s (6 and 6 of 8); phase 5 loses at 20 s (8 and 6 of 8 losses) and at 30 s (8 and 8).
- L5, L6 as above.

## What failed
- L4: the exact oracle is not alignment-robust at 20 s. Its 8 points at 20 s: gain/loss 8/0, 8/0, 6/2, 6/1, 4/3, 7/0, 7/0, 7/0 (phase 0, 5, 10, 15 × ℓ 0, 4). The failure is one point, (phase 10, ℓ 0), with 3 losing cells; the threshold of 2 losses was fixed before the run.

## Exploratory (not in the plan; not judged)
- **By phase, pooled over the three intervals and both lost times (48 cells each).** g1: phase 0 mean Δdelay +0.1k veh·s (17 down, 18 up), phase 5 +8.9k (5, 37), phase 10 +4.9k (11, 18), phase 15 −8.4k (23, 6). g★: −10.0k, −5.9k, −6.0k, −22.8k (losses 0, 7, 10, 0). gd: −11.1k, −8.2k, −9.5k, −17.5k (losses 0, 3, 3, 0). Phase 15 is the best phase for all three rules; phase 5 is the worst for the penalty.
- **Direction at 20 s.** g1 gains at phase 0 (decisions at the green onset 0, the red onset 20 and mid-red 40) and at phase 15 (15, 35, 55: 5 s before the red onset and 5 s before the green onset), and loses at phase 5 and 10, where a decision falls 5 or 10 s after the green turns on (mean +6.3k and +12.5k at ℓ 0). That matches the derivation's expectation that skipping A is expensive soon after a green starts.
- **gd at 20 s** has 8 of 8 gains at every phase and both lost times, mean −4.5k to −24.3k veh·s; g★ at phase 15 reaches −23k at 20 s and −38 to −40k at 30 s (gd −17 to −24k there).
- **Self-averaging at 25 s is not special to the penalty.** Across-phase ranges at 25 s are 0.9k and 0.7k veh·s for g★, 0.7k and 1.0k for gd.
- gd's pooled mean Δdelay is negative at 23 of 24 points; the exception is (30, 10, ℓ 0) at +0.8k, where g★ is +1.0k with 0 gains and 5 losses and g1 is 0 gains, 0 losses.

## Threats
- The plan followed a 20-seed exploration on the same grid; fresh seeds guard only against noise.
- Phase is a 5 s lattice (0, 5, 10, 15); values between them are not tested. L3's range uses eight-cell means of d_delay.
- n_gain and n_loss are coarse (0–8). L6 compares signs of means only.
- The derivation is verbal: the test shows that the phase changes the sign; it does not identify the state-level event behind phase 15 or 10. No planned measure separates the alignment reading from another cycle-position effect.
- One green/red setting, one link length, one decision-phase sign convention. One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Nothing here is about real roads.

## Table
Each cell: cells of 8 with delay down / up against g0, and the pooled mean Δdelay over the 8 cells (k veh·s).

| Δ | phase | ℓ | g1 down/up (mean) | g★ down/up (mean) | gd down/up (mean) |
| --- | --- | --- | --- | --- | --- |
| 20 | 0 | 0 | 5/0 (−5.4) | 8/0 (−9.8) | 8/0 (−12.0) |
| 20 | 0 | 4 | 8/0 (−7.6) | 8/0 (−12.4) | 8/0 (−12.6) |
| 20 | 5 | 0 | 0/8 (+6.3) | 6/2 (−2.7) | 8/0 (−4.5) |
| 20 | 5 | 4 | 1/6 (+4.9) | 6/1 (−3.4) | 8/0 (−10.1) |
| 20 | 10 | 0 | 2/5 (+12.5) | 4/3 (−7.2) | 8/0 (−16.3) |
| 20 | 10 | 4 | 2/4 (+16.4) | 7/0 (−7.3) | 8/0 (−16.5) |
| 20 | 15 | 0 | 4/1 (−10.9) | 7/0 (−14.6) | 8/0 (−14.8) |
| 20 | 15 | 4 | 7/0 (−20.3) | 7/0 (−23.1) | 8/0 (−24.3) |
| 25 | 0 | 0 | 1/2 (+0.6) | 8/0 (−9.8) | 8/0 (−11.8) |
| 25 | 0 | 4 | 3/2 (+1.4) | 8/0 (−11.4) | 8/0 (−13.7) |
| 25 | 5 | 0 | 1/4 (+1.9) | 7/0 (−9.2) | 7/0 (−11.2) |
| 25 | 5 | 4 | 3/3 (+2.6) | 7/0 (−11.0) | 8/0 (−14.2) |
| 25 | 10 | 0 | 0/4 (+3.1) | 8/0 (−8.8) | 8/0 (−11.1) |
| 25 | 10 | 4 | 1/4 (+2.8) | 8/0 (−10.7) | 8/0 (−13.2) |
| 25 | 15 | 0 | 0/3 (+2.4) | 7/0 (−9.6) | 7/0 (−11.2) |
| 25 | 15 | 4 | 0/2 (+1.8) | 8/0 (−11.4) | 8/0 (−14.0) |
| 30 | 0 | 0 | 0/7 (+7.1) | 5/0 (−7.6) | 5/0 (−7.7) |
| 30 | 0 | 4 | 0/7 (+4.4) | 8/0 (−9.0) | 8/0 (−9.1) |
| 30 | 5 | 0 | 0/8 (+23.5) | 2/1 (−6.1) | 1/2 (−5.3) |
| 30 | 5 | 4 | 0/8 (+14.1) | 3/3 (−2.8) | 3/1 (−4.0) |
| 30 | 10 | 0 | 0/0 (−0.0) | 0/5 (+1.0) | 1/2 (+0.8) |
| 30 | 10 | 4 | 6/1 (−5.5) | 3/2 (−3.1) | 4/1 (−0.4) |
| 30 | 15 | 0 | 6/0 (−11.2) | 7/0 (−38.2) | 4/0 (−17.2) |
| 30 | 15 | 4 | 6/0 (−12.1) | 8/0 (−39.8) | 7/0 (−23.8) |

g1: delay down 56/192, up 79; mean Δdelay +1.4k veh·s
g★: delay down 150/192, up 17; mean Δdelay −11.2k veh·s
gd: delay down 159/192, up 6; mean Δdelay −11.6k veh·s
