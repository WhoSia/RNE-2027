# Is the decision interval's effect the alignment of the decision grid with the short link's signal? — plan fixed before running (2026-12-26)

Status: PROPOSED, not yet run and with no code written for it, following `../../20261225/timing/SLOT_RESULTS.md` (10e4bfa) and `../lookahead/RESULTS.md` (4206fe9); synthetic and uncalibrated, with derivation and plan by Claude.

## Where this comes from
The decision-interval test (`SLOT_PLAN.md`) left two things open. The penalty g1 gained delay in 6 and 8 of 8 cells at 20 s decisions, then lost in 2, 2 of 8 at 25 s and in 8, 6 of 8 at 30 s (`SLOT_RESULTS.md`, ℓ 0, 4). J3 failed: the gain is not monotone in Δ and g0's gap to the one-slot oracle fell at 18–20 s. The same result noted an untested candidate: the 20 s peak equals the short link's 20 s green, and with decision phase 0 the decisions fall on the link's signal changes. `SUMMARY.md` still lists the decision interval as the strongest single factor (S8) and the 25–30 s loss as an unexplained reversal (N9).

The look-ahead test (`../lookahead/RESULTS.md`) was run only at decision phase 0. It added a count look-ahead (gd) and found it wins at 15–20 s including the 60 s red (K5), but fails at 10 s (K3). The exact one-slot oracle g★ wins in 114 of 128 combinations in `SLOT_RESULTS.md`. Whether that lead survives a different grid alignment has not been tested.

## Derivation: a decision grid on a periodic signal
The short link's exit is a periodic signal: period C = 60 s, green 20 s (t mod 60 < 20), red 40 s. Its state changes at t ≡ 0 and t ≡ 20 (mod 60).

A rule decides every Δ s at t = p, p + Δ, p + 2Δ, … (grid phase p). Modulo C:
- **Δ = 20 s** (60 = 3·20) and **Δ = 30 s** (60 = 2·30) divide C. The grid returns to the same positions in the signal cycle every cycle: three residues p, p+20, p+40 for 20 s, two residues p, p+30 for 30 s. Each phase is one fixed alignment.
- **Δ = 25 s** (gcd(25, 60) = 5) does not divide C. p, p+25, p+50, p+15, … visits all twelve multiples of 5 mod 60 in twelve decisions (300 s = five cycles). Every run samples every alignment, whatever p is.

At the phase-0 grid of the earlier tests, 20 s decisions fall at 0 (green onset), 20 (red onset) and 40 (mid-red); 30 s decisions at 0 (green onset) and 30 (mid-red); 25 s decisions walk through all alignments.

The penalty g1 counts the short link's occupancy four times, so it prefers B whenever S is near full. Whether that is right depends on where the decision falls in S's green: skipping A just before the red costs little green; skipping A 5 s after the green turns on throws away 15 s of usable green. If that is what sets the sign, then for a grid that divides C the sign must depend on the phase, and for a grid that does not divide C the effects must average out across alignments. Then the SLOT sequence at phase 0 (peak at 20 s, loss at 25–30 s) is not a property of Δ alone: 20 s is where the phase-0 grid happens to sit in a good position, 25 s is diluted by self-averaging, and 30 s is where the phase-0 grid sits badly.

The same question applies to the look-ahead rules: g★ and gd have been measured only at phase 0. If their gain is a property of looking ahead, it should appear at every alignment at 20 s. If it also follows the phase (as g1 does), it is bound by the same signal geometry.

## Run
Fixed: shared lane (`fifo`), short link 5 cells, short-link green 20 s, red 40 s, `entry` send test, horizon 1800 s, same 8 demand cells as `SLOT_PLAN.md` (`one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75).

Varied: decision interval Δ = 20, 25, 30 s × grid phase p = 0, 5, 10, 15 s × lost time ℓ = 0, 4 s (24 points). Phase values are the same four at every Δ: 0, 5, 10, 15 s.

Rules: g0 (skip-only), g1 (occupancy penalty), g★ (one-slot oracle in an exact copy, code name `oracle`), gd (count look-ahead with the signal plan, from `../lookahead/PLAN.md`).

Seeds 1600–1659 (60, new).

24 points × 8 cells × 4 rules × 60 seeds = 46,080 runs. That is roughly 24 minutes on 4 processes, an estimate from the 2026-12-25 and 2026-12-26 runs.

## Measures
For each rule r against g0, paired over seeds, 95 % percentile bootstrap (2,000 resamples), as before:
- Δdelay(r) = delay(r) − delay(g0); n_gain(r) = cells (of 8) whose interval is below 0; n_loss(r) = cells whose interval is above 0.
- pooled mean Δdelay(r) of a point = mean of Δdelay over its 8 cells (veh·s).
- across-phase range of a point class = max over the four phases of the pooled mean, minus the min over the four phases (at fixed Δ and ℓ).

## Hypotheses (fixed now)
- **L0 replication anchor.** At phase 0: n_gain(g1) ≥ 4 at (Δ 20, ℓ 0) and ≥ 6 at (Δ 20, ℓ 4).
- **L1 phase flips the penalty's sign at 20 s.** At Δ = 20, for each ℓ: at least one phase has n_gain(g1) ≥ 4 and at least one phase has n_loss(g1) ≥ 4.
- **L2 phase flips the penalty's sign at 30 s.** At Δ = 30, for each ℓ: at least one phase has n_gain(g1) ≥ 4 and at least one phase has n_loss(g1) ≥ 4.
- **L3 25 s averages out over alignments.** At each ℓ, the across-phase range of the pooled mean Δdelay(g1) is smaller at Δ = 25 than at Δ = 20 and smaller than at Δ = 30.
- **L4 the oracle's gain survives every phase at 20 s.** At Δ = 20, at all 8 (phase, ℓ) points: n_gain(g★) ≥ 4 and n_loss(g★) ≤ 2.
- **L5 at 30 s the oracle too becomes phase-bound.** At Δ = 30: some phase with one ℓ has n_gain(g★) ≤ 2, and some phase has n_gain(g★) ≥ 6.
- **L6 the count rule follows the oracle's sign across the phase map.** At ≥ 22 of the 24 points, the pooled mean Δdelay(gd) and the pooled mean Δdelay(g★) have the same sign (both below 0 or both above 0).

Claude's expectation, written now: L0, L1, L2, L3, L5 and L6 hold; L4 is uncertain, because the oracle may lose at the phase where the penalty gains. The exploratory numbers that suggested this plan (20 seeds, 1500–1519, not committed) are not used for the verdicts.

## Reading
| outcome | reading within this model |
| --- | --- |
| L1–L3 hold | the sign of the penalty's gain is set by where the decision grid sits in the short link's signal cycle, not by Δ alone; the SLOT 20 s peak and 25–30 s loss are a phase-0 grid dividing the 60 s cycle, and 25 s averages over alignments |
| L1 or L2 fail | the phase does not flip the penalty's sign; the 20 s peak and 30 s collapse are properties of Δ |
| L4 holds | the look-ahead's lead is not a grid-phase artefact at 20 s |
| L4 fails | even the exact oracle's gain depends on grid alignment |
| L5 holds | the look-ahead's lead also thins out at 30 s, at the phases where the grid sits badly |
| L6 holds | the count rule inherits the oracle's alignment pattern |
| L3 fails | 25 s is not self-averaging; some other property of Δ sets the sign |

## Tests before running
1. With no new rule and phase 0, `ctm.simulate` reproduces `../../20261225/timing/fingerprint_before.txt`.
2. At Δ = 20, 25 and 30 and each phase p, every switch in a trace happens at a decision time t > 0 with (t − p) mod Δ = 0, and the first decision of phase p ≠ 0 is at t = p.
3. At Δ = 25, the decision times of any phase p visit all twelve multiples of 5 mod 60 within 300 s; at Δ = 20 and Δ = 30 they visit 3 and 2 residues mod 60 only.
4. The condition list has 24 points × 8 cells = 192 conditions and 46,080 runs with 4 rules; seeds 1600–1659 overlap no earlier range.
5. Re-running SLOT's (Δ 20, ℓ 0, phase 0) point of one cell on seeds 1300–1359 gives the same d_delay as `slot_contrasts.csv` (within its rounding, 0.001).
6. Each of the four rules runs a short phase-5 condition and conserves vehicles.

## Threats
- The plan was written after seeing a 20-seed exploration (seeds 1500–1519) on the same grid; fresh seeds 1600–1659 guard only against noise, and the thresholds are set close to the exploratory pattern.
- Phase is a 5 s lattice (0, 5, 10, 15); other phases between them are not tested.
- n_gain and n_loss are coarse (0–8); one green/red setting, one link length, one decision phase sign.
- The pooled mean over cells mixes scenarios and demands; the range L3 is computed from eight-cell means.
- L6 compares signs of means, not the effect sizes.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
