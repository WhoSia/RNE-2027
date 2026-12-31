"""Travel time in the count look-ahead at Delta 10/15/20, seeds 3400-3439 (PLAN.md; plan committed before
this code and the run, df3dc7c5).

    python gd24.py [processes] [lo] [hi]     (appends runs.csv, contrasts.csv and diffs.csv here;
                                              conditions lo..hi-1 only, all of them by default)
"""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261230" / "gd22"))
import gd22 as g22  # noqa: E402

tm, ctm, heavy, ab, base = g22.tm, g22.ctm, g22.heavy, g22.ab, g22.base
SEEDS = range(3400, 3440)
SLOTS, LOSTS, STEP = (10, 15, 20), (0, 4), 5
GREEN, RED = 20, 40
RULES = ("g0", "gd", "gdT", "gdNT")
KEYS = ("delay", "blocked_s", "switches")
PAIRS = (("gdT", "gd"), ("gdNT", "gdT"), ("gdT", "g0"), ("gdNT", "g0"), ("gd", "g0"))


def phases(slot: int) -> tuple:
    """The 5 s phase lattice below one decision interval."""
    return tuple(range(0, slot, STEP))


def conditions() -> list:
    """All 18 (slot, lost, phase, cell) conditions: 9 (slot, lost, phase) points x 8 cells."""
    return [(slot, lost, ph, *c) for slot in SLOTS for lost in LOSTS for ph in phases(slot) for c in tm.cells()]


def travel_green(spec, t: int, slot: int, shift: int) -> int:
    """Green seconds of a link's exit inside [t + shift, t + slot); 0 when the window is empty.

    shift is the link's cell count: with v = 1 cell/s a vehicle sent at t cannot reach the exit before
    t + cells. shift 0 is the untravel-timed window of ctm.count_pick.
    """
    return sum(1 for s in range(t + shift, t + slot) if spec.is_green(s))


def estimate(app, links, phase: int, t: int, slot: int, ready_at: int, lost_for, shift: bool) -> dict:
    """count_pick's estimate with link k's future exit green counted from t + cells(k) on when shift.

    Same budget, same FIFO walk over the approach's parcel order, same room bookkeeping as
    ctm.count_pick (which this reproduces exactly when shift is False).
    """
    est = {}
    for a in (0, 1):
        start = max(ready_at, t) if a == phase else t + lost_for(a)
        budget = ctm.Q * max(0, t + slot - start)
        room = {}
        for k, L in links.items():
            g = travel_green(L.spec, t, slot, L.spec.cells if shift else 0)
            room[k] = L.spec.cells * ctm.N - L.occupancy() + ctm.Q * g
        taken = 0.0
        for x, k in app[a].order():
            if budget <= ctm.EPS:
                break
            y = max(0.0, min(x, budget, room[k]))
            taken += y
            budget -= y
            room[k] -= y
            if y < x - ctm.EPS:
                break
        est[a] = taken
    return est


def make_variant(shift: bool, skip: bool, log=None):
    """count_pick wrapper. shift: count link exit green from t + cells(k) on. skip: apply the entry skip.

    If log is a list, append (t, pre pick, returned pick, est_a, est_b) at every decision.
    """
    def variant(app, links, phase, t, slot, *rest, **kw):
        ready_at, lost_for = rest[0], rest[1]
        test = rest[2] if len(rest) > 2 else kw.get("test", "entry")
        est = estimate(app, links, phase, t, slot, ready_at, lost_for, shift)
        other = 1 - phase
        pick = other if est[other] > est[phase] + ctm.EPS else phase
        pre = pick
        if skip and not ctm.can_send(app[pick], links, test) and ctm.can_send(app[1 - pick], links, test):
            pick = 1 - pick
        if log is not None:
            log.append((t, pre, pick, est[0], est[1]))
        return pick, est
    return variant


def run_rule(rule: str, seed: int, slot: int, lost: int, phase: int, scenario: str, vph: int, p: float,
             log=None, shift=None) -> dict:
    """One run of `rule` (g0, gd, gdT, gdNT); returns delay, blocked_s, switches. count_pick is restored.

    shift overrides the travel-time flag of the rule (used by the T1 wiring test with shift False).
    """
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    real = ctm.count_pick
    sh = rule.startswith("gdT") or rule == "gdNT" if shift is None else shift
    if rule in ("gdT", "gdNT") or shift is not None:
        ctm.count_pick = make_variant(sh, rule != "gdNT", log)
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


def append(name: str, rows: list) -> None:
    """Append rows to a CSV file here, writing the header when the file does not exist yet."""
    if not rows:
        return
    path = HERE / name
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        if new:
            w.writeheader()
        w.writerows(rows)


def run(processes=4, lo=0, hi=None):
    conds = conditions()
    part = conds[lo:hi]
    with Pool(processes) as pool:
        out = pool.map(condition, part, chunksize=1)
    append("runs.csv", [r for rs, _, _ in out for r in rs])
    append("contrasts.csv", [c for _, cs, _ in out for c in cs])
    rows = []
    for cond, (_, _, diffs) in zip(part, out):
        for (a, b, k), d in diffs.items():
            if k != "delay":
                continue
            for seed, v in zip(SEEDS, d):
                rows.append({"slot_s": cond[0], "lost_s": cond[1], "phase_s": cond[2], "scenario": cond[3],
                             "vph": cond[4], "p": cond[5], "pair": f"{a}-{b}", "seed": seed, "d": round(v, 4)})
    append("diffs.csv", rows)


if __name__ == "__main__":
    args = [int(a) for a in sys.argv[1:]]
    run(*((args + [4, 0, None])[:3]))
