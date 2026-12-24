# Does the occupancy penalty pay when a full link blocks other movements? — plan fixed before running (2026-12-24)

Status: PROPOSED. Not run. No simulator code changed. Synthetic, uncalibrated. Follows `../penalty_rhythm/RESULTS.md` and study note 3 (Daganzo 1998, Transportation Science 32(1), 3–11) in the 2026-12-24 R&E log. Designed after seeing the earlier runs, so the hypothesis is not independent of them; the seeds (300–399) are new.

## Question
Narrowed T2 question: does reducing green that cannot be used (blocked green) also reduce total waiting? So far, in this model, skipping a full link helped and the storage-scaled occupancy penalty hurt (`../penalty_rhythm`, part A).

Claim C1 (current, tested only where blocking stays local): the penalty only costs, because a full link blocks nobody but its own approach.

Claim C2 (to test, Claude's reading of Daganzo 1998, not his result): spillback is worth preventing when the queue that backs up blocks other flows. So the penalty may pay where a full link also stops vehicles that are going elsewhere.

## Why the current model cannot answer it
Read from the code (`receiving_cells_v15.py`, `pressure/pressure_experiment.py`): each approach has its own upstream queue and its own receiving link; `accept` refuses entry at the stopline when cell 0 is taken, so no vehicle stands in the junction and a full link stops only its own approach. C2's mechanism never occurs.

## Geometry
Same junction as `../blocked_green`: two conflicting one-lane approaches A and B, one signal, saturation headway 2 s, upstream storage C_u = 20 (vehicles beyond it wait outside and count as waiting), 1800 s, empty start. `receiving_cells_v15.ReceivingCells` is reused unchanged.

Approach A now carries two movements in one lane:
- A→S: into the short link S (5 or 10 cells, downstream green 20 of 60 s, offset 0), the link that fills.
- A→T: into an open link T (20 cells, downstream green 60 of 60 s).

Approach B is as before: `one_block` sends it to a 20-cell open link; `two_block` sends it to its own short link (same cells as S, green 20 of 60 s, offset 30 s). B is not shared.

Each A arrival is bound for S with probability p, for T otherwise. Draws come from their own stream (`random.Random(f"dest:{seed}")`, one uniform per A arrival, S if below p), so destinations are identical across rules and lane types, and nested across p.

## Lane types (the manipulation)
- `fifo`: one queue in arrival order. Only the front vehicle may leave. If its link refuses entry, no A vehicle moves that second, including A→T vehicles behind it. This is the kind of blocking in the paper's Fig. 4 example as described in its text (through traffic held in an exit queue; the figure itself was not seen).
- `bypass`: same single server and 2 s headway, but the server takes the earliest vehicle among the first C_u in A's queue whose link accepts. Capacity is unchanged; only head-of-line blocking is removed. It is an idealised turn pocket that holds the whole stored queue.

At p = 1 the two are the same model, and both must equal the current `one_block`/`two_block` model.

## Rules
Decision every `slot` seconds, lost time on each switch. For approach a with movements k, q_{a,k} = number of a's vehicles bound for k among its first C_u queued, f_k = (C_u / C_k)^g:

weight(a) = Σ_k max(q_{a,k} − f_k · occupied_k, 0)

- `linear`: g = 0, no skip (reference for blocked green only).
- `g0`, `g0.5`, `g1`, `g1.5`: weight as above, with skip. g0 is `linear_skip`, g1 is `normalized` at p = 1.
- `queue_only`: weight = min(Q_a, C_u), with skip.

"Can send" means: `fifo`, the front vehicle's link is not full; `bypass`, some vehicle among the first C_u has a link that is not full. Skip: if the chosen approach cannot send and the other can, serve the other. Ties as before: can send, then current phase.

The controller knows each queued vehicle's destination. That favours the penalty (best case); see threats.

## Factors
lane `fifo`, `bypass` · p 1.0, 0.75, 0.5, 0.25 · scenario `one_block`, `two_block` · short link 5 or 10 cells · demand 400, 500, 600, 700 veh/h per approach (A total) · lost time 0 or 4 s · slots 5, 15, 30, 60 s · downstream periodic only. 256 conditions.

Seeds: slot tuned on 300–319 separately for each rule, lane and condition; compared on 350–399 (50 seeds). Arrivals from `ablation.demand(seed, vph)`, unchanged.

Cost estimate: about 430,000 runs. The existing code takes 13 ms per run on this machine, so roughly one to two hours on two processes. Not yet timed for the new code.

## Measures
Per run:
- total waiting, vehicle-seconds (upstream + outside + on links, as before) — primary
- upstream-only waiting (link occupancy left out) — sensitivity, because the primary counts moving vehicles on links
- blocked green seconds: A or B green, ready, headway met, queue present, entry refused
- blocked-behind seconds (new, `fifo` only): blocked green seconds on A in which some vehicle among A's first C_u, behind the front, is bound for a link that would accept it. This is the C2 mechanism; zero in `bypass` by construction.
- throughput: vehicles that left the links by 1800 s, and vehicles that crossed the stopline
- waiting by movement: A→S, A→T, B

Contrasts, paired over test seeds, each rule at its tuned slot:
- Δ = wait(g1) − wait(g0), per lane type
- I = Δ_fifo − Δ_bypass (same seeds, same destinations). I < 0 means blocking makes the penalty relatively better.

Intervals: 95 % percentile bootstrap over seeds, 2,000 resamples (as `../penalty_rhythm`). Cells share seeds and are not independent; results are counts of cells, not combined p-values. All-slot results are reported as well.

## Focus set and validity gate
Focus set: short link 5 cells, demand 400 and 500, p 0.5 and 0.75, both scenarios, both lost times: 16 cells. This matches the earlier focus (5 cells, ≤ 500), where the penalty hurt most.

Gate: a focus cell counts toward P2 and P3 only if mean blocked-behind seconds under `fifo`, rule g0, is at least 10 s per run. Excluded cells are listed. If fewer than 9 of 16 pass, the run does not test C2; report that and redesign (higher p or demand) under a new plan.

## Predictions
P0 (control, must hold or stop): at p = 1, `fifo` and `bypass` give identical results for every rule and seed; g0 and g1 reproduce `penalty_rhythm.simulate(..., "periodic", seed)` and `linear` reproduces `ablation.simulate`. At p = 1, Δ is positive with the 5-cell link, as before.

P1 (mechanism present): under `fifo` with p < 1, blocked-behind seconds under g0 pass the gate in at least 9 of 16 focus cells.

P2 (main): among gated focus cells, I has its interval below 0 in a majority.

P3 (boundary): in at least one gated focus cell, Δ_fifo has its interval below 0, i.e. the penalty beats skip-only outright.

P4 (secondary): under `fifo`, waiting is no longer increasing in g (0, 0.5, 1, 1.5) in most gated focus cells.

## What each outcome would mean
| outcome | reading within this model |
| --- | --- |
| P0 fails | implementation error; no result is interpreted |
| P1 fails | the shared lane rarely blocks anyone here; C2 untested, not refuted |
| P2 and P3 hold | C1 holds only where blocking is local; the penalty can pay when a full link blocks other movements |
| P2 holds, P3 fails | blocking narrows the penalty's cost but skip-only stays at least as good; the answer to the narrowed question is unchanged |
| P2 fails (I ≥ 0 or unclear in most gated cells) | C2 is not supported; C1 extends to shared lanes in this model |

P2 and P3 are judged on total waiting. If the sensitivity measure (upstream-only) disagrees in sign in more than a quarter of gated focus cells, that is reported next to the verdict.

## Tests before running
1. p = 1 equality with the existing code (P0), on a few seeds.
2. Vehicle conservation per movement.
3. Blocked-behind seconds are always 0 in `bypass`.
4. A hand-built case: front vehicle bound for a full S, A→T vehicle behind it; `fifo` holds both, `bypass` serves the A→T vehicle.
5. Destination draws identical across rules and lane types, and nested across p.

## Threats to validity
- Built after seeing the earlier results, on Claude's reading of the paper; only the seeds are fresh.
- Daganzo's own mechanism needs route choice, which T2 still lacks. A positive result here is about head-of-line blocking, not his paradox, and cannot be cited as confirming him.
- Destinations known to the controller (best case for the penalty). Real detectors give counts or turning ratios.
- `fifo` and `bypass` are two extremes; real turn pockets are short and fill.
- No vehicle stands in the junction, so a full link never blocks the cross street (box blocking and gridlock are out of scope).
- The primary measure counts vehicles moving on links as waiting; a rule that admits fewer vehicles looks better on it. Upstream-only waiting is reported for this reason.
- Empty start and a 1800 s horizon; vehicles still queued at the end are counted only up to 1800 s.
- One junction, Bernoulli demand, uncalibrated; cells share seeds; tuned slots on a coarse grid.
- Code and plan by Claude, not independently reproduced.

## Not in this plan
Irregular downstream cycles; seed-level bimodality and full-start versus empty-start comparison (note 3, item 4); turning-ratio estimates in place of known destinations; a token version of the shared lane for the team's hands-on experiment. Each would need its own plan.

No parameter is changed after seeing results. Any follow-up is labelled exploratory.
