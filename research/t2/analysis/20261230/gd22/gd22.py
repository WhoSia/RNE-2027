"""Intervention on the entry skip of count_pick at C 60, Delta 20, seeds 3200-3259 (PLAN.md; plan committed
before this code and the run, bb1b7235).

    python gd22.py [processes]     (writes runs.csv and contrasts.csv here)
"""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gd21"))
import gd21 as g21  # noqa: E402

g20, tm, ctm, heavy, ab = g21.g20, g21.tm, g21.ctm, g21.heavy, g21.ab
base = g20.g30.base
SEEDS = range(3200, 3260)
SLOT, CYCLE, GREEN, RED, LOST = g20.SLOT, g20.CYCLE, g20.GREEN, g20.RED, g20.LOST
RULES = ("g0", "gd", "gdP", "gdN")
KEYS = ("delay", "blocked_s", "switches")
PAIRS = (("gdP", "gd"), ("gdN", "gd"), ("gdN", "gdP"), ("gd", "g0"), ("gdP", "g0"))
phases = g20.phases
pre_skip = g21.pre_skip


def in_window(links, t: int, slot: int) -> bool:
    """Pre-green window: S red at t and green for at least one second of [t, t + slot)."""
    spec = links[ctm.S].spec
    return (not spec.is_green(t)) and any(spec.is_green(s) for s in range(t, t + slot))


def make_variant(real, mode: str, log=None):
    """count_pick wrapper. mode 'P': pre-skip pick inside the window, real pick elsewhere; 'N': pre-skip
    pick at every decision. If log is a list, append (t, real pick, pre pick, window, returned pick)."""
    assert mode in ("P", "N"), mode

    def variant(app, links, phase, t, slot, *rest, **kw):
        pick, est = real(app, links, phase, t, slot, *rest, **kw)
        pre = pre_skip(est, phase)
        win = in_window(links, t, slot)
        out = pre if (mode == "N" or win) else pick
        if log is not None:
            log.append((t, pick, pre, int(win), out))
        return out, est
    if log is None and real is getattr(ctm, "_ORIGINAL_COUNT_PICK", None):
        # lets ctm.simulate run the same variant inside the Rust kernel (research/t2/rne_kernels.py)
        variant.rne_kernel_variant = 1 if mode == "N" else 2
    return variant


def run_rule(rule: str, seed: int, phase: int, scenario: str, vph: int, p: float, log=None) -> dict:
    """One run of `rule` (g0, gd, gdP, gdN); returns delay, blocked_s, switches. count_pick is restored."""
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    real = ctm.count_pick
    policy = "g0" if rule == "g0" else "gd"
    if rule in ("gdP", "gdN"):
        ctm.count_pick = make_variant(real, rule[-1], log)
    try:
        o = ctm.simulate(policy, SLOT, j, arr, dests, lost=LOST, test="entry", grid_phase=phase)
    finally:
        ctm.count_pick = real
    o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
    return {k: o[k] for k in KEYS}


def conditions() -> list:
    """All 80 (phase, cell) conditions: 10 phases x 8 cells."""
    return [(phase, *c) for phase in phases() for c in tm.cells()]


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run all rules on one (phase, scenario, vph, p) over `seeds`; return (run_rows, contrast_rows, diffs)."""
    phase, scenario, vph, p = cond
    seeds = list(seeds)
    assert seeds and len(set(seeds)) == len(seeds)
    res = {r: [run_rule(r, s, *cond) for s in seeds] for r in RULES}
    head = {"slot_s": SLOT, "phase_s": phase, "scenario": scenario, "vph": vph, "p": p}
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


def run(processes: int = 4) -> None:
    """Run every condition and write runs.csv, contrasts.csv and diffs.csv (per-seed paired differences)."""
    conds = conditions()
    with Pool(processes) as pool:
        out = pool.map(condition, conds, chunksize=1)
    assert len(out) == len(conds)
    ab.write(HERE / "runs.csv", [r for rs, _, _ in out for r in rs])
    ab.write(HERE / "contrasts.csv", [c for _, cs, _ in out for c in cs])
    rows = []
    for cond, (_, _, diffs) in zip(conds, out):
        for (a, b, k), d in diffs.items():
            for seed, v in zip(SEEDS, d):
                rows.append({"phase_s": cond[0], "scenario": cond[1], "vph": cond[2], "p": cond[3],
                             "pair": f"{a}-{b}", "key": k, "seed": seed, "d": round(v, 4)})
    ab.write(HERE / "diffs.csv", rows)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
