"""Runner for PLAN.md (gcd-phase law, 2026-12-26; plan committed before this code and the run, 2318067).

    python gcdphase.py [processes]     (writes runs.csv and contrasts.csv here)
"""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1720, 1760)
GREEN, LOST = 20, 0
RED = {50: 30, 60: 40, 75: 55}
# (cycle s, decision interval s, phase-lattice step s) of PLAN.md; the C 60 20 s point is the 1 s lattice
POINTS = ((50, 15, 2), (50, 20, 2), (50, 25, 2), (60, 10, 2), (60, 12, 2), (60, 15, 2), (60, 20, 1), (60, 25, 2),
          (60, 30, 2), (75, 20, 2), (75, 25, 2), (75, 30, 2))
KEYS = ("delay", "blocked_s", "switches", "left")


def phases(slot: int, step: int) -> tuple:
    """The phase lattice of one (slot, step) point: 0, step, ..., slot - 1."""
    return tuple(range(0, slot, step))


def rules(cycle: int) -> tuple:
    """The rules run at a cycle: g0 and g1 at every cycle, gd at C 60 only (PLAN.md)."""
    return ("g0", "g1", "gd") if cycle == 60 else ("g0", "g1")


def conditions() -> list:
    """All 1,088 (cell, cycle, slot, phase) conditions of PLAN.md: 8 cells x 136 phase points."""
    return [(*c, cycle, slot, phase) for c in tm.cells() for cycle, slot, step in POINTS
            for phase in phases(slot, step)]


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one condition (cell, cycle, slot, phase) over `seeds` and the rules of its cycle.

    Pre: cond is a (scenario, vph, p, cycle, slot, phase) tuple with cycle in RED and phase a multiple of the
    point's lattice step below slot; seeds is an iterable of ints.
    Post: returns (runs, cons); one run row per rule and one contrast row per rule against g0, with d_delay and its
    95 % percentile bootstrap interval over the paired seed differences.
    """
    scenario, vph, p, cycle, slot, phase = cond
    assert cycle in RED and 0 <= phase < slot and phase % point_step(cycle, slot) == 0, cond
    head = {"scenario": scenario, "vph": vph, "p": p, "cycle_s": cycle, "green_s": GREEN, "red_s": RED[cycle],
            "slot_s": slot, "phase_s": phase, "lost_s": LOST, "short_cells": tm.SHORT, "lane": "fifo"}
    j = tm.junction("fifo", scenario, (GREEN, RED[cycle]), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    rs = rules(cycle)
    res = {r: [] for r in rs}
    for seed, rule in product(seeds, rs):
        arr, dests = heavy.inputs(seed, vph, p)
        o = ctm.simulate(rule, slot, j, arr, dests, lost=LOST, test="entry", grid_phase=phase)
        o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
        res[rule].append({k: o[k] for k in KEYS})
    runs = []
    for rule in rs:
        r = {**head, "rule": rule}
        r.update({k: round(tm.mean([x[k] for x in res[rule]]), 4) for k in KEYS})
        runs.append(r)
    cons = [contrast(res, rule, head) for rule in rs[1:]]
    return runs, cons


def point_step(cycle: int, slot: int) -> int:
    """Lattice step of (cycle, slot): 1 s at (C 60, slot 20), else 2 s (PLAN.md)."""
    step = next(st for cy, sl, st in POINTS if (cy, sl) == (cycle, slot))
    return step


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
