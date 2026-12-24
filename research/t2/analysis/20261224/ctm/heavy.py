"""Heavy demand on the shared lane. See HEAVY_PLAN.md (committed before this code and the run, 040bec7).

Run: python heavy.py [processes]   (writes heavy_runs.csv and heavy_contrasts.csv here)
"""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shared_lane"))
import ctm  # noqa: E402
import shared_lane as sl  # noqa: E402

ab, base = sl.ab, sl.base
SEEDS = range(500, 580)
SLOT, SHORT = 15, 5
RULES = ("g0", "g0.5", "g1", "g1.5")
LANES = ("fifo", "bypass")
KEYS = ("delay", "upstream", "blocked_s", "behind_s", "switches", "left")


def inputs(seed, vph, p):
    return ab.demand(seed, vph), [ctm.S if x < p else ctm.T for x in sl.dest_draws(seed)]


def junction(lane, scenario):
    if lane == "fifo":
        return ctm.scenario(scenario, SHORT)
    return ctm.scenario(scenario, SHORT, pocket=ctm.CU, shared_stopline=True)


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    p, scenario, vph, lost = cond
    head = {"p": p, "scenario": scenario, "short_cells": SHORT, "vph": vph, "lost_s": lost, "slot_s": SLOT}
    js = {lane: junction(lane, scenario) for lane in LANES}
    prof = {lane: {k: ctm.free_flow_profile(j, k) for k in (ctm.S, ctm.T, ctm.B)} for lane, j in js.items()}
    res = {}
    for seed in SEEDS:
        arr, dests = inputs(seed, vph, p)
        for lane, rule in product(LANES, RULES):
            o = ctm.simulate(rule, SLOT, js[lane], arr, dests, lost=lost, test="entry")
            o["delay"] = ctm.delay(o["wait"], js[lane], arr, dests, profiles=prof[lane])
            res.setdefault((lane, rule), []).append({k: o[k] for k in KEYS})
    runs = []
    for (lane, rule), rows in res.items():
        r = {**head, "lane": lane, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 2) for k in KEYS})
        runs.append(r)

    def ci(d):
        lo, hi = base.boot_ci(d, resamples=2000)
        return round(mean(d), 1), round(lo, 1), round(hi, 1)

    con = dict(head)
    for key, tag in (("delay", ""), ("upstream", "up_"), ("switches", "sw_"), ("blocked_s", "bl_")):
        delta = {}
        for lane in LANES:
            delta[lane] = [a[key] - b[key] for a, b in zip(res[lane, "g1"], res[lane, "g0"])]
            con[f"{tag}d_{lane}"], con[f"{tag}d_{lane}_lo"], con[f"{tag}d_{lane}_hi"] = ci(delta[lane])
        con[f"{tag}I"], con[f"{tag}I_lo"], con[f"{tag}I_hi"] = ci([f - b for f, b in zip(delta["fifo"], delta["bypass"])])
    con["behind_g0_fifo"] = round(mean([x["behind_s"] for x in res["fifo", "g0"]]), 2)
    con["lanes_identical"] = int(all(abs(a[k] - b[k]) < 1e-6 for r in RULES
                                     for a, b in zip(res["fifo", r], res["bypass", r]) for k in KEYS if k != "behind_s"))
    return runs, con


def conditions():
    main = list(product((0.75, 0.5), ("one_block", "two_block"), (600, 650, 700, 750), (0, 2, 4, 6)))
    control = list(product((1.0,), ("one_block", "two_block"), (600, 650, 700, 750), (0, 4)))
    return main + control


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    ab.write(HERE / "heavy_runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "heavy_contrasts.csv", [c for _, c in out])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
