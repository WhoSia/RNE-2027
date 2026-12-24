"""C2 on the CTM. See C2_PLAN.md (committed before this code and the run).

Run: python c2.py [processes]   (writes c2_runs.csv and c2_contrasts.csv here)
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
SEEDS = range(400, 450)
SLOTS = (15, 60)
RULES = ("linear", "g0", "g0.5", "g1", "g1.5")
LANES = ("fifo", "bypass")
KEYS = ("delay", "upstream", "blocked_s", "behind_s", "left")


def junction(lane, scenario, short):
    if lane == "fifo":
        return ctm.scenario(scenario, short)
    return ctm.scenario(scenario, short, pocket=ctm.CU, shared_stopline=True)


def mean(xs):
    return sum(xs) / len(xs)


def jobs():
    for lane, rule, slot in product(LANES, RULES, SLOTS):
        yield lane, "entry", rule, slot
    for lane, rule in product(LANES, ("g0", "g1")):
        yield lane, "not_full", rule, 15


def condition(cond):
    p, scenario, short, vph, lost = cond
    head = {"p": p, "scenario": scenario, "short_cells": short, "vph": vph, "lost_s": lost}
    js = {lane: junction(lane, scenario, short) for lane in LANES}
    prof = {lane: {k: ctm.free_flow_profile(j, k) for k in (ctm.S, ctm.T, ctm.B)} for lane, j in js.items()}
    res = {}
    for seed in SEEDS:
        arr = ab.demand(seed, vph)
        dests = [ctm.S if x < p else ctm.T for x in sl.dest_draws(seed)]
        for lane, test, rule, slot in jobs():
            o = ctm.simulate(rule, slot, js[lane], arr, dests, lost=lost, test=test)
            o["delay"] = ctm.delay(o["wait"], js[lane], arr, dests, profiles=prof[lane])
            res.setdefault((lane, test, rule, slot), []).append({k: o[k] for k in KEYS})
    runs = []
    for (lane, test, rule, slot), rows in res.items():
        r = {**head, "lane": lane, "send_test": test, "rule": rule, "slot_s": slot}
        r.update({k: round(mean([x[k] for x in rows]), 2) for k in KEYS})
        runs.append(r)

    def ci(d):
        lo, hi = base.boot_ci(d, resamples=2000)
        return round(mean(d), 1), round(lo, 1), round(hi, 1)

    cons = []
    for test, slot in (("entry", 15), ("entry", 60), ("not_full", 15)):
        con = {**head, "send_test": test, "slot_s": slot}
        for key, tag in (("delay", ""), ("upstream", "up_")):
            delta = {}
            for lane in LANES:
                g1 = res[lane, test, "g1", slot]
                g0 = res[lane, test, "g0", slot]
                delta[lane] = [a[key] - b[key] for a, b in zip(g1, g0)]
                con[f"{tag}d_{lane}"], con[f"{tag}d_{lane}_lo"], con[f"{tag}d_{lane}_hi"] = ci(delta[lane])
            con[f"{tag}I"], con[f"{tag}I_lo"], con[f"{tag}I_hi"] = ci(
                [f - b for f, b in zip(delta["fifo"], delta["bypass"])])
        con["behind_g0_fifo"] = round(mean([x["behind_s"] for x in res["fifo", test, "g0", slot]]), 2)
        con["blocked_g0_fifo"] = round(mean([x["blocked_s"] for x in res["fifo", test, "g0", slot]]), 2)
        con["blocked_g0_bypass"] = round(mean([x["blocked_s"] for x in res["bypass", test, "g0", slot]]), 2)
        if test == "entry":
            dose = [mean([x["delay"] for x in res["fifo", test, r, slot]]) for r in ("g0", "g0.5", "g1", "g1.5")]
            con["fifo_dose_increasing"] = int(all(b > a for a, b in zip(dose, dose[1:])))
            con["lanes_identical"] = int(all(
                abs(a[k] - b[k]) < 1e-6 for r in RULES
                for a, b in zip(res["fifo", test, r, slot], res["bypass", test, r, slot]) for k in KEYS
                if k != "behind_s"))
        cons.append(con)
    return runs, cons


def conditions():
    return list(product((1.0, 0.75, 0.5), ("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4)))


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    ab.write(HERE / "c2_runs.csv", [r for rs, _ in out for r in rs])
    rows = [c for _, cs in out for c in cs]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    ab.write(HERE / "c2_contrasts.csv", [{k: r.get(k, "") for k in keys} for r in rows])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
