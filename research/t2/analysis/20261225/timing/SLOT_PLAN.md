# Why does the decision interval decide whether the penalty helps? — plan fixed before running (2026-12-25)

Status: PROPOSED. Not run, no code written for it yet. Follows `RATIO_RESULTS.md` (2ef4d6a), requested by the user. Synthetic, uncalibrated. Derivation and plan by Claude.

## Where this comes from
At green 20 s, red 40 s on a 5-cell short link, the penalty g1 almost never beat skip-only g0 at 10 s decisions (0–3 of 8 cells at any lost time), beat it in 6–8 of 8 cells at 20 s decisions even with no lost time, and at 15 s won more as lost time grew (`RATIO_RESULTS.md`). No law in ℓ/Δ, Δ − ℓ, ℓ or Δ alone fitted. This plan derives a mechanism for the decision interval from the model and tests it. It was written after seeing those results; seeds, intervals and one rule are new.

## Derivation: commitment to a slot
A decision holds for one slot of Δ s. The skip test looks only at the decision instant: it lets the controller choose A if the head vehicle can enter now.

Suppose the controller chooses A while the short link S is red and has room for r vehicles (N = 1 veh/cell, so r ≤ L = 5). A share p of A's vehicles go to S, so S fills at up to pQ veh/s. Under FIFO the first S-bound vehicle that finds no room stops the whole lane, so after about

 t_b = r / (pQ)

seconds of green, A can send nothing more. Neither can B, because B is red. The controller does not look again until the slot ends, so the slot's green after t_b is lost:

 b = max(0, Δ − ℓ_sw − t_b),

where ℓ_sw = ℓ if the decision was a switch and 0 otherwise. For a fixed state, b grows one second per second of Δ once Δ > ℓ_sw + t_b. Choosing B instead gives min(Δ − ℓ_sw', q_B/Q) seconds of useful green.

So the better pick in a given state depends on Δ, on ℓ only through which pick is a switch, on the room r and on p. This is why no single combination of ℓ and Δ fitted: the comparison is per state and per current phase.

- With short slots, b is small or zero, so passing up A only gives away its useful head t_b. The penalty's caution then costs more than it saves.
- With long slots, b grows, so avoiding a nearly full S pays. The penalty, which weighs S's occupancy 4× (5-cell link), avoids A exactly when r is small.

Numbers from the model: an empty S (r = 5) blocks after t_b = 20 s at p = 0.5 (pQ = 0.25) and 13.3 s at p = 0.75 (pQ = 0.375); one free cell blocks after 4 s and 2.7 s.

The derivation has no fitted constant. It can be computed exactly in the CTM. At each decision point, copy the state, run the slot forward once with A and once with B (lost time charged where the pick is a switch, signals as scheduled, no new arrivals), and count vehicles that cross the stopline. The pick with more crossings is the **one-slot oracle**'s pick, with ties going to the current phase. It is a measuring device built from the derivation, not a proposed controller.

## Predictions
- **H1 (the oracle explains the sign).** At decision points where g0 and g1 disagree, let m be the share where g1's pick equals the oracle's, pooled over seeds within a combination. Measured in the g0 runs. Where g1 wins, m > 0.5; where g1 loses, m < 0.5.
- **H2 (acting on it).** A controller g★ that takes the oracle's pick (same skip test and lost time) should beat g0 wherever g1 does.
- **H3 (more loss with longer slots).** g0's disagreement with the oracle while S is red rises with Δ, and so does g1's advantage.
- **H4 (the share p).** A larger p gives a shorter t_b. So in the p = 0.75 cells the gain should start at a shorter Δ than in the p = 0.5 cells.

## Run
Decision intervals Δ = 10, 12, 14, 16, 18, 20, 25, 30 s, each with ℓ = 0 and 4 s (16 points). 12, 14, 16, 18 and 25 s do not divide the 60 s downstream cycle.

Fixed: shared lane (`fifo`), short link 5 cells, green 20 s, red 40 s, decision phase 0, `entry` send test. The same 8 demand cells (`one_block`, `two_block` × 650, 700 veh/h × p 0.5, 0.75). Rules: g0 (with g1 and the oracle evaluated as shadows), g1 (with the oracle as shadow), g★. Seeds 1300–1359 (60, new).

16 points × 8 cells × 3 rules × 60 seeds = 23,040 runs. The oracle makes each run about three times as long, so roughly 30 minutes on 4 processes. That is an estimate.

## Measures
- Δdelay(r) = delay(r) − delay(g0) for r = g1, g★, paired over seeds, 95 % percentile bootstrap (2,000 resamples). n_gain(r) = cells (of 8) whose interval is below 0; n_loss(r) = above 0.
- m: in g0 runs, the oracle-agreement share of g1 at g0–g1 disagreements (H1).
- e: in g0 runs, the share of decision points during S red where g0's pick differs from the oracle's (H3).

## Hypotheses (fixed now)
- **J0 anchor (replication).** n_gain(g1) ≥ 4 at (Δ 20, ℓ 0), and n_gain(g1) ≤ 1 at (Δ 10, ℓ 0).
- **J1 oracle sign.** Among (point, cell) combinations whose g1 interval excludes 0, sign(m − 0.5) matches the outcome (m > 0.5 with a gain, m < 0.5 with a loss) in at least 80 %. Untestable if fewer than 20 combinations exclude 0.
- **J2 acting on it.** At every point where n_gain(g1) ≥ 4, n_gain(g★) ≥ n_gain(g1) − 1. Untestable if fewer than 2 such points.
- **J3 monotone in Δ.** At each ℓ, over Δ = 10–20 s:
  - (a) n_gain(g1) does not fall by more than 1 from one Δ to the next.
  - (b) e, averaged over the 8 cells, does not fall by more than 0.02 from one Δ to the next.
- **J4 share p.** For each of the 4 (scenario, vph) pairs and each ℓ, compare Δ_min, the smallest Δ at which g1 has a gain. Δ_min for p = 0.75 ≤ Δ_min for p = 0.5 in at least 6 of the 8 comparisons. Where no Δ gives a gain, Δ_min counts as above 30.

Claude's expectation, written now: J0, J1 and J3 hold; J2 probably holds; J4 is uncertain, because p also changes how much traffic S takes overall.

## Reading
| outcome | reading within this model |
| --- | --- |
| J0 fails | the anchor did not reappear; nothing else is interpreted |
| J1 and J2 hold | the gain comes from avoiding green committed to a lane that will block within the slot; Δ matters because it sets how long a committed slot lasts |
| J1 holds, J2 fails | the one-slot comparison says which rule's picks are right, but acting on it slot by slot is not enough (effects across slots) |
| J1 fails | one-slot commitment is not why the decision interval matters |
| J3 fails | the effect of Δ is not monotone; 15–20 s would be a special range |
| J4 holds / fails | the block time r/(pQ) does / does not order where the gain starts |

## Tests before running
1. With the oracle off, `ctm.simulate` reproduces `fingerprint_before.txt`.
2. Turning the oracle on as a shadow changes nothing in the run (same outputs as without it).
3. On a built state (S red and full, B queued, current phase B), the oracle picks B; with S empty and green, A queued and B empty, it picks A.
4. The rollout charges ℓ only when the pick is a switch, keeps any lost time still running, and does not touch the live state.
5. The point (Δ 15, ℓ 4) builds the same junction and runs as the ratio test's (4, 15) for the same seed.
6. 23,040 runs in the condition list; seeds 1300–1359 overlap no earlier seeds.

## Threats
- Hypotheses written after the ratio results; fresh seeds guard only against noise.
- The oracle looks one slot ahead and ignores arrivals during the slot. A gain that works across slots would not show in J1.
- Crossings over one slot are not delay; a pick can cross more now and leave a worse state.
- n_gain is coarse (0–8). One green/red setting and one link length.
- One toy junction; Bernoulli demand; empty start; 1800 s; `fifo` only. Code and analysis by Claude, not independently reproduced. Nothing here is about real roads.

No parameter is changed after seeing results. Anything else is labelled exploratory.
