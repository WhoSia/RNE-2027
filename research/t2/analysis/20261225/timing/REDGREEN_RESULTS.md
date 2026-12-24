# Green/red results — why the penalty's gain vanishes at a 90 s downstream cycle (2026-12-25)

Plan: `REDGREEN_PLAN.md` (committed before code and run, 9151951). Code and tests: `timing.py` (`redgreen`), `test_redgreen.py` (c05c5cf). Run: 17,280 runs, seeds 800–859, under 7 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Δ = delay(g1) − delay(g0) in vehicle-seconds, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). "Below 0" = whole interval below 0 (the penalty helps). Lost time 6 s per switch, decision phase 0, 15 s decisions. Judged on `fifo`; `bypass` beside.

## Verdicts

| hypothesis | fifo | bypass | held? (fifo) |
| --- | --- | --- | --- |
| U0 anchor: (20,40) ≥ 4/8 below, (30,60) ≤ 2/8 below | 6/8 and 1/8 | 8/8 and 4/8 | yes |
| U1 red: red 40 → 60 drops below-0 cells by ≥ 3, at ≥ 2 of 3 greens | 3/3 (drops 5, 4, 3) | 1/3 | yes |
| U2 green: green 20 → 30 drops below-0 cells by ≥ 3, at ≥ 2 of 3 reds | 0/3 | 1/3 | no |

Claude's expectation in the plan was U0 and U1 hold and U2 fails. All three came out that way on `fifo`.

## Reading (by the plan's table)
U1 holds and U2 fails, so: **on the shared lane, a long red on the short link removes the penalty's gain; green length does not.** With red 40 s the penalty beat skip-only in 4–6 of 8 cells at every green length; with red 60 s in 1 of 8 at every green length. The 90 s exception of the timing test is a red-length effect, not a cycle-length effect.

The threat named in the plan stands: green share G / (G + R) falls as red grows, so a long red and a smaller capacity share are not fully apart. Along the green direction, share rises and the gain does not come back, which argues against share alone but does not rule it out.

## Exploratory (not in the plan; not judged)
- In `fifo` the red effect holds in both scenarios, but a longer green also removes the gain in `two_block` (at red 40, `two_block` cells go from below 0 at green 20 to near or above 0 at green 30), while `one_block` cells keep it. The green count test failed because the `one_block` cells carry it.
- `bypass` behaves differently: `one_block` keeps the gain in every setting; `two_block` loses it as soon as either green or red grows from (20, 40). So with two lanes the loss is a `two_block` effect sensitive to both lengths, and U0 fails there (4/8 still below at (30, 60), all `one_block`).
- The timing test already held green share fixed at a third: there, `fifo` below-0 counts at 6 s lost time were 7, 8, 6, 4, 1 of 8 for cycles 45, 50, 60, 70, 90 s, whose reds are 30, 33, 40, 47, 60 s. The gain falls as red grows with share fixed, which fits a red-length effect more than a share effect (seeds 700–759, a different run; not a planned test).
- The largest losses are `two_block`, p 0.75, (30, 60): +45k and +57k veh·s in `fifo`.

## Exhibition claim
Within this toy model: "with 6 s of lost time per switch and heavy demand on the shared lane, the penalty lowered delay when the short downstream link's red was 40 s, and mostly stopped helping when that red was 50–60 s, whatever the green length." The two-lane case and the two-blocked-links case must be stated as different. Nothing here is about real roads.

## Threats
Hypotheses written after the exploratory 90 s finding; fresh seeds guard only against noise. Green share moves with red. Four `two_block` cells carry most of the sign changes. One toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage.

## Tables
Counts are cells below 0 / above 0 out of 8; mean Δdelay in thousand veh·s, ↓ / ↑ = interval below / above 0.

## fifo
U0 (True, '(20,40) 6/8 below, (30,60) 1/8 below')
U1 (True, 'drop >= 3 from red 40 to 60 at 3/3 green lengths')
U2 (False, 'drop >= 3 from green 20 to 30 at 0/3 red lengths')

cells below 0 / above 0 (of 8)

| green \ red | 40 | 50 | 60 |
| --- | --- | --- | --- |
| 20 | 6 / 1 | 1 / 2 | 1 / 3 |
| 25 | 5 / 2 | 3 / 0 | 1 / 4 |
| 30 | 4 / 2 | 3 / 0 | 1 / 4 |

mean Δdelay, thousand veh·s (fifo)

| cell | G20/R40 | G20/R50 | G20/R60 | G25/R40 | G25/R50 | G25/R60 | G30/R40 | G30/R50 | G30/R60 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | -14.9↓ | -2.8 | +0.1 | -15.6↓ | -0.2 | -0.9 | -18.9↓ | -8.8↓ | +0.1 |
| one_block 650 p0.75 | -12.2↓ | +0.2 | +1.6↑ | -4.6↓ | +0.9 | +0.7 | -12.4↓ | +0.4 | -0.4 |
| one_block 700 p0.5 | -28.1↓ | -10.4↓ | -1.2 | -31.6↓ | -1.8 | -9.6↓ | -33.4↓ | -21.4↓ | -5.0↓ |
| one_block 700 p0.75 | -15.5↓ | -0.6 | +0.8 | -15.2↓ | -0.2 | +1.0 | -21.6↓ | +0.8 | +0.4 |
| two_block 650 p0.5 | -21.2↓ | -1.7 | -3.3↓ | -3.4↓ | -6.0↓ | +9.7↑ | +5.0↑ | +0.4 | +19.2↑ |
| two_block 650 p0.75 | +3.4 | +20.8↑ | +16.8↑ | +11.1↑ | -2.9↓ | +11.5↑ | +0.3 | -1.5 | +45.3↑ |
| two_block 700 p0.5 | -22.3↓ | -3.4 | -0.9 | -4.1 | -9.4↓ | +6.6↑ | +2.4↑ | -1.2 | +25.9↑ |
| two_block 700 p0.75 | +6.9↑ | +23.0↑ | +22.5↑ | +8.6↑ | -1.5 | +9.2↑ | -0.9 | -5.3↓ | +56.6↑ |

## bypass
U0 (False, '(20,40) 8/8 below, (30,60) 4/8 below')
U1 (False, 'drop >= 3 from red 40 to 60 at 1/3 green lengths')
U2 (False, 'drop >= 3 from green 20 to 30 at 1/3 red lengths')

cells below 0 / above 0 (of 8)

| green \ red | 40 | 50 | 60 |
| --- | --- | --- | --- |
| 20 | 8 / 0 | 6 / 2 | 3 / 3 |
| 25 | 6 / 1 | 4 / 4 | 4 / 4 |
| 30 | 4 / 4 | 4 / 3 | 4 / 1 |

mean Δdelay, thousand veh·s (bypass)

| cell | G20/R40 | G20/R50 | G20/R60 | G25/R40 | G25/R50 | G25/R60 | G30/R40 | G30/R50 | G30/R60 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | -26.0↓ | -15.2↓ | -13.8↓ | -21.1↓ | -15.2↓ | -15.8↓ | -20.9↓ | -18.0↓ | -15.4↓ |
| one_block 650 p0.75 | -21.8↓ | -10.2↓ | -2.1 | -26.4↓ | -18.9↓ | -8.2↓ | -35.5↓ | -19.8↓ | -37.3↓ |
| one_block 700 p0.5 | -47.6↓ | -24.1↓ | -21.9↓ | -40.4↓ | -22.8↓ | -32.0↓ | -40.4↓ | -28.7↓ | -28.8↓ |
| one_block 700 p0.75 | -29.0↓ | -15.5↓ | -10.2↓ | -40.9↓ | -27.7↓ | -16.5↓ | -46.8↓ | -29.0↓ | -37.6↓ |
| two_block 650 p0.5 | -33.4↓ | -5.0↓ | +2.1↑ | -11.7↓ | +3.5↑ | +3.9↑ | +5.9↑ | +2.2↑ | +1.0 |
| two_block 650 p0.75 | -9.7↓ | +12.0↑ | +19.7↑ | +7.6↑ | +11.8↑ | +11.7↑ | +6.6↑ | +3.5↑ | -0.5 |
| two_block 700 p0.5 | -44.2↓ | -12.8↓ | +1.3 | -21.1↓ | +2.3↑ | +2.7↑ | +3.1↑ | +1.1 | +0.5 |
| two_block 700 p0.75 | -11.6↓ | +18.3↑ | +15.9↑ | +3.7 | +15.4↑ | +10.8↑ | +3.7↑ | +5.0↑ | +3.7↑ |

