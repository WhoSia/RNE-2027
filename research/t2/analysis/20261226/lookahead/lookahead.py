"""Runner for PLAN.md (look-ahead test, 2026-12-26; plan committed before this code and the run, 138c1e4).

    python lookahead.py [processes]     (writes runs.csv and contrasts.csv here)
"""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1400, 1460)
SLOTS, LOSTS, REDS, GREEN = (10, 15, 20), (0, 6), (40, 60), 20
RULES = ("g0", "g1", "oracle", "gd", "gd0")
KEYS = ("delay", "blocked_s", "switches", "left")


def conditions():
    return [(*c, slot, lost, red) for c in tm.cells() for slot in SLOTS for lost in LOSTS for red in REDS]


def condition(cond):
    scenario, vph, p, slot, lost, red = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "slot_s": slot, "lost_s": lost, "green_s": GREEN,
            "red_s": red, "short_cells": tm.SHORT, "phase_s": 0, "lane": "fifo"}
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    j = tm.junction("fifo", scenario, (GREEN, red), 0)
    res = {}
    for seed in SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for rule in RULES:
            o = ctm.simulate(rule, slot, j, arr, dests, lost=lost, test="entry")
            o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
            res.setdefault(rule, []).append({k: o[k] for k in KEYS})
    runs = []
    for rule, rows in res.items():
        r = {**head, "rule": rule}
        r.update({k: round(tm.mean([x[k] for x in rows]), 4) for k in KEYS})
        runs.append(r)
    cons = []
    for rule in RULES[1:]:
        con = {**head, "rule": rule}
        for key in ("delay", "blocked_s", "switches"):
            d = [a[key] - b[key] for a, b in zip(res[rule], res["g0"])]
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(tm.mean(d), 3), round(lo, 3), round(hi, 3)
        cons.append(con)
    return runs, cons


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    ab.write(HERE / "runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
