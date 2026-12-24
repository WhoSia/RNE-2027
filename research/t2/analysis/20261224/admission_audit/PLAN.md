# Admission predicate sensitivity — GPT audit of cee9812 (2026-12-24)

Separate from Claude's frozen shared-lane experiment; do not change its implementation or predictions. Source: shared_lane/PLAN.md, shared_lane/shared_lane.py, receiving_cells_v15.py at cee9812. No physical or road experiment.

## Question
The selector calls a link sendable if total occupancy < capacity; discharge additionally requires cell 0 empty. Does replacing the former proxy with the actual stopline admission predicate change the penalty comparison or blocked-green metric? This is an information/implementation sensitivity, not a claim of controller superiority. Also separate integral of all in-system vehicles from upstream-only residence.

## Frozen design
- paired conditions: p=.5,.75; one_block/two_block; short=5; demand 400/500; lost=0/4; FIFO/bypass; slot=15 s (32 cells).
- fresh seeds 450–461 inclusive, same demand and destination draws for legacy and entry-exact variants; g0 and g1 only. 1,536 runs.
- selector differs solely in can_send predicate: legacy len(link)<capacity, exact cell 0 absent. No additional knowledge of future, no change to weights or discharge. Retain originals unchanged.
- Count decision-epoch false positives (legacy can_send, exact cannot), action mismatch on each legacy trajectory (counterfactual one decision, not rollout), and paired differences in wait, upstream, blocked_s and behind_s.
- Main descriptive contrast: (g1−g0) exact versus legacy, same seed and cell. Report sign flips of cell mean, magnitude and individual counterexamples; no multiplicity-adjusted inference, no independent-cell claim. Prediction: at least one false positive and at least one action disagreement, but direction of effect unknown. If none, report negative result.
- Control: two-cell link with cell 0 occupied and cell 1 empty; predicate must disagree; full and empty controls must agree. Legacy results must equal frozen simulator on representative cases. Tests before batch.
- Do not run or alter Claude's large experiment. If parity fails, stop. Primary output separate CSV and results; no change to decision pointer.
