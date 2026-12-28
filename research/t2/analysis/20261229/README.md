# 2026-12-29

Continues [2026-12-26](../20261226/README.md) (gcd-phase sweep `../20261226/gcdphase`, Δ 30 / Δ 25 residue probe `../20261226/gd30`). Synthetic, uncalibrated; nothing here is about real roads. Current decision pointer unchanged.

- [Gd-20 plan](gd20/PLAN.md): does the Δ 30 coset account extend to Δ 20 (L = 3)? Residue-level probe of `count_pick` at C 60, Δ 20 on the 2 s lattice (10 phases, coset {p, p + 20, p + 40}), 8 cells, seeds 1720–1759 (3,200 runs), joined to the gcdphase sweep means. Run 2026-12-29: [results](gd20/RESULTS.md).
  - N1, N2, N3, N5 held; N4 failed. The coset is exact (10 phases over 30 even residues, probe delay = sweep delay 0.0000 over 80 conditions); the 5 pre-green phases gain 7,491 veh·s more (−15,922 vs −8,431, n_loss 0, range 19,363); pooled pre-green pick-A 0.459 (r 50–54: 0.287–0.418 at margin +2.1 to +5.2, r 56–58: 0.603–0.617): the entry skip sits at r 50–54, the opposite of Δ 30's r 56–58.
