"""Before/after benchmark of the rne-kernels hot-path kernels on real RNE-2027 workloads.

Every workload runs twice on the same process: with the Rust kernel enabled and with the
pure-Python paths only (``RNE_KERNELS=0`` equivalent).  Each result object is compared
exactly; ``parity`` is ``exact`` only when they are equal.

    python3 research/t2/bench_rne_kernels.py [out.csv]

The unittest row times ``python3 -m unittest discover -s research/t2 -p 'test_*.py'`` in
two subprocesses (kernel enabled vs ``RNE_KERNELS=0``) and checks that both pass.
"""
import csv
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "analysis" / "20261224" / "ctm"))
sys.path.insert(0, str(HERE / "analysis" / "20261229" / "gd20"))
sys.path.insert(0, str(HERE / "analysis" / "20261230" / "gd21"))
sys.path.insert(0, str(HERE / "analysis" / "20261230" / "gd22"))
sys.path.insert(0, str(HERE / "analysis" / "20261230" / "gd23"))

import ctm  # noqa: E402
import dual_lane_v11 as dl  # noqa: E402
import gd23  # noqa: E402
import rne_kernels  # noqa: E402
import separation_court_v11 as sc  # noqa: E402
import spatial_v10 as sv  # noqa: E402
import timed_physical_screen as tps  # noqa: E402


def _time(fn, reps):
    ts = []
    r = None
    for _ in range(reps):
        t0 = time.perf_counter()
        r = fn()
        ts.append(time.perf_counter() - t0)
    return min(ts) * 1000.0, r


def _measure(name, fn, reps=3):
    rne_kernels.set_enabled(False)
    before_ms, rb = _time(fn, max(1, reps if reps > 2 else reps))
    rne_kernels.set_enabled(True)
    after_ms, ra = _time(fn, reps)
    parity = "exact" if ra == rb else "MISMATCH"
    return {"workload": name, "before_ms": round(before_ms, 3), "after_ms": round(after_ms, 3),
            "speedup": round(before_ms / after_ms, 2), "parity": parity}


def _suite_time(env_extra):
    env = dict(os.environ)
    env.update(env_extra)
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "research/t2",
                        "-p", "test_*.py"], cwd=str(HERE.parent.parent), env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    dt = (time.perf_counter() - t0) * 1000.0
    return dt, p


def main():
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("bench.csv")
    if not rne_kernels.available():
        raise SystemExit("rne-kernels library not built: %s" % rne_kernels._load_error)
    rows = []

    # 1. CTM junction simulate (the gd-series engine)
    j = ctm.scenario("one_block", 5)
    arr_a, arr_b, dests = [], [], []
    rng = __import__("random").Random("bench-gd")
    for t in range(1800):
        a = rng.random() < 700 / 3600.0
        arr_a.append(a)
        arr_b.append(rng.random() < 700 / 3600.0)
        if a:
            dests.append(ctm.S if rng.random() < 0.75 else ctm.T)
    arrivals = list(zip(arr_a, arr_b))
    rows.append(_measure("ctm_simulate gd slot20 one_block 1800ticks",
                         lambda: ctm.simulate("gd", 20, j, arrivals, dests, lost=0, test="entry"),
                         reps=5))
    rows.append(_measure("ctm_simulate g0 slot20 one_block 1800ticks",
                         lambda: ctm.simulate("g0", 20, j, arrivals, dests, lost=0, test="entry"),
                         reps=5))
    rows.append(_measure("ctm_free_flow_profile x3 (S,T,B)",
                         lambda: [ctm.free_flow_profile(ctm.scenario("one_block", 5, 60, 0), k)
                                  for k in (ctm.S, ctm.T, ctm.B)], reps=5))
    rows.append(_measure("gd23.run_rule gdN (full call)",
                         lambda: gd23.run_rule("gdN", 3300, 20, 0, 0, "one_block", 700, 0.75), reps=3))
    rows.append(_measure("gd23.condition (3 rules x 40 seeds = 120 runs)",
                         lambda: gd23.condition((20, 0, 0, "one_block", 700, 0.75)), reps=1))

    # 2. Dual-lane cellular engine
    rows.append(_measure("dual_lane run default 1800s",
                         lambda: dl.run(), reps=3))
    c = dl.DualConfig(base=sv.Config(seed=3, duration_s=720, pocket_length_m=28.),
                      receiver_mode="cells", receiver_slots=4, through_B_share=.5,
                      downstream_green_s=30)
    stream = sv.arrivals(c.base)
    rows.append(_measure("dual_lane run cells 720s (1800vph, 4 slots)",
                         lambda: dl.run(c, stream), reps=5))
    rows.append(_measure("timed_physical_screen.experiment (384 dual_lane runs)",
                         lambda: tps.experiment(), reps=1))
    rows.append(_measure("separation_court_v11.court (150 dual_lane runs)",
                         lambda: sc.court(), reps=1))

    # 3. Canonical unittest suite (subprocess)
    before_ms, pb = _suite_time({"RNE_KERNELS": "0"})
    after_ms, pa = _suite_time({})
    parity = "exact" if (pb.returncode == 0 and pa.returncode == 0) else "MISMATCH"
    rows.append({"workload": "unittest discover research/t2 (285 tests)",
                 "before_ms": round(before_ms, 3), "after_ms": round(after_ms, 3),
                 "speedup": round(before_ms / after_ms, 2), "parity": parity})

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["workload", "before_ms", "after_ms", "speedup", "parity"])
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print("%-55s %10.3f -> %10.3f ms  %7.2fx  %s" % (
            r["workload"], r["before_ms"], r["after_ms"], r["speedup"], r["parity"]))
    print("wrote", out_path)


if __name__ == "__main__":
    main()
