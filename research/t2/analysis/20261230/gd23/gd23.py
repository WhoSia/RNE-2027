"""Robustness of dropping the entry skip (gdN) across Delta 10-30 and lost time 0/4, seeds 3300-3339
(PLAN.md; plan committed before this code and the run, 2ca19ed).

    python gd23.py [processes]     (writes runs.csv, contrasts.csv and diffs.csv here)
"""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gd22"))
import gd22 as g22  # noqa: E402

tm, ctm, heavy, ab, base = g22.tm, g22.ctm, g22.heavy, g22.ab, g22.base
SEEDS = range(3300, 3340)
SLOTS, LOSTS, STEP = (10, 15, 20, 30), (0, 4), 5
GREEN, RED = 20, 40
RULES = ("g0", "gd", "gdN")
KEYS = ("delay", "blocked_s", "switches")
PAIRS = (("gdN", "gd"), ("gdN", "g0"), ("gd", "g0"))


def phases(slot: int) -> tuple:
    return tuple(range(0, slot, STEP))


def conditions() -> list:
    return [(slot, lost, ph, *c) for slot in SLOTS for lost in LOSTS for ph in phases(slot) for c in tm.cells()]


def run_rule(rule, seed, slot, lost, phase, scenario, vph, p, log=None):
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    real = ctm.count_pick
    if rule == "gdN":
        ctm.count_pick = g22.make_variant(real, "N", log)
    try:
        o = ctm.simulate("g0" if rule == "g0" else "gd", slot, j, arr, dests, lost=lost, test="entry",
                         grid_phase=phase)
    finally:
        ctm.count_pick = real
    o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
    return {k: o[k] for k in KEYS}


def condition(cond, seeds=SEEDS):
    slot, lost, phase, scenario, vph, p = cond
    seeds = list(seeds)
    res = {r: [run_rule(r, s, *cond) for s in seeds] for r in RULES}
    head = {"slot_s": slot, "lost_s": lost, "phase_s": phase, "scenario": scenario, "vph": vph, "p": p}
    runs = [{**head, "rule": r, **{k: round(tm.mean([x[k] for x in res[r]]), 4) for k in KEYS}} for r in RULES]
    cons, diffs = [], {}
    for a, b in PAIRS:
        con = {**head, "pair": f"{a}-{b}"}
        for k in KEYS:
            d = [x[k] - y[k] for x, y in zip(res[a], res[b])]
            diffs[a, b, k] = d
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{k}"], con[f"d_{k}_lo"], con[f"d_{k}_hi"] = round(tm.mean(d), 3), round(lo, 3), round(hi, 3)
        cons.append(con)
    return runs, cons, diffs


def run(processes=4):
    conds = conditions()
    with Pool(processes) as pool:
        out = pool.map(condition, conds, chunksize=1)
    ab.write(HERE / "runs.csv", [r for rs, _, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs, _ in out for c in cs])
    rows = []
    for cond, (_, _, diffs) in zip(conds, out):
        for (a, b, k), d in diffs.items():
            if k != "delay":
                continue
            for seed, v in zip(SEEDS, d):
                rows.append({"slot_s": cond[0], "lost_s": cond[1], "phase_s": cond[2], "scenario": cond[3],
                             "vph": cond[4], "p": cond[5], "pair": f"{a}-{b}", "seed": seed, "d": round(v, 4)})
    ab.write(HERE / "diffs.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
