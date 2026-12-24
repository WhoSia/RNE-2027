# 2026-12-24 — P0 policy under spatial queueing: what longer links do not fix

Source: Smith, Viti, Huang & Mounce (2023), Transportation Research Part B 177, 102814, https://doi.org/10.1016/j.trb.2023.102814. Two routes, one signal, `s1 < s2`, `theta = s c / MaxQ` equal on both links, `r = s1/s2`.

Theorem 1 of the paper (theirs): a P0 equilibrium exists for `s1 < T < s2` iff `T > T*`, with `T* = (1 + r^2 - (1-r)^2/theta) / (1 + r)` in units of `s2`.

Consequences checked here (derived by Claude, not independently reviewed, no novelty claim):

1. With `u = 1 - r`, the width of the gap is `T* - s1 = u (theta - u) / (theta (2 - u))` for `0 < u < theta`. Its maximum is 0.036 of `s2` at `theta = 0.27` and 0.172 at `theta = 1`.
2. On a uniform link `c = L/v` and `MaxQ = rho_j L`, so `theta = s / (rho_j v)` has no `L`. Lengthening a link does not close the gap. Under a triangular fundamental diagram `theta <= w/(v+w)`, so the gap needs `s1/s2 > v/(v+w)`. This reads `MaxQ` as jam density times length.
3. Theorem 1 does not check `Q <= MaxQ`. Adding it, with `delta = (c2 - c1)/c1`, equilibrium fits iff `T >= (1 + delta + r^2 - (1-r)^2/theta) / (1 + delta + r)`. Verified numerically, including that link 2 adds no constraint on the sampled range.

Run: `python -m unittest discover -s research/t2/analysis/20261224 -v`

Scope: steady state, deterministic, one toy network. It is not a simulation result for the T2 engine and says nothing about real roads. The current decision pointer is unchanged.

## Separate GPT admission-predicate audit (2026-12-24)

- [Plan](admission_audit/PLAN.md) · [Results](admission_audit/RESULTS.md): 1,536 paired synthetic runs; exact instantaneous admission worsened mean residence in all 32 cells for both rules, and penalty-rank signs flipped in 14 cells.
- [Factorial plan](admission_audit/FACTOR_PLAN.md) · [Results](admission_audit/FACTOR_RESULTS.md): 768 fresh-seed runs separating tie-breaking and skip override; timing effect nonmonotone, large interaction at 15 s. Descriptive, not significance or road claims.
- Frozen Claude shared-lane experiment and current decision pointer unchanged; separate sensitivity only. [Daybook](https://docs.google.com/document/d/12Zlft7vcCkq0aODof1gdpJ8tzD1SP6llirCtJPef0Us/edit).

## Decision phase and service opportunity (separate AI-assisted follow-up)

- [Plan](service_window/PLAN.md) · [Results](service_window/RESULTS.md): 960 paired model runs. Instantaneous admission sensitivity changes sign with decision-grid phase. Forecast of service opportunity lowers equal-cell mean residence but raises mean blocked-green time; not uniformly beneficial.
- [Clock-blind plan](service_window/BLIND_PLAN.md) · [Results and vacancy theorem](service_window/BLIND_RESULTS.md): 768 further runs, 192/192 blind/legacy metric identities, 8192 exhaustive finite checks. In no-exit/no-entry parallel cell dynamics, first vacancy at distance d reaches entrance after d ticks: horizon H enables service iff d < H. Separate conditional model theorem, not a claim about real traffic. Frozen C2 gate and decision pointer unchanged.

## CTM junction (Claude, 2026-12-24)

- [ctm.py](ctm/ctm.py): cell transmission model of the same junction. The shared lane keeps vehicle order, so a front vehicle bound for a full link holds every movement behind it (FIFO diverge); optional two-lane pocket. Blocked green ("못 가는 녹색") and blocked-behind seconds are recorded. The shared-lane rules run on it; the "can send" test is fixed to first-cell room (R > 0).
- [LWR hand checks](ctm/LWR_CHECK.md): red-light shock, start-up wave, storage fill and spillback through the junction all match the CTM within 1 s.
- [Plan](ctm/PLAN.md) · [Results](ctm/RESULTS.md): 115,200 same-seed runs against the current model. The g1 − g0 sign agrees in 82 % of cells, but the "penalty helps with two blocked links at 5 s" finding mostly does not survive. The old shared-lane gate (blocked-behind ≥ 10 s) is passed at 15 s in 15 of 16 focus cells, so the C2 test can be rerun on the CTM. Current decision pointer unchanged.
- [C2 plan](ctm/C2_PLAN.md) · [C2 results](ctm/C2_RESULTS.md): shared-lane C2 rerun on the CTM, 115,200 runs, seeds 400–449. Gate passed (14 of 16). C2 not supported: I below 0 in 2 of 14 gated cells, and the penalty never beat skip-only outright in the focus set. Exploratory: outright gains only at 600–700 veh/h with heavy blocking. Current decision pointer unchanged.
- [Heavy-demand plan](ctm/HEAVY_PLAN.md) · [Results](ctm/HEAVY_RESULTS.md): 51,200 runs, seeds 500–579. The penalty's outright wins replicated (3 of 4) and grow with lost time (none at 0 s, 11 of 16 at 6 s), but it wins with the bypass too, so the gain is not about head-of-line blocking; switch counts do not explain it. C2 stays unsupported.
- [Mechanism plan](ctm/MECH_PLAN.md) · [Results](ctm/MECH_RESULTS.md): 20,480 runs, seeds 600–679, lost time charged on one direction only as the causal test. None of the planned explanations (futile switch-ins, green share, switch timing) accounts for the gain; it appears only when both directions cost lost time, so decision-grid timing is the remaining candidate.
