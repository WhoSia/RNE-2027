"""Runner for PLAN.md (grid-phase test, 2026-12-26; plan committed before this code and the run, f5549f9).

    python gridphase.py [processes]     (writes runs.csv and contrasts.csv here)
"""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1600, 1660)
SLOTS, PHASES, LOSTS, GREEN, RED = (20, 25, 30), (0, 5, 10, 15), (0, 4), 20, 40
RULES = ("g0", "g1", "oracle", "gd")
KEYS = ("delay", "blocked_s", "switches", "left")


def conditions() -> list:
    """All 192 (cell, slot, phase, lost) points of PLAN.md: 8 cells x 3 slots x 4 phases x 2 lost times."""
    return [(*c, slot, phase, lost) for c in tm.cells() for slot in SLOTS for phase in PHASES for lost in LOSTS]


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one point (cell, slot, phase, lost) over `seeds` and the four rules.

    Pre: cond is a (scenario, vph, p, slot, phase, lost) tuple and seeds is an iterable of ints.
    Post: returns (runs, cons); runs has one row per rule, cons one contrast row per rule against g0,
    each d_* = mean over seeds of rule minus g0 with a 95 % percentile bootstrap interval.
    """
    scenario, vph, p, slot, phase, lost = cond
    assert slot in SLOTS and phase in PHASES and lost in LOSTS, cond
    head = {"scenario": scenario, "vph": vph, "p": p, "slot_s": slot, "phase_s": phase, "lost_s": lost,
            "green_s": GREEN, "red_s": RED, "short_cells": tm.SHORT, "lane": "fifo"}
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    res = {rule: [] for rule in RULES}
    for seed, rule in product(seeds, RULES):  # 60 seeds x 4 fixed rules, 240 runs per point
        arr, dests = heavy.inputs(seed, vph, p)
        o = ctm.simulate(rule, slot, j, arr, dests, lost=lost, test="entry", grid_phase=phase)
        o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
        res[rule].append({k: o[k] for k in KEYS})
    runs = []
    for rule in RULES:
        r = {**head, "rule": rule}
        r.update({k: round(tm.mean([x[k] for x in res[rule]]), 4) for k in KEYS})
        runs.append(r)
    cons = [contrast(res, rule, head) for rule in RULES[1:]]
    return runs, cons


def contrast(res: dict, rule: str, head: dict) -> dict:
    """One contrast row: d_delay, d_blocked_s and d_switches of `rule` against g0, with 95 % bootstrap bounds."""
    con = {**head, "rule": rule}
    for key in ("delay", "blocked_s", "switches"):
        d = [a[key] - b[key] for a, b in zip(res[rule], res["g0"])]
        lo, hi = base.boot_ci(d, resamples=2000)
        con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(tm.mean(d), 3), round(lo, 3), round(hi, 3)
    return con


def run(processes: int = 4) -> None:
    """Run every condition with `processes` workers and write runs.csv and contrasts.csv here."""
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    assert len(out) == len(conditions())
    ab.write(HERE / "runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
