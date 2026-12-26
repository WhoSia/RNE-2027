"""Anatomy of the L4 point (C 60, Delta 20, phase 10, lost 0) against phase 0 — PLAN.md A1-A6.

    python anatomy.py [processes]     (writes anatomy.csv and anatomy_decisions.csv here)
"""
import sys
from itertools import chain, product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1720, 1760)
SLOT, GREEN, RED, LOST, CYCLE = 20, 20, 40, 0, 60
PHASES = (10, 0)
RULES = ("g0", "g1", "oracle", "gd")
COUNTERS = ("blocked_s", "switches", "green_A", "switchins_A_Sred", "s_full_s", "upstream", "left", "wait")
RESIDUES = (0, 10, 20, 30, 40, 50)
# sums kept over the r = 50 disagreements in each direction: g-star B / gd A (ba) and g-star A / gd B (ab)
BA_KEYS = ("ba_r50", "ab_r50", "ba_socc", "ba_ge4", "ba_A", "ba_B", "ba_gotA", "ba_gotB", "ba_estA", "ba_estB",
           "ab_socc", "ab_A", "ab_B", "ab_gotA", "ab_gotB", "ab_estA", "ab_estB")


def trace_stats(trace: list) -> dict:
    """Counts of controller-seconds in the two halves of the S-green window from one ctm.simulate trace.

    Pre: trace is the list of (t, phase, green, occupancy, A amount, B amount) tuples of one run.
    Post: returns a_h1, a_h2 (phase 0 in t mod 60 in [0, 10) and [10, 20)), b_h1, b_h2 the same for phase 1;
    a_h1 + b_h1 = a_h2 + b_h2 = 300 over a 1800 s run.
    """
    d = {"a_h1": 0, "a_h2": 0, "b_h1": 0, "b_h2": 0}
    for t, phase, green, _occ, _a, _b in trace:
        r, label = t % CYCLE, "h1" if t % CYCLE < 10 else "h2"
        if green and r < GREEN and phase in (0, 1):
            d[("a_" if phase == 0 else "b_") + label] += 1
    return d


def record(t: int, pick: int, vals: tuple, links: dict, app: list) -> tuple:
    """One decision record: (t, r, pick, valA, valB, S occupancy, S green, A amount, B amount)."""
    return (t, t % CYCLE, pick, round(vals[0], 2), round(vals[1], 2), round(links[ctm.S].occupancy(), 2),
            int(links[ctm.S].spec.is_green(t)), round(app[0].amount(), 2), round(app[1].amount(), 2))


def run_rule(rule: str, seed: int, cell: tuple, phase: int) -> tuple:
    """Run one rule on one (seed, cell, phase) with trace and (for oracle, gd) a spy on its decision function.

    Pre: rule in RULES, seed an int, cell a (scenario, vph, p) tuple, phase in PHASES.
    Post: returns (o, log); o carries the counters of ctm.simulate plus delay, log the decision records of
    oracle_pick (rule oracle) or count_pick (rule gd), empty for g0 and g1.
    """
    scenario, vph, p = cell
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    log, trace = [], []
    real_o, real_c = ctm.oracle_pick, ctm.count_pick

    def spy_oracle(*args, **kwargs):
        pick, got = real_o(*args, **kwargs)
        log.append(record(args[3], pick, got, args[1], args[0]))
        return pick, got

    def spy_count(*args, **kwargs):
        pick, est = real_c(*args, **kwargs)
        log.append(record(args[3], pick, est, args[1], args[0]))
        return pick, est

    if rule == "oracle":
        ctm.oracle_pick = spy_oracle
    if rule == "gd":
        ctm.count_pick = spy_count
    try:
        o = ctm.simulate(rule, SLOT, j, arr, dests, lost=LOST, test="entry", grid_phase=phase, trace=trace)
    finally:
        ctm.oracle_pick, ctm.count_pick = real_o, real_c
    o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
    o.update(trace_stats(trace))
    return o, log


def empty_counts() -> dict:
    """Empty decision-disagreement accumulator: n_dec, n_dis, dis_r<residue> and the BA_KEYS sums."""
    d = {"n_dec": 0, "n_dis": 0}
    d.update({f"dis_r{r}": 0 for r in RESIDUES})
    d.update({k: 0.0 for k in BA_KEYS})
    return d


def add_disagreement(acc: dict, a: tuple, b: tuple) -> None:
    """Add one paired decision (g-star record a, gd record b) into the accumulator acc in place."""
    _t, r, pick_o, gA, gB, socc, _sg, a_amt, b_amt = a
    _t2, _r2, pick_g, eA, eB, _socc2, _sg2, _a2, _b2 = b
    acc["n_dec"] += 1
    if pick_o == pick_g:
        return
    acc["n_dis"] += 1
    if r in RESIDUES:
        acc[f"dis_r{r}"] += 1
    if r != 50:
        return
    tag = "ba_" if (pick_o == 1 and pick_g == 0) else "ab_"
    acc[tag + "r50"] += 1
    acc[tag + "socc"] += socc
    acc[tag + "A"] += a_amt
    acc[tag + "B"] += b_amt
    acc[tag + "gotA"] += gA
    acc[tag + "gotB"] += gB
    acc[tag + "estA"] += eA
    acc[tag + "estB"] += eB
    if tag == "ba_" and socc >= 4.0:
        acc["ba_ge4"] += 1


def contrast_row(per: dict, rule: str, head: dict) -> dict:
    """One paired contrast of delay(rule) minus delay(g0) over seeds, with its 95 % bootstrap interval."""
    d = [a["delay"] - b["delay"] for a, b in zip(per[rule], per["g0"])]
    lo, hi = base.boot_ci(d, resamples=2000)
    return {**head, "rule": rule, "d_delay": round(tm.mean(d), 3), "d_delay_lo": round(lo, 3),
            "d_delay_hi": round(hi, 3)}


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one anatomy condition (phase, scenario, vph, p) over `seeds` and write-ready rows.

    Pre: cond is a (phase, scenario, vph, p) tuple with phase in PHASES; seeds an iterable of ints.
    Post: returns (anatomy_rows, decision_rows, contrast_rows): one anatomy row per rule (mean of the counters
    over seeds, A_h1, A_h2, B_h1, B_h2 and the second-half share h2), one decision row (counts and sums of the
    g-star/gd decision disagreement over seeds) and one paired d_delay contrast row per rule against g0.
    """
    phase, scenario, vph, p = cond
    assert phase in PHASES, cond
    head = {"phase_s": phase, "scenario": scenario, "vph": vph, "p": p, "cycle_s": CYCLE, "green_s": GREEN,
            "red_s": RED, "slot_s": SLOT, "lost_s": LOST, "short_cells": tm.SHORT, "lane": "fifo"}
    cell = (scenario, vph, p)
    per = {rule: [] for rule in RULES}
    logs = {rule: {} for rule in RULES}
    acc = empty_counts()
    for rule, seed in product(RULES, seeds):
        o, logs[rule][seed] = run_rule(rule, seed, cell, phase)
        per[rule].append(o)
    for a, b in chain.from_iterable(zip(logs["oracle"][s], logs["gd"][s]) for s in seeds):
        add_disagreement(acc, a, b)
    rows = []
    for rule in RULES:
        r = {**head, "rule": rule}
        r.update({k: round(tm.mean([x[k] for x in per[rule]]), 4) for k in ("delay",) + COUNTERS})
        r.update({k: round(tm.mean([x[k] for x in per[rule]]), 2) for k in ("a_h1", "a_h2", "b_h1", "b_h2")})
        total = r["a_h1"] + r["a_h2"]
        r["h2_share"] = round(r["a_h2"] / total, 4) if total > 0 else ""
        rows.append(r)
    dec = {**head, **acc}
    cons = [contrast_row(per, rule, head) for rule in RULES[1:]]
    return rows, dec, cons


def conditions() -> list:
    """The 16 anatomy conditions of PLAN.md: 2 phases x 8 cells."""
    return [(phase, *c) for phase in PHASES for c in tm.cells()]


def run(processes: int = 4) -> None:
    """Run every anatomy condition with `processes` workers and write anatomy.csv and anatomy_decisions.csv."""
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    assert len(out) == len(conditions())
    ab.write(HERE / "anatomy.csv", [r for rs, _, _ in out for r in rs])
    ab.write(HERE / "anatomy_decisions.csv", [d for _, d, _ in out])
    ab.write(HERE / "anatomy_contrasts.csv", [c for _, _, cs in out for c in cs])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
