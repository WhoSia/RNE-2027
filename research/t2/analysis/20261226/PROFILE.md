# Where the CTM simulator time goes — cProfile of ctm.simulate (2026-12-26)

Status: measurement only; `ctm.py` is unchanged (0 lines), and the model is synthetic and uncalibrated.

Run: `cProfile` on `ctm.simulate` at (one_block, 700 veh/h, p 0.75, C 60 green 20 red 40, Δ 20, phase 10, ℓ 0, seed 1720, horizon 1800), rules g1 (2 runs), gd at Δ 20 (2 runs), gd at Δ 30 (2 runs) and g★ (1 run). Without the profiler one run takes 145 ms (g0, g1, gd) and 440 ms (g★, which copies the state twice per decision); the profiler inflates wall time about 2.7×. Four processes give a 3.86× speedup (four conditions of 175 s single-core each took 181 s wall). This wave's three studies ran 6,400 + 21,120 + 8,960 = 36,480 runs in 23.4 minutes on 4 processes.

## g1 at Δ 20 (2 runs, 0.768 s under the profiler, 384 ms/run)

| function | calls per run | tottime | share of total | cumtime | cum share |
| --- | --- | --- | --- | --- | --- |
| `min` (builtin) | 476,492 | 0.156 s | 20.3 % | 0.156 s | 20.3 % |
| `Link.step` (ctm.py:89) | 7,200 | 0.130 s | 16.9 % | 0.368 s | 47.9 % |
| `SharedApproach.step` (ctm.py:199) | 1,800 | 0.103 s | 13.4 % | 0.268 s | 34.9 % |
| `receiving` (ctm.py:35) | 153,287 | 0.082 s | 10.7 % | 0.178 s | 23.2 % |
| `max` (builtin) | 153,646 | 0.049 s | 6.4 % | 0.049 s | 6.4 % |
| `sending` (ctm.py:39) | 155,400 | 0.048 s | 6.3 % | 0.100 s | 13.0 % |
| `sum` (builtin) | 58,855 | 0.045 s | 5.9 % | 0.064 s | 8.3 % |
| `simulate` (own) | 2 | 0.038 s | 4.9 % | 0.768 s | 100 % |
| `take_fifo` (ctm.py:107) | 36,810 | 0.024 s | 3.1 % | 0.036 s | 4.7 % |
| `push` (ctm.py:138) | 36,389 | 0.014 s | 1.8 % | 0.017 s | 2.2 % |

The gd runs at Δ 20 (0.802 s for 2 runs) and Δ 30 (0.777 s for 2 runs) repeat the same top ten within 1 %; the count rule's own choice does not enter the top ten (its queue loop visits at most 20 vehicles at at most 60 decisions per run). For g★ (1.263 s under the profiler) `oracle_pick` has cumtime 0.849 s (67.2 %), of which `copy.deepcopy` 0.148 s (11.7 %) and the two copied 20 s slot simulations; own time of `oracle_pick` is 0.025 s (2.0 %).

## Reading

The top five entries (`min`, `Link.step`, `SharedApproach.step`, `receiving`, `max`) carry 67.7 % of tottime, and the two step functions alone carry 82.8 % of cumulative time. The hot work is the per-second cell update of the three links and the shared approach — 7,200 `Link.step` calls and 476,492 `min` calls per run — and not the controller. A Rust accelerator for this hot path would replace `Link.step`, `SharedApproach.step`, `sending`, `receiving` and the synchronous step order of `ctm.simulate`, which is a port of the core model rather than a small module; with `ctm.py` held at 0 changed lines it would sit beside the verified model as a second implementation and need its own agreement proof. The repository working rule in `README.md` also records "Rust migration excluded by current user decision". The measured cost without it (145 ms per run, 27.6 runs/s on 4 processes) kept this wave at 23.4 minutes for 36,480 runs. Record: no Rust module this wave.
