# Hold results — does stopping g1's switch-ins to A during the short link's red bring its gain back? (2026-12-25)

Plan: `HOLD_PLAN.md` (committed before code and run, 4973a59). Code and tests: `hold` option in `../../20261224/ctm/ctm.py`, `timing.py` (`hold`), `test_hold.py` (39c5d54). Run: 11,520 runs, seeds 1000–1059, about 5 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

`g1h` / `g0h`: g1 / g0, except a switch from B into A is refused at a decision point while the short link S is red and B has vehicles. Green 20 s, red 40/50/60 s on S; lost time 6 s per switch; decision phase 0; 15 s decisions. Paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). Judged on `fifo`; `bypass` beside.

One deviation from the plan's test list: test 3 checks "no switch into A while S is red and B waits" with a counter the hold option adds (`switchins_A_Sred_Bq` = 0 on held runs, > 0 on unheld runs), not by reading the trace.

## Verdicts

| hypothesis | fifo | held? | bypass |
| --- | --- | --- | --- |
| W0 anchor: g1 − g0 below 0 in ≥ 4/8 at red 40, ≤ 2/8 at red 60 | 6/8 and 0/8 | yes | 8/8 and 4/8 |
| W1 restore: g1h − g0 below 0 at red 60 in ≥ 4/8 | 0/8 (above 0 in 8/8) | no | 1/8 |
| W2 penalty, not hold: g1h − g0h below 0 at red 60 in ≥ 4/8 | 0/8 (above 0 in 8/8) | no | 0/8 |

Claude's expectation in the plan was W0 and W1 hold. W1 failed.

## Reading (by the plan's table)
W1 failed, so: **g1's switch-ins to A during a long red are not what removes its gain; the cause stays open.** Stopping them made g1 worse, not better: at red 60 s `g1h` had more delay than g1 in all 8 `fifo` cells (+14k to +41k veh·s) and more than g0 in all 8. Those switch-ins appear to serve vehicles that would otherwise wait out the long red, rather than wasting lost time.

## Exploratory (not in the plan; not judged)
- The hold helps at a short red and hurts at a long one, for both rules: `fifo` g0h − g0 is below 0 in 6/8 cells at red 40 and above 0 in 7/8 at red 60; g1h − g1 is below 0 in 5/8 at red 40 and above 0 in 8/8 at red 60. Waiting for S's green is worth it when the red is short.
- So the long-red exception now has four failed explanations (agreement of the rules, return timing, blocked green, switch-ins during red). What remains is that the penalty's benefit is tied to how often S turns green, through something these measures do not capture.

## Threats
Hypotheses written after the exploratory switch-in finding. The hold also changes B's green length and A's queue, so it does not isolate lost time. Green share falls as red grows. Four `two_block` cells carry most sign changes. One toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage.

## Tables

## fifo
W0 (True, 'g1-g0 below 0: red 40 6/8, red 60 0/8')
W1 (False, 'g1h-g0 below 0 at red 60: 0/8')
W2 (False, 'g1h-g0h below 0 at red 60: 0/8')

### fifo: cells with Δdelay below 0 / above 0 (of 8)

| pair | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| g1-g0 | 6 / 2 | 3 / 2 | 0 / 3 |
| g1h-g0 | 6 / 0 | 1 / 7 | 0 / 8 |
| g1h-g0h | 4 / 2 | 2 / 6 | 0 / 8 |
| g0h-g0 | 6 / 0 | 2 / 2 | 0 / 7 |
| g1h-g1 | 5 / 0 | 0 / 7 | 0 / 8 |

### fifo: Δdelay g1-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -14.4↓ | -6.6↓ | +0.3 |
| one_block 650 p0.75 | -10.5↓ | +0.8 | +1.7↑ |
| one_block 700 p0.5 | -23.8↓ | -9.8↓ | -1.0 |
| one_block 700 p0.75 | -15.6↓ | -1.1 | +0.5 |
| two_block 650 p0.5 | -20.7↓ | -3.3↓ | -0.1 |
| two_block 650 p0.75 | +7.0↑ | +18.0↑ | +18.9↑ |
| two_block 700 p0.5 | -21.1↓ | +2.9 | +1.3 |
| two_block 700 p0.75 | +6.7↑ | +22.0↑ | +19.4↑ |

### fifo: Δdelay g1h-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -30.7↓ | +5.7↑ | +17.9↑ |
| one_block 650 p0.75 | -20.5↓ | +6.4↑ | +17.9↑ |
| one_block 700 p0.5 | -57.3↓ | -10.2↓ | +12.6↑ |
| one_block 700 p0.75 | -26.8↓ | +3.8↑ | +18.0↑ |
| two_block 650 p0.5 | -21.1↓ | +7.1↑ | +30.2↑ |
| two_block 650 p0.75 | +4.3 | +38.6↑ | +59.9↑ |
| two_block 700 p0.5 | -22.5↓ | +13.3↑ | +38.1↑ |
| two_block 700 p0.75 | +4.6 | +40.3↑ | +60.7↑ |

### fifo: Δdelay g1h-g0h (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -0.6 | +10.0↑ | +9.1↑ |
| one_block 650 p0.75 | -20.7↓ | -2.5↓ | +8.3↑ |
| one_block 700 p0.5 | -2.2 | +9.1↑ | +12.0↑ |
| one_block 700 p0.75 | -24.3↓ | -2.7↓ | +7.9↑ |
| two_block 650 p0.5 | -13.9↓ | +10.8↑ | +27.2↑ |
| two_block 650 p0.75 | +11.9↑ | +36.9↑ | +51.7↑ |
| two_block 700 p0.5 | -18.2↓ | +13.4↑ | +30.3↑ |
| two_block 700 p0.75 | +11.2↑ | +37.8↑ | +52.1↑ |

### fifo: Δdelay g0h-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -30.1↓ | -4.3 | +8.8↑ |
| one_block 650 p0.75 | +0.1 | +8.9↑ | +9.7↑ |
| one_block 700 p0.5 | -55.1↓ | -19.2↓ | +0.6 |
| one_block 700 p0.75 | -2.5 | +6.5↑ | +10.0↑ |
| two_block 650 p0.5 | -7.2↓ | -3.8↓ | +3.1↑ |
| two_block 650 p0.75 | -7.6↓ | +1.7 | +8.2↑ |
| two_block 700 p0.5 | -4.3↓ | -0.1 | +7.8↑ |
| two_block 700 p0.75 | -6.7↓ | +2.5 | +8.6↑ |

### fifo: Δdelay g1h-g1 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -16.3↓ | +12.2↑ | +17.6↑ |
| one_block 650 p0.75 | -10.0↓ | +5.6↑ | +16.2↑ |
| one_block 700 p0.5 | -33.4↓ | -0.3 | +13.6↑ |
| one_block 700 p0.75 | -11.3↓ | +4.9↑ | +17.5↑ |
| two_block 650 p0.5 | -0.5 | +10.3↑ | +30.3↑ |
| two_block 650 p0.75 | -2.7↓ | +20.7↑ | +41.0↑ |
| two_block 700 p0.5 | -1.4 | +10.4↑ | +36.8↑ |
| two_block 700 p0.75 | -2.2 | +18.4↑ | +41.3↑ |

## bypass
W0 (False, 'g1-g0 below 0: red 40 8/8, red 60 4/8')
W1 (False, 'g1h-g0 below 0 at red 60: 1/8')
W2 (False, 'g1h-g0h below 0 at red 60: 0/8')

### bypass: cells with Δdelay below 0 / above 0 (of 8)

| pair | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| g1-g0 | 8 / 0 | 6 / 2 | 4 / 2 |
| g1h-g0 | 8 / 0 | 3 / 5 | 1 / 7 |
| g1h-g0h | 6 / 2 | 0 / 7 | 0 / 8 |
| g0h-g0 | 8 / 0 | 3 / 4 | 2 / 5 |
| g1h-g1 | 6 / 0 | 1 / 6 | 0 / 8 |

### bypass: Δdelay g1-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -25.2↓ | -16.7↓ | -10.2↓ |
| one_block 650 p0.75 | -17.3↓ | -3.6↓ | -5.3↓ |
| one_block 700 p0.5 | -43.7↓ | -25.1↓ | -18.9↓ |
| one_block 700 p0.75 | -31.7↓ | -14.7↓ | -11.4↓ |
| two_block 650 p0.5 | -32.4↓ | -6.6↓ | +1.4 |
| two_block 650 p0.75 | -15.2↓ | +20.4↑ | +15.4↑ |
| two_block 700 p0.5 | -48.6↓ | -11.2↓ | -0.4 |
| two_block 700 p0.75 | -13.7↓ | +13.2↑ | +17.9↑ |

### bypass: Δdelay g1h-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -46.2↓ | -14.0↓ | +5.1↑ |
| one_block 650 p0.75 | -37.7↓ | +8.6↑ | +12.6↑ |
| one_block 700 p0.5 | -84.0↓ | -35.9↓ | -6.8↓ |
| one_block 700 p0.75 | -47.4↓ | -3.8↓ | +4.5↑ |
| two_block 650 p0.5 | -45.1↓ | +4.1↑ | +24.5↑ |
| two_block 650 p0.75 | -16.5↓ | +43.1↑ | +49.4↑ |
| two_block 700 p0.5 | -55.6↓ | +9.7↑ | +31.8↑ |
| two_block 700 p0.75 | -17.8↓ | +40.1↑ | +52.1↑ |

### bypass: Δdelay g1h-g0h (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +5.3↑ | +13.0↑ | +16.8↑ |
| one_block 650 p0.75 | -3.2↓ | +5.0↑ | +7.2↑ |
| one_block 700 p0.5 | +5.0↑ | +13.0↑ | +19.3↑ |
| one_block 700 p0.75 | -5.6↓ | +1.8 | +5.9↑ |
| two_block 650 p0.5 | -39.2↓ | +4.0↑ | +8.3↑ |
| two_block 650 p0.75 | -9.6↓ | +16.4↑ | +23.0↑ |
| two_block 700 p0.5 | -51.2↓ | +4.6↑ | +7.3↑ |
| two_block 700 p0.75 | -12.7↓ | +18.7↑ | +22.4↑ |

### bypass: Δdelay g0h-g0 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -51.5↓ | -27.0↓ | -11.6↓ |
| one_block 650 p0.75 | -34.5↓ | +3.6↑ | +5.4↑ |
| one_block 700 p0.5 | -89.0↓ | -48.9↓ | -26.1↓ |
| one_block 700 p0.75 | -41.7↓ | -5.6↓ | -1.4 |
| two_block 650 p0.5 | -5.8↓ | +0.1 | +16.2↑ |
| two_block 650 p0.75 | -6.9↓ | +26.7↑ | +26.4↑ |
| two_block 700 p0.5 | -4.4↓ | +5.1↑ | +24.5↑ |
| two_block 700 p0.75 | -5.1↓ | +21.4↑ | +29.7↑ |

### bypass: Δdelay g1h-g1 (thousand veh·s; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -21.0↓ | +2.6 | +15.3↑ |
| one_block 650 p0.75 | -20.3↓ | +12.1↑ | +17.9↑ |
| one_block 700 p0.5 | -40.3↓ | -10.8↓ | +12.1↑ |
| one_block 700 p0.75 | -15.6↓ | +10.9↑ | +15.9↑ |
| two_block 650 p0.5 | -12.6↓ | +10.6↑ | +23.1↑ |
| two_block 650 p0.75 | -1.3 | +22.7↑ | +34.0↑ |
| two_block 700 p0.5 | -7.0↓ | +20.8↑ | +32.2↑ |
| two_block 700 p0.75 | -4.1 | +26.9↑ | +34.3↑ |

