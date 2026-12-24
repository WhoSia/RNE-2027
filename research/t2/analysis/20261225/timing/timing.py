"""Decision-grid phase and downstream cycle. See PLAN.md (committed before this code and the run, 2193f3a).

Run: python timing.py [processes]   (writes timing_runs.csv and timing_contrasts.csv here)
"""
import random
import sys
from functools import lru_cache
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
CTM_DIR = HERE.parents[1] / "20261224" / "ctm"
sys.path.insert(0, str(CTM_DIR))
import ctm  # noqa: E402
import heavy  # noqa: E402

base, ab = heavy.base, heavy.ab
SEEDS = range(700, 760)
SLOT, SHORT, HORIZON = 15, 5, 1800
RULES = ("g0", "g1")
LANES = ("fifo", "bypass")
# (decision-grid phase s, downstream cycle s or "irregular")
SETTINGS = ((0, 60), (3, 60), (6, 60), (9, 60), (12, 60), (0, 45), (0, 90), (0, 50), (0, 70), (0, "irregular"))
LOSTS = (0, 6)
KEYS = ("delay", "upstream", "blocked_s", "switches", "left")


@lru_cache(maxsize=None)
def irregular(seed, link):
    """Cycles of 40-80 s drawn per seed and link, green the first third (as ../../20261224/penalty_rhythm)."""
    rng = random.Random(f"ctm-downstream:{seed}:{link}")
    t, windows = 0, []
    while t < HORIZON:
        c = rng.randint(40, 80)
        windows.append((t, t + round(c / 3), t + c))
        t += c
    return tuple(windows)


def short_links(scenario, cycle, seed):
    two = scenario == "two_block"
    if cycle == "irregular":
        s = ctm.LinkSpec(SHORT, windows=irregular(seed, "S"))
        b = ctm.LinkSpec(SHORT, windows=irregular(seed, "B")) if two else ctm.LinkSpec(20)
    else:
        g = round(cycle / 3)
        s = ctm.LinkSpec(SHORT, g, 0, cycle)
        b = ctm.LinkSpec(SHORT, g, cycle // 2, cycle) if two else ctm.LinkSpec(20)
    return s, b


def junction(lane, scenario, cycle, seed):
    s, b = short_links(scenario, cycle, seed)
    if lane == "fifo":
        return ctm.Junction(s, ctm.LinkSpec(20), b, ctm.CU, 0, False)
    return ctm.Junction(s, ctm.LinkSpec(20), b, ctm.CU, ctm.CU, True)


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    scenario, vph, p, (phase, cycle), lost = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "phase_s": phase, "cycle": cycle, "lost_s": lost,
            "short_cells": SHORT, "slot_s": SLOT}
    # free-flow profiles run with every exit open, so they do not depend on the schedule
    prof = {lane: {k: ctm.free_flow_profile(junction(lane, scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
            for lane in LANES}
    res = {}
    for seed in SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for lane in LANES:
            j = junction(lane, scenario, cycle, seed)
            for rule in RULES:
                o = ctm.simulate(rule, SLOT, j, arr, dests, lost=lost, test="entry", grid_phase=phase)
                o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof[lane])
                res.setdefault((lane, rule), []).append({k: o[k] for k in KEYS})
    runs = []
    for (lane, rule), rows in res.items():
        r = {**head, "lane": lane, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 3) for k in KEYS})
        runs.append(r)
    cons = []
    for lane in LANES:
        con = {**head, "lane": lane}
        for key in ("delay", "upstream", "blocked_s", "switches"):
            d = [a[key] - b[key] for a, b in zip(res[lane, "g1"], res[lane, "g0"])]
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 3), round(lo, 3), round(hi, 3)
        cons.append(con)
    return runs, cons


def cells():
    return list(product(("one_block", "two_block"), (650, 700), (0.5, 0.75)))


def conditions():
    return [(*c, s, lost) for c in cells() for s in SETTINGS for lost in LOSTS]


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    ab.write(HERE / "timing_runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "timing_contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
