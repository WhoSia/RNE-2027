"""Why lost time favours the penalty. See MECH_PLAN.md (committed before this code and the run, 0f31524).

Run: python mech.py [processes]   (writes mech_runs.csv and mech_contrasts.csv here)
"""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ctm  # noqa: E402
import heavy  # noqa: E402

base = heavy.base
SEEDS = range(600, 680)
SLOT, LOST = 15, 6
MODES = ("both", "into_A", "into_B", "none")
RULES = ("g0", "g1")
KEYS = ("delay", "upstream", "blocked_s", "switches", "switchins_A", "futile_A", "switchins_A_Sred",
        "green_A", "green_B", "left")


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    p, scenario, vph = cond
    head = {"p": p, "scenario": scenario, "short_cells": heavy.SHORT, "vph": vph, "lost_s": LOST, "slot_s": SLOT}
    js = {lane: heavy.junction(lane, scenario) for lane in heavy.LANES}
    prof = {lane: {k: ctm.free_flow_profile(j, k) for k in (ctm.S, ctm.T, ctm.B)} for lane, j in js.items()}
    res = {}
    for seed in SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for lane, mode, rule in product(heavy.LANES, MODES, RULES):
            o = ctm.simulate(rule, SLOT, js[lane], arr, dests, lost=LOST, test="entry", lost_mode=mode)
            o["delay"] = ctm.delay(o["wait"], js[lane], arr, dests, profiles=prof[lane])
            o["sred_share"] = o["switchins_A_Sred"] / max(1.0, o["switchins_A"])
            res.setdefault((lane, mode, rule), []).append({k: o[k] for k in KEYS + ("sred_share",)})
    runs = []
    for (lane, mode, rule), rows in res.items():
        r = {**head, "lane": lane, "lost_mode": mode, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 3) for k in rows[0]})
        runs.append(r)
    cons = []
    for lane, mode in product(heavy.LANES, MODES):
        con = {**head, "lane": lane, "lost_mode": mode}
        for key in ("delay", "upstream", "futile_A", "green_A", "sred_share", "switches", "blocked_s"):
            d = [a[key] - b[key] for a, b in zip(res[lane, mode, "g1"], res[lane, mode, "g0"])]
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 3), round(lo, 3), round(hi, 3)
        cons.append(con)
    return runs, cons


def conditions():
    return list(product((0.75, 0.5), ("one_block", "two_block"), (600, 650, 700, 750)))


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    heavy.ab.write(HERE / "mech_runs.csv", [r for rs, _ in out for r in rs])
    heavy.ab.write(HERE / "mech_contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
