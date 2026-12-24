# Timing test results — decision-grid phase and downstream cycle (2026-12-25)

Plan: `PLAN.md` (committed before code and run, 2193f3a). Code and tests: `timing.py`, `test_timing.py`, change to `../../20261224/ctm/ctm.py` (f3d13dd; defaults reproduce the outputs recorded before the change). Run: 38,400 runs, seeds 700–759, about 18 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Δ = delay(g1) − delay(g0) in vehicle-seconds, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). "Below 0" means the whole interval is below 0 (the penalty helps). Judged on `fifo`; `bypass` beside.

## Verdicts

| hypothesis | fifo | bypass | held? |
| --- | --- | --- | --- |
| T0 anchor (φ0, 60 s, lost 6: ≥ 4/8 below 0) | 6/8 | 8/8 | yes |
| T1 phase (sign changes across five phases in ≥ 5/8) | 2/8 | 1/8 | no |
| T2 lock (avg below-0 cells, 45/60/90 > 50/70/irregular) | 4.67 vs 6.33 | 6.67 vs 6.33 | no (fifo) |
| T3 lost time (lost 0: no cell-setting below 0) | 13/80 below 0 | 8/80 below 0 | no |

Claude's expectation written in the plan was T0, T2, T3 hold and T1 probably holds. Only T0 held.

## Reading (by the plan's table)
T1 and T2 both failed, so the plan's reading applies: **the penalty's gain under 6 s lost time survives changes of decision-grid phase and downstream cycle; its cause stays open, but it is not a lock of the 15 s decision grid with a 60 s downstream cycle.** At 6 s lost time the gain shows in 6–8 of 8 cells at every phase and at the 45 s, 50 s and irregular cycles.

T3 failing corrects an earlier summary: with no lost time the penalty is not never helpful. At 0 s the sign of Δ moves with phase and cycle (fifo: below 0 in 0–4 cells and above 0 in 2–8 cells per setting), so at 0 s the effect is small and timing-sensitive, while at 6 s it is large and mostly stable.

## Exploratory (not in the plan; not judged)
- The 90 s cycle is the exception: at 6 s lost time fifo has only 1/8 cells below 0 and 4/8 above (two_block +20k to +61k veh·s). With bypass the 90 s cycle also loses most of the gain (4/8 below). Why a long red (60 s) on the short link removes the gain is not tested here.
- 70 s is weaker than 50 s in fifo (4/8 vs 8/8 below 0), so "multiple of 15 or not" does not sort the cycles.
- Mean Δ switches at 6 s lost time is small in fifo (−10 to +1), so the gain is again not from switching less.

## Exhibition claim
Within this toy model one can say: "with 6 s of lost time per switch and heavy demand, the penalty lowered delay in most cells at every decision phase tried and at downstream cycles of 45 and 50 s and irregular, in half the cells at 70 s, and not at 90 s." One cannot say the penalty helps without lost time, and the 70 s and 90 s exceptions must be stated. The two_block, p 0.75 cells are weaker throughout (some settings above 0). Nothing here is about real roads.

## Threats
Hypotheses written after the mechanism run; one toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage; cycle length changes green length too (a third of each cycle), so 90 s also means 30 s greens and 60 s reds.

## Tables (mean Δdelay in thousand veh·s; ↓ / ↑ = interval below / above 0)

### fifo, lost 6 s — mean Δdelay (g1 − g0), thousand veh·s; ↓/↑ = interval below/above 0

| cell | φ0/60 | φ3/60 | φ6/60 | φ9/60 | φ12/60 | φ0/45 | φ0/90 | φ0/50 | φ0/70 | φ0/irregular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | -16.5↓ | -12.4↓ | -22.3↓ | -19.2↓ | -16.0↓ | -25.0↓ | -1.3 | -19.9↓ | -16.5↓ | -16.6↓ |
| one_block 650 p0.75 | -9.8↓ | -4.8↓ | -11.3↓ | -25.5↓ | -17.4↓ | -29.5↓ | -0.5 | -17.7↓ | -0.2 | -9.3↓ |
| one_block 700 p0.5 | -27.6↓ | -24.7↓ | -37.2↓ | -28.5↓ | -31.3↓ | -36.5↓ | -8.9↓ | -30.6↓ | -23.5↓ | -24.6↓ |
| one_block 700 p0.75 | -15.3↓ | -10.9↓ | -31.6↓ | -36.1↓ | -21.3↓ | -41.8↓ | +0.5 | -26.4↓ | -2.6↓ | -16.9↓ |
| two_block 650 p0.5 | -19.3↓ | -18.0↓ | -4.5↓ | -39.6↓ | -19.5↓ | -15.8↓ | +20.2↑ | -16.5↓ | -3.0↓ | -6.0↓ |
| two_block 650 p0.75 | +0.3 | -11.8↓ | +3.4 | +2.1 | +7.7↑ | -1.8↓ | +39.7↑ | -19.1↓ | +8.2↑ | +1.3 |
| two_block 700 p0.5 | -22.4↓ | -18.8↓ | -14.3↓ | -35.0↓ | -24.9↓ | -19.4↓ | +21.6↑ | -20.4↓ | -3.3 | -9.1↓ |
| two_block 700 p0.75 | +7.6↑ | -19.1↓ | +5.5↑ | +9.7↑ | +5.2↑ | -0.4 | +60.8↑ | -20.2↓ | +15.5↑ | -4.2↓ |

### fifo, lost 0 s — mean Δdelay (g1 − g0), thousand veh·s; ↓/↑ = interval below/above 0

| cell | φ0/60 | φ3/60 | φ6/60 | φ9/60 | φ12/60 | φ0/45 | φ0/90 | φ0/50 | φ0/70 | φ0/irregular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | -0.9 | -1.8 | +0.8↑ | +0.4↑ | +0.9↑ | +0.5↑ | -0.1 | +0.6↑ | +0.6↑ | +0.5 |
| one_block 650 p0.75 | +1.7 | -0.9 | +3.1↑ | +2.6↑ | -0.1 | -3.9↓ | +0.6 | +0.8 | +1.3↑ | -0.6 |
| one_block 700 p0.5 | +0.9 | -3.1↓ | +1.3↑ | +0.8↑ | -0.7 | +0.2 | -0.5 | +1.0↑ | +2.0↑ | +2.1↑ |
| one_block 700 p0.75 | -0.3 | -3.2↓ | +3.3↑ | -0.1 | -0.8 | -5.8↓ | +0.2 | +0.3 | +1.5 | -0.5 |
| two_block 650 p0.5 | +2.6↑ | +2.0 | +3.8↑ | -5.7↓ | +2.3↑ | +2.3↑ | +6.1↑ | -2.1↓ | -0.5 | +7.3↑ |
| two_block 650 p0.75 | +24.4↑ | +17.0↑ | +3.1↑ | +1.0 | -19.6↓ | -10.0↓ | +22.2↑ | -2.8↓ | +5.0↑ | +5.1↑ |
| two_block 700 p0.5 | +3.3↑ | +3.2↑ | +4.0↑ | -10.7↓ | +0.7 | +1.1↑ | +8.8↑ | -4.2↓ | -0.2 | +5.4↑ |
| two_block 700 p0.75 | +27.4↑ | +5.9↑ | +1.8↑ | -1.5 | -34.0↓ | -13.4↓ | +29.4↑ | +1.0 | +0.1 | +3.3↑ |

### bypass, lost 6 s — mean Δdelay (g1 − g0), thousand veh·s; ↓/↑ = interval below/above 0

| cell | φ0/60 | φ3/60 | φ6/60 | φ9/60 | φ12/60 | φ0/45 | φ0/90 | φ0/50 | φ0/70 | φ0/irregular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | -34.0↓ | -32.2↓ | -24.4↓ | -27.5↓ | -29.6↓ | -22.6↓ | -18.6↓ | -24.5↓ | -30.6↓ | -27.5↓ |
| one_block 650 p0.75 | -19.1↓ | -25.8↓ | -30.5↓ | -27.2↓ | -7.0↓ | -24.9↓ | -36.4↓ | -21.9↓ | -10.8↓ | -19.8↓ |
| one_block 700 p0.5 | -47.2↓ | -46.1↓ | -34.6↓ | -42.4↓ | -44.7↓ | -28.7↓ | -24.7↓ | -36.7↓ | -40.3↓ | -40.4↓ |
| one_block 700 p0.75 | -32.1↓ | -30.6↓ | -49.2↓ | -43.9↓ | -13.4↓ | -35.4↓ | -36.1↓ | -30.2↓ | -22.8↓ | -27.9↓ |
| two_block 650 p0.5 | -34.5↓ | -23.4↓ | -1.1 | -60.6↓ | -36.5↓ | -25.4↓ | +0.6 | -14.2↓ | -2.9↓ | -11.9↓ |
| two_block 650 p0.75 | -10.2↓ | -10.9↓ | -0.2 | -10.0 | -14.7↓ | -4.4↓ | +1.7 | -3.6↓ | +15.2↑ | +1.6 |
| two_block 700 p0.5 | -52.6↓ | -25.8↓ | -5.6↓ | -79.8↓ | -58.6↓ | -35.9↓ | +1.7↑ | -14.9↓ | -8.8↓ | -16.9↓ |
| two_block 700 p0.75 | -18.8↓ | -12.0↓ | +0.2 | -18.7↓ | -19.6↓ | -6.5↓ | +1.9 | -2.6 | +9.0↑ | -1.0 |

### bypass, lost 0 s — mean Δdelay (g1 − g0), thousand veh·s; ↓/↑ = interval below/above 0

| cell | φ0/60 | φ3/60 | φ6/60 | φ9/60 | φ12/60 | φ0/45 | φ0/90 | φ0/50 | φ0/70 | φ0/irregular |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_block 650 p0.5 | +4.3↑ | +2.5↑ | +1.5↑ | +0.6↑ | +0.8↑ | +0.3↑ | +1.9↑ | +0.5↑ | +1.3↑ | +0.8↑ |
| one_block 650 p0.75 | +28.3↑ | +2.5 | +5.8↑ | +9.8↑ | +24.8↑ | +2.7↑ | -10.9↓ | +4.6↑ | +5.8↑ | +8.2↑ |
| one_block 700 p0.5 | +11.6↑ | +4.5↑ | +2.0↑ | +0.7↑ | +2.5↑ | +0.2↑ | +2.5↑ | +0.6↑ | +2.2↑ | +1.2↑ |
| one_block 700 p0.75 | +36.7↑ | +0.5 | +6.0↑ | +8.9↑ | +31.4↑ | +1.3 | -24.0↓ | +4.4↑ | +3.6↑ | +7.5↑ |
| two_block 650 p0.5 | +2.2↑ | -0.5 | +4.3↑ | -3.5↓ | +3.1↑ | +2.8↑ | +0.9↑ | -1.9↓ | -0.5 | +1.1 |
| two_block 650 p0.75 | +2.4↑ | -1.7 | +3.1↑ | -8.9↓ | +10.3↑ | +2.0↑ | +1.4↑ | +0.2 | +2.5↑ | +1.7 |
| two_block 700 p0.5 | +2.1↑ | +1.1 | +3.7↑ | -9.0↓ | +3.3↑ | +2.0↑ | +1.2↑ | -2.3↓ | -0.2 | +0.8 |
| two_block 700 p0.75 | +6.5↑ | -0.3 | +1.4 | -12.6↓ | +16.2↑ | +1.1↑ | +0.9 | -1.3 | +2.9↑ | -0.5 |

