# Long-red mechanism results — what g0 and g1 do differently at short-link red 40, 50, 60 s (2026-12-25)

Plan: `REDMECH_PLAN.md` (committed before code and run, 1250c88). Code and tests: shadow-rule and full-time counters in `../../20261224/ctm/ctm.py`, `timing.py` (`redmech`), `test_redmech.py` (273ac46; defaults reproduce `fingerprint_before.txt`, the shadow changes no run). Run: 5,760 runs, seeds 900–959, under 3 minutes on 4 processes. Synthetic, uncalibrated. Code, run and reading by Claude, not independently reproduced.

Green 20 s, red 40/50/60 s on the short link; lost time 6 s per switch; decision phase 0; 15 s decisions. Δ = g1 − g0, paired over 60 seeds, 95 % percentile bootstrap (2,000 resamples). Judged on `fifo`; `bypass` beside.

## Verdicts

| hypothesis | fifo | held? | bypass |
| --- | --- | --- | --- |
| V0 anchor: Δdelay below 0 in ≥ 4/8 at red 40, ≤ 2/8 at red 60 | 6/8 and 0/8 | yes | 8/8 and 4/8 |
| V1 nothing to choose: disagreement on g1 runs lower at 60 than 40 in ≥ 6/8 | 4/8 | no | 2/8 |
| V2 return timing: Δ share of switch-ins to A in S red below 0 at 40 in ≥ 4/8, and smaller in size at 60 in ≥ 6/8 | 3/8; 1/8 | no | 6/8; 1/8 |
| V3 blocked green: Δblocked below 0 at 40 in ≥ 4/8, not below 0 at 60 in ≥ 6/8 | 4/8; 2/8 | no | 4/8; 4/8 |

Claude's expectation in the plan was V0, V1 and V3 hold. Only V0 held.

## Reading (by the plan's table)
V1, V2 and V3 all failed, so: **none of the three planned accounts explains why a long red removes the penalty's gain; the cause stays open.** The red effect itself reappeared on new seeds (fifo: 6/8 cells at red 40, 0/8 at red 60).
- The rules do not simply agree more under a long red: on `one_block` their choices converge, on `two_block` they diverge more.
- The gain at red 40 does not come from g1 returning to A only after S turns green.
- Blocked green is not what the gain follows (below).

## Exploratory (not in the plan; not judged)
- **Less blocked green without less delay.** At red 60 s, g1 still had less blocked green than g0 in 6 of 8 `fifo` cells (interval below 0), yet lowered delay in none. In this model, cutting "못 가는 녹색" did not by itself cut total delay. This bears directly on the project's question and is worth a planned test.
- **Switching back into A during S red.** At red 60 s, g1's share of switch-ins to A that happen while S is red is higher than g0's in all 8 `fifo` cells (Δ +0.05 to +0.40, intervals above 0); at red 40 s the Δ is mixed and near 0. Each such switch-in costs 6 s of lost time. This is a candidate cause, not tested here.
- `two_block`, p 0.75 cells already lean against the penalty at red 40 and lose more at 50–60 (+21k to +25k veh·s).
- `bypass` keeps the gain in `one_block` at every red (smaller as red grows); there g1 returns to A during S red less often than g0 (interval below 0 in 11 of the 12 `one_block` cell-red pairs).

## Threats
Hypotheses written after the red effect was seen; fresh seeds guard only against noise. The disagreement share is per decision point and does not weigh how much each disagreement matters. Green share falls as red grows. Four `two_block` cells carry most sign changes. One toy junction; Bernoulli demand; empty start; 1800 s; `bypass` doubles storage.

## Tables

## fifo
V0 (True, 'red 40: 6/8 below, red 60: 0/8 below')
V1 (False, 'g1-run disagreement lower at 60 than 40 in 4/8')
V2 (False, 'red 40 Δsred below 0 in 3/8; |Δ| smaller at 60 in 1/8')
V3 (False, 'red 40 Δblocked below 0 in 4/8; red 60 not below in 2/8')

### fifo: Δdelay (k veh·s) (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -12.0↓ | -5.1↓ | +2.3↑ |
| one_block 650 p0.75 | -9.1↓ | -1.1 | +0.9 |
| one_block 700 p0.5 | -27.4↓ | -15.5↓ | -1.2 |
| one_block 700 p0.75 | -14.4↓ | -0.0 | +0.3 |
| two_block 650 p0.5 | -21.5↓ | -1.9 | -1.1 |
| two_block 650 p0.75 | +6.4↑ | +23.5↑ | +21.7↑ |
| two_block 700 p0.5 | -24.9↓ | -2.3 | -1.2 |
| two_block 700 p0.75 | +4.9 | +20.9↑ | +25.1↑ |

### fifo: Δblocked green s (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -2.167 | -16.5↓ | -20.5↓ |
| one_block 650 p0.75 | -138.0↓ | -57.2↓ | -47.6↓ |
| one_block 700 p0.5 | +3.767 | -1.283 | -11.6↓ |
| one_block 700 p0.75 | -84.8↓ | -68.4↓ | -55.8↓ |
| two_block 650 p0.5 | -111.5↓ | -69.6↓ | -109.1↓ |
| two_block 650 p0.75 | +4.850 | +70.2↑ | +36.5↑ |
| two_block 700 p0.5 | -88.9↓ | -38.0↓ | -55.9↓ |
| two_block 700 p0.75 | +1.017 | +70.3↑ | +43.4↑ |

### fifo: Δshare of switch-ins to A in S red (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -0.063↓ | +0.030 | +0.092↑ |
| one_block 650 p0.75 | +0.185↑ | +0.229↑ | +0.201↑ |
| one_block 700 p0.5 | -0.100↓ | -0.019 | +0.046↑ |
| one_block 700 p0.75 | +0.063↑ | +0.268↑ | +0.228↑ |
| two_block 650 p0.5 | +0.015↑ | +0.190↑ | +0.400↑ |
| two_block 650 p0.75 | -0.012↓ | +0.059↑ | +0.311↑ |
| two_block 700 p0.5 | +0.002 | +0.172↑ | +0.347↑ |
| two_block 700 p0.75 | -0.006 | +0.068↑ | +0.323↑ |

### fifo: Δs S full (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +27.7 | -53.4 | -111.8↓ |
| one_block 650 p0.75 | -298.0↓ | -231.9↓ | -185.3↓ |
| one_block 700 p0.5 | +50.2↑ | +10.3 | -55.0 |
| one_block 700 p0.75 | -150.5↓ | -299.9↓ | -221.9↓ |
| two_block 650 p0.5 | -79.9↓ | -115.9↓ | -160.0↓ |
| two_block 650 p0.75 | +3.117 | -4.667 | -2.500 |
| two_block 700 p0.5 | -23.9↓ | -77.3↓ | -80.3↓ |
| two_block 700 p0.75 | +1.617 | +5.5 | +5.2 |

### fifo: disagreement share on g1 runs (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +0.179 | +0.154 | +0.106 |
| one_block 650 p0.75 | +0.196 | +0.109 | +0.087 |
| one_block 700 p0.5 | +0.197 | +0.190 | +0.129 |
| one_block 700 p0.75 | +0.204 | +0.156 | +0.104 |
| two_block 650 p0.5 | +0.115 | +0.128 | +0.178 |
| two_block 650 p0.75 | +0.019 | +0.131 | +0.216 |
| two_block 700 p0.5 | +0.102 | +0.122 | +0.170 |
| two_block 700 p0.75 | +0.018 | +0.129 | +0.216 |

### fifo: disagreement on g0 runs (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +0.160 | +0.147 | +0.081 |
| one_block 650 p0.75 | +0.150 | +0.081 | +0.072 |
| one_block 700 p0.5 | +0.183 | +0.188 | +0.114 |
| one_block 700 p0.75 | +0.195 | +0.104 | +0.081 |
| two_block 650 p0.5 | +0.068 | +0.115 | +0.211 |
| two_block 650 p0.75 | +0.018 | +0.194 | +0.280 |
| two_block 700 p0.5 | +0.067 | +0.116 | +0.219 |
| two_block 700 p0.75 | +0.018 | +0.196 | +0.288 |

## bypass
V0 (False, 'red 40: 8/8 below, red 60: 4/8 below')
V1 (False, 'g1-run disagreement lower at 60 than 40 in 2/8')
V2 (False, 'red 40 Δsred below 0 in 6/8; |Δ| smaller at 60 in 1/8')
V3 (False, 'red 40 Δblocked below 0 in 4/8; red 60 not below in 4/8')

### bypass: Δdelay (k veh·s) (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -26.6↓ | -18.9↓ | -12.4↓ |
| one_block 650 p0.75 | -15.2↓ | -6.6↓ | -3.7↓ |
| one_block 700 p0.5 | -48.2↓ | -26.5↓ | -20.5↓ |
| one_block 700 p0.75 | -27.6↓ | -17.5↓ | -10.5↓ |
| two_block 650 p0.5 | -35.1↓ | -7.2↓ | -1.3 |
| two_block 650 p0.75 | -9.5↓ | +18.0↑ | +16.1↑ |
| two_block 700 p0.5 | -49.3↓ | -13.8↓ | -1.4 |
| two_block 700 p0.75 | -12.2↓ | +15.3↑ | +15.5↑ |

### bypass: Δblocked green s (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +3.833↑ | +4.533↑ | +13.2↑ |
| one_block 650 p0.75 | +31.1↑ | -9.6 | -70.5↓ |
| one_block 700 p0.5 | -0.733 | +7.1↑ | +13.0↑ |
| one_block 700 p0.75 | +36.5↑ | +10.4↑ | -39.9↓ |
| two_block 650 p0.5 | -224.6↓ | -98.5↓ | -75.2↓ |
| two_block 650 p0.75 | -20.9↓ | +45.1↑ | +45.8↑ |
| two_block 700 p0.5 | -226.9↓ | -105.0↓ | -54.8↓ |
| two_block 700 p0.75 | -23.7↓ | +43.9↑ | +56.0↑ |

### bypass: Δshare of switch-ins to A in S red (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | -0.106↓ | -0.033↓ | -0.127↓ |
| one_block 650 p0.75 | -0.146↓ | -0.214↓ | -0.231↓ |
| one_block 700 p0.5 | -0.149↓ | -0.011 | -0.113↓ |
| one_block 700 p0.75 | -0.177↓ | -0.202↓ | -0.228↓ |
| two_block 650 p0.5 | +0.101↑ | +0.422↑ | +0.267↑ |
| two_block 650 p0.75 | -0.014↓ | -0.082↓ | -0.079↓ |
| two_block 700 p0.5 | +0.078↑ | +0.395↑ | +0.211↑ |
| two_block 700 p0.75 | -0.011↓ | -0.083↓ | -0.115↓ |

### bypass: Δs S full (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +42.2↑ | +85.8↑ | +230.6↑ |
| one_block 650 p0.75 | +199.2↑ | +173.0↑ | +110.5↑ |
| one_block 700 p0.5 | +24.8↑ | +95.9↑ | +230.1↑ |
| one_block 700 p0.75 | +234.6↑ | +219.8↑ | +158.3↑ |
| two_block 650 p0.5 | -206.0↓ | -201.3↓ | -68.8↓ |
| two_block 650 p0.75 | +9.4 | -14.0↓ | -11.8↓ |
| two_block 700 p0.5 | -174.3↓ | -187.2↓ | -61.9↓ |
| two_block 700 p0.75 | +9.7↑ | -10.7 | -9.3↓ |

### bypass: disagreement share on g1 runs (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +0.264 | +0.298 | +0.359 |
| one_block 650 p0.75 | +0.311 | +0.344 | +0.376 |
| one_block 700 p0.5 | +0.299 | +0.327 | +0.379 |
| one_block 700 p0.75 | +0.330 | +0.356 | +0.394 |
| two_block 650 p0.5 | +0.199 | +0.161 | +0.128 |
| two_block 650 p0.75 | +0.043 | +0.076 | +0.094 |
| two_block 700 p0.5 | +0.198 | +0.157 | +0.110 |
| two_block 700 p0.75 | +0.038 | +0.069 | +0.084 |

### bypass: disagreement on g0 runs (g1 − g0 unless named; ↓/↑ interval below/above 0)

| cell | red 40 | red 50 | red 60 |
| --- | --- | --- | --- |
| one_block 650 p0.5 | +0.193 | +0.242 | +0.249 |
| one_block 650 p0.75 | +0.287 | +0.331 | +0.333 |
| one_block 700 p0.5 | +0.219 | +0.261 | +0.248 |
| one_block 700 p0.75 | +0.286 | +0.310 | +0.315 |
| two_block 650 p0.5 | +0.129 | +0.094 | +0.087 |
| two_block 650 p0.75 | +0.035 | +0.061 | +0.068 |
| two_block 700 p0.5 | +0.105 | +0.081 | +0.076 |
| two_block 700 p0.75 | +0.025 | +0.059 | +0.070 |

