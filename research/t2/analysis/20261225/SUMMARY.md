# What the CTM work of 2026-12-24 to 12-26 lets us say, and what it does not

Status: summary of runs already reported; no new run. Written 2026-12-25 by Claude at the user's request; updated 2026-12-26 with the look-ahead and grid-phase tests. Every number below comes from the results file named beside it. Synthetic, uncalibrated, one toy junction. Nothing here is about real roads.

## Setting in one paragraph
One signalised junction modelled with a cell transmission model (CTM; v = w = 1 cell/s, jam 1 veh/cell, capacity 0.5 veh/s). Approach A is one shared lane for two destinations, S (a short link, 5 cells) and T; approach B goes to its own link. A vehicle at the front bound for a full link holds everyone behind it (FIFO diverge). `bypass` replaces the shared lane with two lanes as a control. Every 15 s a rule picks the green: skip-only g0 (queue minus downstream occupancy, skip an approach that cannot enter) or the occupancy penalty g1 (the short link's occupancy counted four times). Each switch can cost lost time. Comparisons are paired over seeds with 95 % bootstrap intervals; results are counts of cells.

## What can be said (within this model)

| # | statement | condition | evidence |
| --- | --- | --- | --- |
| S1 | The CTM reproduces hand-calculated LWR shock and spillback times to within 1 s. | test cases | `../20261224/ctm/LWR_CHECK.md` |
| S2 | Cutting blocked green ("못 가는 녹색") does not reliably cut total delay. | heavy demand, 15 s decisions | g1 cut blocked green in 52 of 64 cells; delay fell in 19, rose in 13 (`../20261224/ctm/HEAVY_RESULTS.md`). At short-link red 60 s, blocked green fell in 6 of 8 shared-lane cells and delay in 0 (`timing/REDMECH_RESULTS.md`, exploratory). |
| S3 | At 15 s decisions the penalty beats skip-only only when every switch costs lost time. | 600–750 veh/h, 5-cell short link, 15 s decisions | 0 of 16 cells at 0 s lost time, 11 of 16 at 6 s (`HEAVY_RESULTS.md`); gain needs lost time on both directions (`MECH_RESULTS.md`). |
| S4 | That gain is not about the shared lane's head-of-line blocking. | same | the penalty also wins with two lanes in 15 of 19 winning cells (`HEAVY_RESULTS.md`); C2 not supported, I < 0 in 2 of 14 (`C2_RESULTS.md`). |
| S5 | The gain is not a lock between the 15 s decision grid and the downstream cycle. | 6 s lost time | sign changes with decision phase in 2 of 8 cells; 15-multiple cycles did not favour it (`timing/RESULTS.md`). |
| S6 | In that setting the gain depends on how long the short link's downstream red lasts, not on its green. | shared lane, 6 s lost time, 5-cell short link, 15 s decisions | red 40 s: 4–6 of 8 cells at every green length; red 60 s: 1 of 8 (`timing/REDGREEN_RESULTS.md`). Seen again on new seeds: 6/8 vs 0/8 twice (`timing/REDMECH_RESULTS.md`, `timing/HOLD_RESULTS.md`). |

| S7 | The gain is confined to a narrow region of decision interval and short-link length. | shared lane, 6 s lost time | at 10 s decisions the penalty lost at almost every red; with a 25-cell short link it almost never won; only 12 of 72 combinations had a gain at red 20 s (`timing/DEDUCE_RESULTS.md`). |
| S8 | The decision interval is the strongest single factor found. | shared lane, 5 cells, green 20 s, red 40 s | 10 s: gain in 0–3 of 8 cells at any lost time; 20 s: 6–8 of 8 at every lost time, including none; 15 s: grows with lost time (`timing/RATIO_RESULTS.md`). No law tried (ℓ/Δ, Δ − ℓ, ℓ, Δ alone) fits all points. On new seeds the gain peaks at 20 s and turns to loss at 25–30 s (`timing/SLOT_RESULTS.md`). At phase 0 both 20 s and 30 s divide the 60 s cycle; the 2026-12-26 grid-phase test shows the sign depends on where the grid sits in that cycle (S12). |
| S9 | Where the penalty wins, its differing picks match a one-slot look-ahead that avoids green committed to a lane about to block. | same setting, decisions 10–30 s | all 42 winning cells had g1 matching the look-ahead in more than half of its differing picks; but so did 16 of 45 losing cells (`timing/SLOT_RESULTS.md`). |
| S10 | Cutting blocked green lowered delay more often the better the controller predicted what its next decision would let through, but not reliably. | shared lane, 5 cells, green 20 s, red 40/60 s, decisions 10–20 s | among cells where blocked green fell, delay fell in 0.83 (exact one-slot copy), 0.66 (count rule), 0.53 (count rule, current signal only), 0.24 (penalty). The planned threshold 0.8 for look-ahead failed (`../20261226/lookahead/RESULTS.md`). |
| S11 | With decisions every 15–20 s, a count-based look-ahead beat skip-only in 6–8 of 8 cells, including the 60 s red where the penalty did not. | same | `../20261226/lookahead/RESULTS.md` (K5 held). At 10 s decisions it cut blocked green and raised delay in 5–7 of 8. |
| S12 | The sign of the penalty's gain at 20 s and 30 s decisions depends on where the decision grid sits in the short link's 60 s signal cycle; at 25 s, which does not divide 60 s, the phase effect averages out. | shared lane, 5 cells, green 20 s, red 40 s, phases 0/5/10/15, lost 0/4 s | at 20 s: n_gain 5, 0, 2, 4 and n_loss 0, 8, 5, 1 across phases (ℓ 0); 8, 1, 2, 7 and 0, 6, 4, 0 (ℓ 4). At 30 s: n_gain 0, 0, 0, 6 and n_loss 7, 8, 0, 0 (ℓ 0). Across-phase range of mean Δdelay at 25 s 2.4k and 1.5k veh·s vs 23–37k at 20 s and 26–35k at 30 s (`../20261226/gridphase/RESULTS.md`, L1–L3 held). |
| S13 | The look-ahead's lead is only partly free of grid alignment: the count rule gains in 8 of 8 cells at every phase of 20 s, the exact oracle loses in 3 of 8 cells at phase 10 (ℓ 0), and at 30 s both are phase-bound. | same | g★ 150/192 cells down, gd 159/192, g1 56/192; g★ at 30 s has 0 of 8 gains at phase 10 (ℓ 0) and 7–8 of 8 at phase 15; gd and g★ share the sign of the pooled mean at 24 of 24 points (`../20261226/gridphase/RESULTS.md`, L4 failed, L5–L6 held). |

A sentence that stays inside these limits: "In this toy model of a shared lane under heavy demand, cutting blocked green did not by itself reduce total waiting. It helped more often the better the signal controller predicted what its next decision would let through: an occupancy penalty rarely helped, a rule that counted the queue and the downstream room helped at 15–20 s decisions, and the same rule made things worse at 10 s decisions."

## What cannot be said

| # | statement to avoid | why |
| --- | --- | --- |
| N1 | "The penalty helps under heavy demand" as a property of the rule. | Only with lost time (S3) and short reds (S6); without lost time its sign moves with timing (13 of 80 cell-settings below 0 and 38 above, shared lane; `timing/RESULTS.md`). |
| N2 | "The penalty helps because it fixes head-of-line blocking." | S4. |
| N3 | "Less blocked green means less waiting." | S2, S10: even the planned look-ahead test failed its threshold (0.68 of cases), and at 10 s decisions the count rule cut blocked green while raising delay (`../20261226/lookahead/RESULTS.md`). |
| N4 | Why a long red removes the penalty's gain. | Four planned explanations failed: the rules agreeing more, return timing, blocked green (`timing/REDMECH_RESULTS.md`), switch-ins to A during the red (`timing/HOLD_RESULTS.md`; blocking them made g1 worse in 8 of 8). A count-based look-ahead keeps winning at red 60 s (`../20261226/lookahead/RESULTS.md`), so the failure belongs to the penalty. |
| N5 | The earlier finding "the penalty helps with two blocked links at 5 s". | It mostly reverses in the CTM (`../20261224/ctm/RESULTS.md`). |
| N8 | That the gain needs lost time, without naming the decision interval. | At 20 s decisions it appeared with no lost time (`timing/RATIO_RESULTS.md`). |
| N9 | That longer decision intervals help the penalty in general. | It loses at 25–30 s (`timing/SLOT_RESULTS.md`); the 30 s loss is phase-specific (gains in 6 of 8 at phase 15) and 25 s averages over alignments (`../20261226/gridphase/RESULTS.md`). |
| N7 | That the end of the gain is set by a law of red length, storage, saturation or decision count. | A test of four laws derived from the model found too few combinations with a gain to decide (`timing/DEDUCE_RESULTS.md`). |
| N6 | Anything about real roads, other junctions, route choice or calibrated demand. | One synthetic junction, Bernoulli demand, empty start, 1800 s. |

## Two-lane control and two blocked links behave differently
With two lanes and one blocked link, the gain survives every red length tried; with both short links blocked, longer green or longer red removes it (`timing/REDGREEN_RESULTS.md`, `timing/REDMECH_RESULTS.md`, exploratory). Any exhibition sentence should name the shared lane.

## Open questions
- Why the gain disappears as the short link's red grows (N4), why it appears only near 15–20 s decisions and short links (S7, S8), what makes the decision interval matter beyond the one-slot account (S9), and why the count look-ahead fails at 10 s decisions (S11). The 20 s peak of the phase-0 grid is now read as grid alignment (S12, S13); whether a different green length moves the alignment and which state event gives phase 15 its advantage are open.
- Whether green share or red length is the driver: the planned test could not separate them fully, although with green share fixed at a third the gain also fell as red grew (`timing/REDGREEN_RESULTS.md`, exploratory).
- Whether S2 holds as a planned test rather than an observation.

## Record of predictions
Claude wrote an expectation before every run. Held as written: C2 (P1 holds, P2 and P3 fail), green/red (U0, U1 hold, U2 fails). Expected and held: decision interval J0, J1, J2; look-ahead K0, K2. Wrong in part: CTM comparison, heavy demand (H4), mechanism (K2, K3), timing (T2, T3, T1 guessed), long-red (V1, V3), hold (W1), decision interval (J3), look-ahead (K1, K3), grid phase (L4 failed; L0–L3, L5, L6 held). The model often disagreed with Claude's guesses; the plans were committed first so that this is visible.

## Limits
All plans after the first were written after seeing earlier results; fresh seeds guard only against noise. `bypass` doubles storage. Code and analysis by Claude, not independently reproduced.
