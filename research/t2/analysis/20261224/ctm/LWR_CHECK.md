# LWR hand calculations for the CTM junction (2026-12-24)

Derivations by Claude. Checked by `test_lwr.py` (5 tests, all pass). Not independently reviewed.

## Units
One cell = the distance covered in 1 s at free-flow speed. Jam density k_j = 1 veh/cell, capacity Q = 0.5 veh/s, critical density k_c = Q/v = 0.5. Triangle: q(k) = min(k, 1 − k) for 0 ≤ k ≤ 1, so v = w = 1 cell/s. A shock between upstream state (k1, q1) and downstream state (k2, q2) moves at u = (q2 − q1)/(k2 − k1) (negative = upstream).

Because v = w = 1 and dt = 1 s, both CFL numbers are 1 and the CTM has no numerical spread for the waves of speed ±1. Shocks of other speeds spread over about one cell.

## 1. Red light on a link in steady free flow
State upstream: k1 = q, flow q. State behind the stopline: jam, k2 = 1, flow 0. u = (0 − q)/(1 − q).
For q = 0.25: u = −1/3 cell/s. The jam tail is t/3 cells from the exit at time t and reaches the entrance of a 20-cell link at 20 · 3 = 60 s.

| quantity | predicted | CTM |
| --- | --- | --- |
| jammed cells at 15, 30, 45 s | 5, 10, 15 | 5, 10, 15 |
| entrance blocked | 60 s | 60 s |

## 2. Start-up (discharge) wave
Jammed link, exit opens at t = 0. Upstream state jam (1, 0), downstream state capacity (0.5, 0.5): u = (0.5 − 0)/(0.5 − 1) = −1 cell/s. The cell j places upstream of the exit starts to move at t = j; outflow is Q from the first second.

| j | predicted first move | CTM |
| --- | --- | --- |
| 0, 5, 10, 19 | 0, 5, 10, 19 s | 0, 5, 10, 19 s |

This is the same fact as the vacancy-horizon identity in `../service_window/BLIND_RESULTS.md` (a vacancy d cells away reaches the entrance after d ticks), here derived as a wave of speed w = 1.

## 3. Storage fill
Empty link of L cells, inflow q, exit closed. All inflow is stored, so the entrance blocks when q·t = L·k_j, at t = L/q. Front reaches the exit at L/v, then the shock of §1 takes L(1 − q)/q; the sum is L/q, the same answer.

| q, L | predicted | CTM |
| --- | --- | --- |
| 0.25, 20 | 80 s | 80 s |
| 0.5, 10 | 20 s | 20 s |
| 0.125, 5 | 40 s | 40 s |

## 4. Spillback through the junction (the "못 가는 녹색" chain)
Approach A, 20 cells, constant inflow 0.25 veh/s, half bound for S (5 cells, exit never opens), half for T (always open). A always green.

1. The front reaches the stopline after 20 s. S then receives 0.125 veh/s and is full at 20 + 5/0.125 = 60 s.
2. Shared lane (FIFO): from 60 s the front vehicle for S holds the lane, so T receives nothing more although T is open and A is green. A's flow drops to 0; shock u = −0.25/(1 − 0.25) = −1/3 runs up A and reaches its entrance at 60 + 20 · 3 = 120 s. From then vehicles queue outside.
3. Separate lanes for the whole approach (`pocket = 20`): only the S lane jams. Its density is 0.125, so u = −0.125/0.875 = −1/7 and the jam reaches the lane entrance at 60 + 20 · 7 = 200 s. There the FIFO diverge at the entrance stops T too; T vehicles already in their lane need 20 s to clear, so T entries end at 220 s.

| event | predicted | CTM |
| --- | --- | --- |
| S full | 60 s | 59 s |
| T stops, shared lane | 60 s | 59 s |
| outside queue starts, shared lane | 120 s | 121 s |
| outside queue starts, separate lanes | 200 s | 201 s |
| T stops, separate lanes | 220 s | 219 s |

The 1 s offsets come from counting: the CTM step that fills the last unit of S happens one step before the continuous estimate, and the outside-queue threshold in the test is 0.3 vehicles.

## What this does not check
Merges, signals with lost time, Bernoulli arrivals, the controller. Those are covered only by the unit tests and by the comparison in `PLAN.md`.
