# Is the phase locking of the decision-interval effect set by gcd(Δ, C)? — plan fixed before running (2026-12-26)

Status: PROPOSED, not yet run and with no code written for it, following `../gridphase/RESULTS.md` (0ae8800); synthetic and uncalibrated, with derivation and plan by Claude.

## Where this comes from
The grid-phase test (`../gridphase/PLAN.md`, 46,080 runs, seeds 1600–1659) showed that at the 60 s signal cycle the penalty's sign flips with the decision-grid phase when the interval divides the cycle (Δ 20 and 30 s) and averages out when it does not (Δ 25 s, gcd 5): across-phase range 23–37k veh·s against 1.5–2.4k. That test fixed one cycle (60 s, green 20 s, red 40 s) and a 5 s phase lattice (0/5/10/15), and left three things open:
- whether the law is about gcd(Δ, C) at all, or a property of the 60 s cycle (`../../20261225/SUMMARY.md`, open questions: "whether a different green length moves the alignment");
- what a phase lattice finer than 5 s shows (the 5 s lattice may understate the spread);
- whether phase-averaged evaluation removes the reported gains: gridphase reported four phase points, and "the decision interval is the strongest single factor" (S8) was read from phase 0.

It also left L4 failed: at (Δ 20, phase 10, ℓ 0) the exact one-slot oracle g★ lost in 3 of 8 cells while the count look-ahead gd gained in 8 of 8. The state-level event behind that one point has not been measured.

## Derivation: orbit length L = C / gcd(Δ, C)
Let the short link's downstream signal have cycle C and green 20 s (green on t mod C < 20). A rule decides every Δ s at t = p, p + Δ, p + 2Δ, … (grid phase p). Modulo C the decision times form the coset
{p + k·g mod C : k = 0, …, L − 1}, g = gcd(Δ, C), L = C / g.
So a run samples L of the C residues, and there are g distinct cosets (alignments) among the phases p = 0, …, Δ − 1.
- If Δ divides C (g = Δ: Δ 20 and 30 at C 60, Δ 25 at C 50 and 75): L = C / Δ is 2–3, and each phase is one fixed alignment within the cycle.
- If gcd(Δ, C) is small (Δ 25 at C 60: g 5, L 12; Δ 20 at C 75: g 5, L 15): the run walks through 12–15 residues of the cycle in 12–15 decisions (one to two cycles), so every phase samples nearly all of the cycle's alignments.

Prediction: the phase-conditional effect is an average of an alignment effect over the coset, so its spread over phases shrinks as L grows (g falls). Phase locking (a wide across-phase range) needs a large g; a small g averages out; and averaging over the full phase lattice gives the alignment average rather than the value at one lucky alignment.

The same reasoning says nothing about gd's sign: in gridphase gd gained in 8 of 8 cells at every 5 s-lattice phase of Δ 20 s, so its 1 s-lattice phase map is the test of whether that sign freedom is real.

## L4 anatomy: what is to be measured
At (C 60, Δ 20, phase 10, ℓ 0) the decisions fall at t mod 60 in {10, 30, 50}: 10 s into the green, 30 s into the red, and 10 s before the green onset. The one-slot oracle looks at [t, t + 20) with no new arrivals and counts stopline crossings. At t ≡ 50 that window covers only the first 10 s of the S-green window; the S link (5 cells) is near full at that point (exploratory mean occupancy 3.8–4.8), so its jam wave is only beginning to clear. If the oracle therefore keeps B green at r = 50 while gd (whose room estimate adds Q × green seconds and ignores travel time inside the queue) switches to A, then g★ cedes the first half of the S-green window to B and pushes A's S-bound entries into the second half, right before the 40 s red. At phase 0 a decision falls on the green onset (r = 0) and this asymmetry cannot arise.
The anatomy block measures this on fresh seeds with existing hooks only (counters of `ctm.simulate`, its `trace`, and spies on `oracle_pick` and `count_pick`).

## Run
### Sweep (gcd law)
Fixed: shared lane (`fifo`), short link 5 cells, green 20 s, lost time ℓ 0, `entry` send test, horizon 1800 s, the same 8 demand cells as `SLOT_PLAN.md`.

Varied: cycle C ∈ {50, 60, 75} s (red 30, 40, 55 s), Δ and phase lattice:

| C | Δ (g, L) | phases |
| --- | --- | --- |
| 50 | 15 (5,10), 20 (10,5), 25 (25,2) | 2 s lattice: 0, 2, …, Δ − 1 |
| 60 | 10 (10,6), 12 (12,5), 15 (15,4), 20 (20,3), 25 (5,12), 30 (30,2) | 2 s lattice, except Δ 20 at 1 s (0, …, 19) |
| 75 | 20 (5,15), 25 (25,3), 30 (15,5) | 2 s lattice |

That is 136 phase points (67 + 31 + 38) × 8 cells = 1,088 conditions.
Rules: g0, g1 at every point; gd (count look-ahead with the signal plan) at the C 60 points only. Seeds 1720–1759 (40, fresh) give (136·2 + 67)·8·40 = 108,480 runs.

### Anatomy
Fixed: C 60 (green 20, red 40), Δ 20, ℓ 0, 8 cells, seeds 1720–1759; rules g0, g1, g★ (code name `oracle`), gd; trace on.
Two points: phase 10 and (control) phase 0.

## Measures
Sweep: per condition (cell × phase point) and rule, Δdelay(r) = delay(r) − delay(g0), paired over seeds, 95 % percentile bootstrap (2,000 resamples), as before.
- pooled mean Δdelay(r) of a point (C, Δ, phase) = mean over its 8 cells.
- across-phase range of a (C, Δ) class = max over its lattice phases of the pooled mean − min.
- phase-averaged mean of a (C, Δ) class = mean over its lattice phases of the pooled mean (a uniform lattice; 1 s at C 60 Δ 20, 2 s otherwise).
- n_gain(r), n_loss(r) of a (C, Δ, phase) point = cells (of 8) whose interval is below / above 0.

Anatomy: delay and the counters of `ctm.simulate` (blocked_s, green_A, switches, switchins_A_Sred, s_full_s, upstream, left), and from each run's trace (t, phase, green, occupancy, A amount, B amount):
- A_h1 = seconds with t mod 60 in [0, 10) and A green (the first half of the S-green window), A_h2 = seconds with t mod 60 in [10, 20) and A green; share h2 = A_h2 / (A_h1 + A_h2).
- from spies on `oracle_pick` and `count_pick` at the same decision times: pick, the oracle's crossing counts got[A], got[B], the count rule's estimates est[A], est[B], and the state at the decision (S occupancy, A amount, B amount, S green).
- Decision disagreement = a decision time where g★'s pick and gd's pick differ (each rule's own run, paired by seed); r = t mod 60.

## Hypotheses (fixed now)
### G: the gcd law and phase-averaged evaluation
- **G1 cycle-generalised divisor rule.** For each cycle C ∈ {50, 60, 75}: the across-phase range of the pooled mean Δdelay(g1) at the dividing grid is at least 3× the range at the low-gcd grid — C 60: both Δ 30 and Δ 20 ≥ 3 × Δ 25; C 50: Δ 25 ≥ 3 × Δ 15; C 75: Δ 25 ≥ 3 × Δ 20 — and each low-gcd grid (C 60 Δ 25, C 50 Δ 15, C 75 Δ 20) has range < 12,000 veh·s.
- **G2 gcd dose–response at C 60.** Over Δ ∈ {10, 12, 15, 20, 25, 30} (g = 10, 12, 15, 20, 5, 30): every grid with g ≥ 20 (Δ 20, Δ 30) has range ≥ 25,000 veh·s; every grid with g ≤ 15 (Δ 10, Δ 12, Δ 15, Δ 25) has range < 20,000 veh·s; and the Spearman rank correlation between g and range over the six grids is ≥ 0.8.
- **G3 the 1 s lattice.** At (C 60, Δ 20) the 1 s-lattice across-phase range is ≥ 1.5 × the 5 s-lattice (phases 0, 5, 10, 15) range of gridphase at ℓ 0 (23.4k), i.e. ≥ 35,100 veh·s; and both the maximum and the minimum of the 1 s-lattice phase map occur at phases outside {0, 5, 10, 15}.
- **G4 phase averaging removes the penalty's gains.** Over all 12 (C, Δ) classes, the phase-averaged mean Δdelay(g1) is ≥ −4,000 veh·s (no gain survives averaging); and at ≥ 4 of the 12 classes some single phase has pooled mean ≤ −12,000 veh·s.
- **G5 the count look-ahead's sign is alignment-free where the penalty's is not.** At C 60: (a) at Δ 20 (1 s lattice, 20 phases) gd has n_loss = 0 and n_gain ≥ 4 at every phase; (b) at Δ 25, n_loss = 0 at every phase; (c) at Δ 30 the sign is phase-bound: some phase n_gain ≤ 2 and some phase n_gain ≥ 6; (d) the phase-averaged mean Δdelay(gd) at Δ 20 is ≤ −8,000 veh·s.
- **G6 the gcd-15 exception.** At (C 75, Δ 30) (g 15, L 5) the across-phase range is ≥ 25,000 veh·s, while at the same g 15 in C 60 (Δ 15, L 4) it is < 20,000: g alone does not fix the amplitude; the cycle's red length (55 s against 40 s) also matters.

### A: L4 anatomy at (C 60, Δ 20, phase 10, ℓ 0)
- **A1 replication on fresh seeds.** gd has n_loss = 0 and n_gain = 8; g★'s 95 % interval lies above 0 in ≥ 2 of the 4 one_block cells.
- **A2 the oracle cedes the first half of the S-green window.** Over the 4 one_block cells: A_h1 of g★ is smaller than A_h1 of gd in ≥ 3 of 4 cells, mean gap ≤ −15 s; and the second-half share h2 of g★ is larger than that of gd in ≥ 3 of 4 cells.
- **A3 the disagreement sits at the pre-green decision.** Pooled over the 4 one_block cells: (a) decisions at r = 50 make up ≥ 40 % of all g★–gd decision disagreements; (b) at r = 50 disagreements g★ keeps B while gd picks A ≥ 1.5× as often as the reverse; (c) at those points the S link is near full: mean S occupancy ≥ 4.0 and ≥ 60 % have occupancy ≥ 4.0.
- **A4 the one-slot window undervalues A at r = 50.** At those g★-keeps-B / gd-picks-A r = 50 decisions: g★'s crossing count got[A] is below gd's estimate est[A] in ≥ 3 of 4 cells; pooled got[A] ≤ 4.5, pooled est[A] ≥ 6.5, and gd's est[B] < est[A] in ≥ 3 of 4 cells.
- **A5 cutting blocked green more does not lower delay.** Over the 4 one_block cells: g★'s blocked_s is lower than gd's in ≥ 3 of 4 cells; g★'s green_A is lower than gd's in ≥ 3 of 4 cells; and g★'s delay is higher than gd's in ≥ 3 of 4 cells.
- **A6 the phase-0 control.** At phase 0: (a) A_h1 = A_h2 for every rule in every cell (a decision falls on the green onset, so the window is symmetric); (b) the mean over the 4 one_block cells of delay(g★) − delay(gd) is ≤ 3,000 veh·s at phase 0 and ≥ 4,000 veh·s at phase 10.

Claude's expectation, written now: all twelve hold on the fresh seeds, because each threshold is set from the 16-seed (sweep) and 20-seed (anatomy) pilot named in Threats. The closest calls are G4 (pilot phase-averaged mean −2.0k against the −4k floor), G1's low-gcd ranges at C 50 (9.6k against 12k) and C 75 (6.5k against 12k), and A1 (pilot 3 of 4 one_block losses; need ≥ 2).

## Reading
| outcome | reading within this model |
| --- | --- |
| G1 holds | the 60 s cycle is not special: in three cycles the phase locking tracks gcd(Δ, C) — grids that divide the cycle are locked, low-gcd grids average out |
| G1 fails | phase locking is a property of one cycle or of the 60 s signal, not of gcd(Δ, C) |
| G2 holds | at C 60 the spread grows with gcd(Δ, C) across six intervals, from 2–11k at g ≤ 15 to 40–61k at g ≥ 20 |
| G3 holds | the 5 s lattice understated the spread; the extremes sit between its phases |
| G4 holds | single-phase penalty gains are alignment artefacts: averaged over the full lattice the penalty does not gain at any of the 12 classes |
| G5 holds | the count look-ahead's sign is set by something other than the coset (its Δ 20 gain persists at every phase and in the phase average), while at Δ 30 it too is phase-bound |
| G6 holds | gcd is necessary but not sufficient for the amplitude: the red length of the cycle shifts it |
| A1–A5 hold | at phase 10 the oracle cedes the first half of the S-green window: at the pre-green decision it counts about 3 A-crossings in a slot that reaches only 10 s into the green, keeps B, while gd's room estimate (adding Q × green seconds) picks A; it cuts more blocked green and serves fewer vehicles |
| A6 holds | the asymmetry is a property of the phase-10 grid (no decision at the green onset), not of the oracle rule |
| A1 fails | the L4 failure does not replicate on fresh seeds |
| A2–A5 fail | the first-half reading is wrong; the state-level cause is elsewhere (record what the counters show) |

## Tests before running
1. With no new rule and phase 0, `ctm.simulate` reproduces `../../20261225/timing/fingerprint_before.txt`.
2. Decision times: for each (Δ, phase) used, a spy on `oracle_pick` sees exactly t > 0 with (t − phase) mod Δ = 0.
3. Cosets: for each (C, Δ) of the design and phase p, the residues {t mod C} of the decision times over one lcm(Δ, C) period number L = C / gcd(Δ, C) and equal {p + j·g mod C}; and phases 0, 2, … give g distinct cosets.
4. Size and seeds: 136 phase points, 1,088 conditions, 108,480 runs; seeds 1720–1759 overlap no earlier range.
5. Replication: at (C 60, Δ 20, phase 0, ℓ 0), cell one_block 650 p 0.5 on gridphase seeds 1600–1659, d_delay(g1) equals the matching row of `../gridphase/contrasts.csv` within 0.001.
6. Each rule runs a short condition at each cycle and conserves vehicles (left > 0, wait > 0).
7. Anatomy trace: on one seed at (20, 10, 0), A_h1 + A_h2 equals the 600 green seconds of the S-green window and matches a direct count from the trace.

## Threats
- The plan was written after a 16-seed pilot (seeds 1700–1715) on the same sweep grid and a 20-seed pilot (seeds 1700–1719) on the two anatomy points; fresh seeds 1720–1759 guard only against noise, and the thresholds are set close to the pilot pattern. G6 and the G1/G2/G4 thresholds come from those pilot values.
- Only ℓ 0; gridphase covered ℓ 0 and 4 at C 60 only. Green is fixed at 20 s, so cycle and red length move together (C 50: red 30; C 75: red 55); G6 is the one entry that speaks to both.
- The 2 s lattice uses even offsets only; odd offsets are sampled at C 60 Δ 20 only.
- Phase-averaged means are lattice means (uniform), one weight per sampled phase.
- n_gain and n_loss are coarse (0–8); the pooled mean mixes scenarios and demands.
- Anatomy: A_h1 and h2 count decision-time choices, not crossings; the step from "more A green in the first half" to lower delay is an association over 4 cells, not an intervention. The spies read the two rules' own runs, paired by seed and decision time; a pick difference does not say which pick was right.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results, and anything else is labelled exploratory.
