# Does removing blocked green reduce total waiting? — plan fixed before running (2026-12-24)

Status: PROPOSED. Designed after seeing `../pressure/RESULTS.md`, so the hypothesis is not independent of that run; the seeds here (100–199) are new. Synthetic, uncalibrated.

## Question
When a signal rule spends less green on an approach whose downstream link is full, does total waiting fall?

## Why the first run cannot answer it
`normalized` and `gregoire` change two things at once: they skip a full link, and they also penalise a partly filled short link (3 of 5 cells weighs like 12 of 20 queued vehicles). `linear_skip` isolates the first: it is `linear`, except that if the chosen link is full and the other approach can send, it serves the other.

## Factors
demand 400, 500, 600, 700 veh/h per approach · short link 5 or 10 cells · one or two blocked links · lost time 0 or 4 s · slot 5, 10, 15, 20, 30, 60 s. Model otherwise as in `../pressure`.

## Fair baseline
The first run compared tuned-nothing with tuned-nothing. Here every family is tuned on seeds 100–119 and compared on seeds 150–199: fixed plans over greens {10, 20, 30, 40, 50}² s, adaptive rules over the six slots.

## Measures
Per condition and slot, against `linear` on the same seeds: change in blocked green seconds, change in total waiting (95 % paired bootstrap). A **counterexample** is: blocked green falls and total waiting rises with an interval above 0.

## Predictions
1. `linear_skip` never increases mean blocked green, and is a counterexample in fewer than a quarter of condition–slot cells.
2. `normalized` and `gregoire` give more counterexamples than `linear_skip`, mostly with the 5-cell link and demand ≤ 500.
3. After tuning, a fixed plan beats the best adaptive rule in most conditions at 4 s lost time, and not at 0 s.
