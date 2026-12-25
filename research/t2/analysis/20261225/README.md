# 2026-12-25 — continuing the CTM shared-lane work

Continues [2026-12-24](../20261224/README.md) (CTM junction in `../20261224/ctm`). Synthetic, uncalibrated; nothing here is about real roads. Current decision pointer unchanged.

Summary of what these runs allow and do not allow us to say: [SUMMARY.md](SUMMARY.md).

- [Timing plan](timing/PLAN.md): is the occupancy penalty's gain under heavy demand a product of how the 15 s decision grid lines up with the 60 s downstream cycle? Decision-grid phase and downstream cycle length are varied. Run 2026-12-25 (38,400 runs, seeds 700–759): [results](timing/RESULTS.md).
  - Only T0 held (gain reappears: fifo 6/8, bypass 8/8). T1 (sign flips with phase) 2/8, T2 (lock cycles favour the penalty) reversed, T3 failed (13/80 cell-settings below 0 at lost 0 in fifo).
  - Reading: the gain at 6 s lost time is not a decision-grid/cycle lock; it survives phase changes and 45/50 s/irregular cycles, is weaker at 70 s and disappears at 90 s. Without lost time the effect is small and its sign moves with timing. Cause still open.
- [Green and red plan](timing/REDGREEN_PLAN.md): why the gain vanishes at the 90 s cycle; green 20/25/30 s × red 40/50/60 s, seeds 800–859, 17,280 runs. Run 2026-12-25: [results](timing/REDGREEN_RESULTS.md).
  - U0 and U1 held, U2 failed (fifo): a long red on the short link removes the gain (red 40 s: 4–6/8 cells; red 60 s: 1/8 at every green); green length does not. The 90 s exception is a red-length effect. Green share moves with red (threat). With bypass, one_block keeps the gain everywhere and two_block loses it when either length grows (exploratory).
- [Long-red mechanism plan](timing/REDMECH_PLAN.md): what g0 and g1 do differently at short-link red 40/50/60 s (disagreement at decision points, time the short link is full, return timing, blocked green); seeds 900–959, 5,760 runs. Run 2026-12-25: [results](timing/REDMECH_RESULTS.md).
  - Only V0 held (fifo: gain at red 40 in 6/8, at red 60 in 0/8). V1 (rules agree more), V2 (return timing) and V3 (blocked green) failed: cause still open.
  - Exploratory: at red 60 g1 still cut blocked green in 6/8 fifo cells but delay in none; and g1 switched back into A during S red more than g0 in all 8.
- [Hold plan](timing/HOLD_PLAN.md): does g1 get its gain back at red 60 s if it may not switch into A while the short link is red? Rules g0, g1 and hold variants g0h, g1h; seeds 1000–1059, 11,520 runs. Run 2026-12-25: [results](timing/HOLD_RESULTS.md).
  - W0 held, W1 and W2 failed (fifo): stopping switch-ins to A during S red made g1 worse at red 60 s in 8/8 cells. Those switch-ins are not the cause; the long-red exception stays unexplained after four tries.
- [Deductive boundary plan](timing/DEDUCE_PLAN.md): the red length where the gain ends, derived from the model (entrance-blocked time R − L, downstream saturation, decisions per red) and tested by moving short-link length, decision interval and demand; seeds 1100–1159, 60,480 runs. Run 2026-12-25: [results](timing/DEDUCE_RESULTS.md).
  - Only 12 of 72 (cell, length, decision interval) combinations have a gain to put a boundary on, so no derived law can be said to place it. The gain lives in a narrow region: 5–15 cells and 15 s decisions; at 10 s decisions or 25 cells the penalty loses almost everywhere.
- [Lost-time ratio plan](timing/RATIO_PLAN.md): is the gain set by ℓ/Δ, the share of each decision interval lost to a switch (switching-budget derivation s* = (1 − Λ/Q)Δ/ℓ), or by Δ − ℓ, ℓ or Δ alone? 17 (ℓ, Δ) points, seeds 1200–1259, 16,320 runs. Run 2026-12-25: [results](timing/RATIO_RESULTS.md).
  - None of the four laws held; the switching-budget derivation is contradicted (largest gain where both rules switch far above s*). The decision interval dominates: 10 s almost no gain, 20 s gain in 6–8 of 8 cells at every lost time including 0; at 15 s the gain grows with lost time.
- [Decision-interval plan](timing/SLOT_PLAN.md): why the decision interval decides the gain. Derivation: a committed A slot loses the green after the short link blocks, b = max(0, Δ − ℓ_sw − r/(pQ)); measured with a one-slot oracle that runs the slot forward with each pick. Δ 10–30 s × ℓ 0, 4; rules g0, g1, oracle-led g★; seeds 1300–1359, 23,040 runs. Run 2026-12-25: [results](timing/SLOT_RESULTS.md).
  - J0, J1, J2, J4 held; J3 failed. The penalty's wins fit the one-slot comparison (all 42 gains), but 16 of 45 losses do too, and the gain peaks at 20 s and turns to loss at 25–30 s. Exploratory: the oracle-led g★ beat skip-only in 114 of 128 combinations, at every interval tried, cutting blocked green and delay together.

Research log: Drive folder "20261225 김우준의 사유".
