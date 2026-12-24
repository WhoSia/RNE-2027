# Decision phase and conditional service opportunities — executed 2026-12-24

Plan e89f0a6, implementation bae7682. 960 synthetic runs, 16 parity cases and four forecast controls pass. Fresh seeds 490–497. No change to existing experiments or their C2 failed gate. AI-assisted record.

L = nonfull, E = immediate entry cell clear, S = at least one current queued vehicle can enter within slot under known deterministic downstream schedule, holding candidate green, without future arrivals. 40 condition/rule cells, each eight matched seeds.

| contrast | residence mean lower / equal / higher | mean vehicle-seconds | upstream-only mean | blocked-green mean seconds |
|---|---:|---:|---:|---:|
| E−L | 6/17/17 | +3191.78 | +3101.32 | +15.29 |
| S−L | 16/16/8 | −2225.65 | −2090.00 | +26.55 |
| S−E | 28/4/8 | −5417.43 | −5191.32 | +11.26 |

Equal-cell means by phase offset:

| offset | E−L | S−L | S−E |
|---:|---:|---:|---:|
| 0 | 14408.64 | 0 | −14408.64 |
| 3 | 175.61 | 0 | −175.61 |
| 6 | 1957.86 | 1654.33 | −303.53 |
| 9 | 0 | −2323.58 | −2323.58 |
| 12 | −583.20 | −10459.00 | −9875.80 |

Example: bypass, two blocked links, g0: E−L spans −2351.125 to +39270.375 across offsets. Sign of relative value changes with grid phase even at fixed decision interval. S sometimes worsens residence; in 8/40 cells it exceeds L. S lowers mean residence while raising mean blocked-green seconds: another counterexample to treating blocked green as a sufficient objective. Upstream-only corroborates aggregate direction, but is not actual free-flow-adjusted delay.

Offset changes first decision time as well as relative alignment, so do not claim pure periodic phase effect; repeated seeded cells not independent, no significance claims. Empty start, one junction, known destination and calendar, deterministic cellular dynamics. S predicts only possibility of one service, not amount or optimal horizon. No realized future arrivals used. Next clock-blind forecast with no presumed downstream exits can separate current geometry from calendar access.

Hashes: runs.csv 9071aa45e1939d33ab04ba993b7d7cb8a39c3a4cc4d0ac2c72c0dcb895f2de3a; contrasts.csv 8cf7676c89a0ac35c3399ddb19c19c405b98def67c18e978cd3044fe266bd417.
