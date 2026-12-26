"""Runner for PLAN.md (A1 precision re-test at C 60, Delta 20, phase 10, lost 0; plan committed before this
code and the run, b8c2febc).

    python precise.py [processes]     (writes runs.csv and contrasts.csv here)
"""
import sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1800, 2000)
SLOT, PHASE, CYCLE, GREEN, RED, LOST = 20, 10, 60, 20, 40, 0
RULES = ("g0", "g1", "oracle", "gd")
KEYS = ("delay", "blocked_s", "switches", "left")
SCENARIOS, VPHS, PS = ("one_block", "two_block"), (650, 700), (0.5, 0.75)


def sd(xs: list) -> float:
    """Sample standard deviation (n - 1 denominator) of a non-empty list of floats."""
    assert len(xs) >= 2, len(xs)
    m = tm.mean(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def conditions() -> list:
    """All 8 demand cells of PLAN.md; each condition runs the four rules over the 200 seeds."""
    return list(tm.cells())


def run_cell(scenario: str, vph: int, p: float, seeds) -> dict:
    """Run the four rules at one cell over `seeds` and return per-rule lists of the four KEYS.

    Pre: scenario in SCENARIOS, vph in VPHS, p in PS, seeds a non-empty iterable of ints.
    Post: {rule: [dict of delay, blocked_s, switches, left]} with one dict per seed in order.
    """
    assert scenario in SCENARIOS and vph in VPHS and p in PS, (scenario, vph, p)
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    res = {rule: [] for rule in RULES}
    for seed, rule in product(list(seeds), RULES):
        arr, dests = heavy.inputs(seed, vph, p)
        o = ctm.simulate(rule, SLOT, j, arr, dests, lost=LOST, test="entry", grid_phase=PHASE)
        o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
        res[rule].append({k: o[k] for k in KEYS})
    return res


def contrast(res: dict, rule: str, head: dict) -> dict:
    """One contrast row: paired mean, 95 % bootstrap interval and seed sd of `rule` minus g0."""
    con = {**head, "rule": rule}
    for key in ("delay", "blocked_s", "switches"):
        d = [a[key] - b[key] for a, b in zip(res[rule], res["g0"])]
        lo, hi = base.boot_ci(d, resamples=2000)
        con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(tm.mean(d), 3), round(lo, 3), round(hi, 3)
        if key == "delay":
            con["d_delay_sd"] = round(sd(d), 3)
    return con


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one cell over the four rules and return the run and contrast rows of PLAN.md.

    Pre: cond is a (scenario, vph, p) cell tuple and seeds is an iterable of at least 2 ints.
    Post: returns (runs, cons): runs has one row per rule (mean over seeds), cons one row per rule
    against g0 (g1, oracle, gd) with d_delay, its 95 % interval and the seed sd.
    """
    scenario, vph, p = cond
    assert scenario in SCENARIOS and vph in VPHS and p in PS, cond
    seeds = list(seeds)
    assert len(seeds) >= 2 and len(set(seeds)) == len(seeds), "need at least 2 distinct seeds"
    head = {"scenario": scenario, "vph": vph, "p": p, "cycle_s": CYCLE, "green_s": GREEN, "red_s": RED,
            "slot_s": SLOT, "phase_s": PHASE, "lost_s": LOST, "short_cells": tm.SHORT, "lane": "fifo",
            "n_seeds": len(seeds)}
    res = run_cell(scenario, vph, p, seeds)
    runs = []
    for rule in RULES:
        r = {**head, "rule": rule}
        r.update({k: round(tm.mean([x[k] for x in res[rule]]), 4) for k in KEYS})
        runs.append(r)
    cons = [contrast(res, rule, head) for rule in RULES[1:]]
    return runs, cons


def run(processes: int = 4) -> None:
    """Run every cell condition with `processes` workers and write runs.csv and contrasts.csv here."""
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    assert len(out) == len(conditions())
    ab.write(HERE / "runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
