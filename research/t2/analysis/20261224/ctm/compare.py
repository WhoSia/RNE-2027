"""Same-seed comparison of the CTM junction and the current shared-lane model. See PLAN.md.

Run: python compare.py [processes]   (writes runs.csv and contrasts.csv here)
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
SEEDS = range(350, 400)
SLOTS = (5, 15, 60)
RULES = ("linear", "g0", "g1")
HORIZON = 1800


def old_delay(wait, scenario, short, arrivals, dests):
    cells = {ctm.S: short, ctm.T: 20, ctm.B: short if scenario == "two_block" else 20}
    ff, n_a = 0, 0
    for t, (a, b) in enumerate(arrivals):
        if a:
            ff += min(cells[dests[n_a]], HORIZON - t)
            n_a += 1
        if b:
            ff += min(cells[ctm.B], HORIZON - t)
    return wait - ff


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    p, scenario, short, vph, lost = cond
    head = {"p": p, "scenario": scenario, "short_cells": short, "vph": vph, "lost_s": lost}
    j = ctm.scenario(scenario, short)
    prof = {k: ctm.free_flow_profile(j, k) for k in (ctm.S, ctm.T, ctm.B)}
    res = {}
    for seed in SEEDS:
        arr = ab.demand(seed, vph)
        dests = [ctm.S if x < p else ctm.T for x in sl.dest_draws(seed)]
        for rule, slot in product(RULES, SLOTS):
            o = sl.simulate(rule, slot, "fifo", p, scenario, short, vph, lost, seed)
            res.setdefault(("old", "not_full", rule, slot), []).append(
                {"delay": old_delay(o["wait"], scenario, short, arr, dests), "wait": o["wait"],
                 "blocked_s": o["blocked_s"], "behind_s": o["behind_s"], "left": o["left"]})
            tests = ("not_full", "entry") if rule != "linear" else ("not_full",)
            for test in tests:
                c = ctm.simulate(rule, slot, j, arr, dests, lost=lost, test=test)
                res.setdefault(("ctm", test, rule, slot), []).append(
                    {"delay": ctm.delay(c["wait"], j, arr, dests, profiles=prof), "wait": c["wait"],
                     "blocked_s": c["blocked_s"], "behind_s": c["behind_s"], "left": c["left"]})
    runs = []
    for (model, test, rule, slot), rows in res.items():
        r = {**head, "model": model, "send_test": test, "rule": rule, "slot_s": slot}
        r.update({k: round(mean([x[k] for x in rows]), 2) for k in rows[0]})
        runs.append(r)
    cons = []
    for model, test in (("old", "not_full"), ("ctm", "not_full"), ("ctm", "entry")):
        for slot in SLOTS:
            d = [a["delay"] - b["delay"] for a, b in zip(res[model, test, "g1", slot], res[model, test, "g0", slot])]
            lo, hi = base.boot_ci(d, resamples=2000)
            cons.append({**head, "model": model, "send_test": test, "slot_s": slot,
                         "d_g1_g0": round(mean(d), 1), "lo": round(lo, 1), "hi": round(hi, 1),
                         "behind_g0": round(mean([x["behind_s"] for x in res[model, test, "g0", slot]]), 2),
                         "blocked_g0": round(mean([x["blocked_s"] for x in res[model, test, "g0", slot]]), 2)})
    return runs, cons


def run(processes=4):
    conds = list(product((1.0, 0.75, 0.5), ("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4)))
    with Pool(processes) as pool:
        out = pool.map(condition, conds, chunksize=1)
    ab.write(HERE / "runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
