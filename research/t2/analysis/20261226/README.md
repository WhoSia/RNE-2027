# 2026-12-26

Continues [2026-12-25](../20261225/README.md) (CTM junction in `../20261224/ctm`, runners in `../20261225/timing`). Synthetic, uncalibrated; nothing here is about real roads. Current decision pointer unchanged.

- [Look-ahead plan](lookahead/PLAN.md): does cutting blocked green by looking one decision ahead cut total delay? Rules g0, g1, the exact one-slot oracle g★, and two count-based look-aheads (gd with the downstream signal plan, gd0 with the current signal only); decision interval 10/15/20 s × lost time 0/6 s × short-link red 40/60 s; seeds 1400–1459, 28,800 runs. Run 2026-12-26: [results](lookahead/RESULTS.md).
  - K1 failed: even with look-ahead, cutting blocked green cut delay in only 0.68 of cases (exact copy 0.83, count rule 0.66, current signal only 0.53; penalty 0.24, K2 held). The count rule loses at 10 s decisions but wins in 6–8 of 8 cells at 15–20 s, including red 60 s where the penalty does not (K5 held).
- [Grid-phase plan](gridphase/PLAN.md): is the decision interval's effect the alignment of the 20/25/30 s decision grid with the short link's 60 s signal cycle (green 20 s, red 40 s)? Phases 0/5/10/15 × Δ 20/25/30 × ℓ 0/4; rules g0, g1, g★, gd; seeds 1600–1659, 46,080 runs. Run 2026-12-26: [results](gridphase/RESULTS.md).
  - L0–L3, L5, L6 held; L4 failed. The penalty's sign flips with the grid phase at 20 s and 30 s (both divide 60 s) and averages out at 25 s (across-phase range 1.5–2.4k veh·s vs 23–37k). The count look-ahead gains in 8 of 8 cells at every phase of 20 s; the exact oracle loses in 3 of 8 at phase 10, ℓ 0, and at 30 s both look-ahead rules are phase-bound too.
- [Gcd-phase plan](gcdphase/PLAN.md): is the phase locking of the decision-interval effect set by gcd(Δ, C)? Cycles 50/60/75 s × Δ 10–30 s on a 1–2 s phase lattice (136 phase points, rules g0, g1, gd at C 60, seeds 1720–1759, 108,480 runs), plus anatomy of the L4 point (C 60, Δ 20, phase 10, ℓ 0) against phase 0. Run 2026-12-26: [results](gcdphase/RESULTS.md).
  - G1–G6 held; A1 failed. The phase lock follows gcd(Δ, C) in all three cycles (dividing grids 40–64k veh·s across-phase range against 5–7k at low gcd; Spearman 0.943 at C 60 over six intervals). Phase-averaged, the penalty gains nowhere (−1.6k to +4.9k over 12 classes); gd keeps its gain (−12.2k, n_loss 0 at all 20 phases of Δ 20). At phase 10 the oracle's pre-green slot (r = 50) sees only the first 10 s of the S-green window, keeps B at a near-full S link (S occupancy 4.4) and cedes the first half of the green to B (A_h1 lower by 28 s on average); its loss over skip-only clears 0 in only 1 of 4 one_block cells on fresh seeds.

- [Precision plan](precise/PLAN.md): is the phase-10 one_block excess of the exact oracle at (C 60, Δ 20, phase 10, ℓ 0) real and how large? 200 fresh seeds (1800–1999), rules g0/g1/g★/gd on the 8 cells (6,400 runs); power at 40 and 60 seeds and compatibility with the 60-seed grid-phase and 40-seed gcd-phase samples.
- [Gd-cycle plan](gdcycle/PLAN.md): does the count look-ahead gd keep its gain and alignment at cycles C 50 and 75 s? Dividing grid (C 50 Δ 25, L 2; C 75 Δ 25, L 3) and low-gcd control (C 50 Δ 15; C 75 Δ 20) on 2 s lattices, 44 phase points, rules g0/gd, seeds 2000–2029 (21,120 runs).

Summary of what the runs so far allow us to say: [SUMMARY.md](../20261225/SUMMARY.md) (updated 2026-12-26).

Research log: Drive folder "20261226 김우준의 사유".
