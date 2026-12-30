# rne-kernels

`std`-only Rust hot-path kernels for the RNE-2027 T2 cellular and CTM simulators.
The crate builds a `cdylib` (no external crates) that `research/t2/rne_kernels.py`
loads with `ctypes`; every kernel entry point returns `0` on success and a non-zero
code otherwise, in which case the Python bridge returns `None` and the original pure
Python code runs unchanged (`RNE_KERNELS=0` forces that path everywhere).

## Kernels

| export | Python reference | coverage |
| --- | --- | --- |
| `rne_ctm_simulate` | `research/t2/analysis/20261224/ctm/ctm.py` `simulate()` | policies `linear`, `queue_only`, `g0`, `g0.5`, `g1`, `g1.5`, `gd`, `gd0`; `test` `entry`/`not_full`; all `lost_mode`s; `grid_phase`; pocket/`shared_stopline`; the gd-22 count-pick variants `N` and `P` (`variant` 1/2). `fixed`, `oracle`, `shadow`, `hold` and traced runs stay in Python. |
| `rne_ctm_free_flow_profile` | same file, `free_flow_profile()` | all three destination links, any pocket. |
| `rne_dual_lane_run` | `research/t2/dual_lane_v11.py` `run()` | untraced runs without checkpoint/resume/phase overrides: fifo receiver, cellular receiver, split receivers (`receiver_split`, `receiver_split_left_free`), lane changes (zone, windows, target gap, gap-confirmation streak), receiver closures, downstream conflict gap. Traced/checkpointed/override runs stay in Python. |

`rne_round9` is a parity helper exposing the kernel's `round(x, 9)`; `rne_struct_sizes`
lets the ctypes bridge refuse a library whose struct ABI does not match.

Parity is exact: every arithmetic step mirrors the Python evaluation order (same
operands, same left-to-right accumulation, same `min`/`max` order, CPython `round` for
the `choose` weight key), the lane draw uses a port of CPython `random.Random(seed)`
(MT19937 `init_by_array` + `genrand_res53`), and the returned counters compare equal to
the pure-Python results across `research/t2/test_rne_kernels.py`.

## Build

```
cd crates/rne-kernels
cargo build --release --offline     # target/release/librne_kernels.so
cargo test --release --offline
cargo clippy --offline --all-targets -- -D warnings
```

The bridge looks for `RNE_KERNELS_LIB` (explicit file) and then
`crates/rne-kernels/target/{release,debug}/librne_kernels.{so,dylib}` / `rne_kernels.dll`.
`target/` and `Cargo.lock` are ignored. If no host linker is installed, any C linker
driver works, e.g. `RUSTFLAGS="-C linker=<path to zig cc wrapper>" cargo build --release --offline`.

## Measured hot-path benchmark

`python3 research/t2/bench_rne_kernels.py bench.csv` (same process, kernel enabled vs
`RNE_KERNELS=0`, `parity=exact` on every row; x86_64 Linux, 2026-12-31):

| workload | before ms | after ms | speedup | parity |
| --- | ---: | ---: | ---: | --- |
| `ctm_simulate gd slot20 one_block 1800ticks` | 92.150 | 0.571 | 161.29× | exact |
| `ctm_simulate g0 slot20 one_block 1800ticks` | 94.432 | 0.632 | 149.34× | exact |
| `ctm_free_flow_profile x3 (S,T,B)` | 33.355 | 0.216 | 154.44× | exact |
| `gd23.run_rule gdN (full call)` | 114.745 | 0.936 | 122.61× | exact |
| `gd23.condition (3 rules x 40 seeds = 120 runs)` | 13689.556 | 352.602 | 38.82× | exact |
| `dual_lane run default 1800s` | 17.681 | 1.142 | 15.48× | exact |
| `dual_lane run cells 720s (1800vph, 4 slots)` | 9.231 | 0.168 | 55.07× | exact |
| `timed_physical_screen.experiment (384 dual_lane runs)` | 3590.944 | 84.367 | 42.56× | exact |
| `separation_court_v11.court (150 dual_lane runs)` | 2574.278 | 82.900 | 31.05× | exact |
| `unittest discover research/t2 (285 tests)` | 26417.071 | 17071.447 | 1.55× | exact |

The suite row includes `test_rne_kernels.py`, which deliberately runs the Python
reference too; the 276 pre-existing tests alone run 27.2 s → 12.0 s. The rest of the
suite time is legacy `spatial_v03.simulate` (kept in Python: one test file only) and the
checkpoint/phase-override runs of `route_matched_clock_screen` (Python fallback).
