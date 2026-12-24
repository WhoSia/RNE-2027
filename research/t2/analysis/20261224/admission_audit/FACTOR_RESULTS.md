# Tie and skip mechanism factorial — GPT, executed 2026-12-24

Plan 598485c; source cee9812; 24 endpoint parity checks passed before batch. 768 runs; four geometries, three slots, two rules, eight fresh shared seeds, four variants. EL = exact tie only; LE = exact skip only; EE = both; LL = legacy.

Equal-weight means across four geometry cells, differences from LL, vehicle-seconds:

| Slot | rule | EL | LE | EE | interaction |
|---:|---|---:|---:|---:|---:|
| 5 | g0 | 237.47 | 429.47 | 333.25 | −333.69 |
| 5 | g1 | 642.69 | 649.69 | 62.06 | −1230.31 |
| 15 | g0 | 253.44 | 16125.91 | 20332.25 | 3952.91 |
| 15 | g1 | −64.62 | 193.38 | 9935.44 | 9806.69 |
| 60 | g0 | 41.66 | 561.06 | 561.06 | −41.66 |
| 60 | g1 | 0 | 165.72 | 165.72 | 0 |

At 15 s, g0 cost is mostly driven by exact skip; g1 has a strong interaction (both exact together much more costly than either separately). EE−LL is positive in all four geometries for both rules at 15 s, corroborated by upstream-only residence. In contrast, at 5 s EE reduced blocked seconds on average (g0 −15.75; g1 −37.66) while average residence increased. At 60 s the effect is smaller than at 15 s; the simple “longer decision interval, worse exact predicate” conjecture is not supported in these selected conditions.

This points to decision timing relative to cell dynamics/downstream phase, not merely accuracy or shared-lane interference. The two factors interact through subsequent state evolution; the reported interaction is not a decomposed causal contribution to every trajectory. A time-shifted decision grid (phase offset) and a predictive service-window comparator would distinguish timing aliasing from pure occupancy accuracy. Do not use future arrivals or realized policy outcomes as observation. No calibrated road or independent physical experiment, no significance claims. Eight seeds reused across cells.

Data hashes: factor_runs.csv 2925d9873d7af14ef83876f0e691cbd9629b503d376c14767a98e01ff09467b8; factor_contrasts.csv 7ec3dafa5feec6912ab7d72bc300b4a7b665f64aca9b23dffd8d5426392d4a46.
