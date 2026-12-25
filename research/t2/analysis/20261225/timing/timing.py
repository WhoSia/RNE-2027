"""Decision-grid phase and downstream cycle. See PLAN.md (committed before this code and the run, 2193f3a).
Green and red lengths apart: REDGREEN_PLAN.md (committed before this code and the run, 9151951).

Run: python timing.py [processes]            (writes timing_runs.csv and timing_contrasts.csv here)
     python timing.py redgreen [processes]   (writes redgreen_runs.csv and redgreen_contrasts.csv here)
     python timing.py redmech [processes]    (writes redmech_runs.csv and redmech_contrasts.csv here)
     python timing.py hold [processes]       (writes hold_runs.csv and hold_contrasts.csv here)
Long-red mechanism: REDMECH_PLAN.md (committed before this code and the run, 1250c88).
Hold variants: HOLD_PLAN.md (committed before this code and the run, 4973a59).
     python timing.py deduce [processes]     (writes deduce_runs.csv and deduce_contrasts.csv here)
Deductive boundary: DEDUCE_PLAN.md (committed before this code and the run, 1fc5e04, 1677331).
     python timing.py ratio [processes]      (writes ratio_runs.csv and ratio_contrasts.csv here)
Lost-time ratio: RATIO_PLAN.md (committed before this code and the run, 0515e78).
    python timing.py slot [processes]       (writes slot_runs.csv and slot_contrasts.csv here)
Decision interval: SLOT_PLAN.md (committed before this code and the run, e3e133d).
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
GR_SEEDS = range(800, 860)
GREENS, REDS, GR_LOST = (20, 25, 30), (40, 50, 60), 6
RM_SEEDS, RM_GREEN, RM_REDS = range(900, 960), 20, (40, 50, 60)
RM_KEYS = ("delay", "upstream", "blocked_s", "switches", "green_A", "switchins_A", "switchins_A_Sred",
           "s_full_s", "disagree", "decisions", "left")
OTHER = {"g0": "g1", "g1": "g0"}
HD_SEEDS, HD_RULES = range(1000, 1060), ("g0", "g1", "g0h", "g1h")
HD_KEYS = ("delay", "upstream", "blocked_s", "switches", "green_A", "switchins_A", "switchins_A_Sred",
           "switchins_A_Sred_Bq", "held", "left")
DD_SEEDS, DD_GREEN, DD_LOST = range(1100, 1160), 30, 6
DD_SHORTS, DD_SLOTS, DD_REDS = (5, 15, 25), (10, 15, 20), (20, 30, 40, 50, 60, 70, 80)
RT_SEEDS = range(1200, 1260)
RT_POINTS = ((0, 10), (0, 15), (0, 20), (2, 10), (3, 15), (4, 20), (4, 10), (6, 15), (8, 20),
             (6, 10), (9, 15), (12, 20), (2, 15), (4, 15), (2, 20), (6, 20), (8, 10))
SL_SEEDS, SL_SLOTS, SL_LOSTS = range(1300, 1360), (10, 12, 14, 16, 18, 20, 25, 30), (0, 4)
SL_RULES = ("g0", "g1", "oracle")
HD_PAIRS = (("g1", "g0"), ("g1h", "g0"), ("g1h", "g0h"), ("g0h", "g0"), ("g1h", "g1"))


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


def short_links(scenario, cycle, seed, short=SHORT):
    """cycle: seconds (green a third), "irregular", or a (green, red) pair (REDGREEN_PLAN.md)."""
    two = scenario == "two_block"
    if isinstance(cycle, tuple):
        g, c = cycle[0], cycle[0] + cycle[1]
        s = ctm.LinkSpec(short, g, 0, c)
        b = ctm.LinkSpec(short, g, c // 2, c) if two else ctm.LinkSpec(20)
    elif cycle == "irregular":
        s = ctm.LinkSpec(short, windows=irregular(seed, "S"))
        b = ctm.LinkSpec(short, windows=irregular(seed, "B")) if two else ctm.LinkSpec(20)
    else:
        g = round(cycle / 3)
        s = ctm.LinkSpec(short, g, 0, cycle)
        b = ctm.LinkSpec(short, g, cycle // 2, cycle) if two else ctm.LinkSpec(20)
    return s, b


def junction(lane, scenario, cycle, seed, short=SHORT):
    s, b = short_links(scenario, cycle, seed, short)
    if lane == "fifo":
        return ctm.Junction(s, ctm.LinkSpec(20), b, ctm.CU, 0, False)
    return ctm.Junction(s, ctm.LinkSpec(20), b, ctm.CU, ctm.CU, True)


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    scenario, vph, p, (phase, cycle), lost = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "phase_s": phase, "cycle": cycle, "lost_s": lost,
            "short_cells": SHORT, "slot_s": SLOT}
    return core(head, scenario, vph, p, phase, cycle, lost, SEEDS)


def gr_condition(cond):
    scenario, vph, p, green, red = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "green_s": green, "red_s": red, "lost_s": GR_LOST,
            "phase_s": 0, "short_cells": SHORT, "slot_s": SLOT}
    return core(head, scenario, vph, p, 0, (green, red), GR_LOST, GR_SEEDS)


def core(head, scenario, vph, p, phase, cycle, lost, seeds):
    # free-flow profiles run with every exit open, so they do not depend on the schedule
    prof = {lane: {k: ctm.free_flow_profile(junction(lane, scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
            for lane in LANES}
    res = {}
    for seed in seeds:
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


def rm_condition(cond):
    scenario, vph, p, red = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "green_s": RM_GREEN, "red_s": red, "lost_s": GR_LOST,
            "phase_s": 0, "short_cells": SHORT, "slot_s": SLOT}
    prof = {lane: {k: ctm.free_flow_profile(junction(lane, scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
            for lane in LANES}
    res = {}
    for seed in RM_SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for lane in LANES:
            j = junction(lane, scenario, (RM_GREEN, red), seed)
            for rule in RULES:
                o = ctm.simulate(rule, SLOT, j, arr, dests, lost=GR_LOST, test="entry", shadow=OTHER[rule])
                o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof[lane])
                row = {k: o[k] for k in RM_KEYS}
                row["sred_share"] = o["switchins_A_Sred"] / max(1.0, o["switchins_A"])
                row["disagree_share"] = o["disagree"] / max(1.0, o["decisions"])
                res.setdefault((lane, rule), []).append(row)
    runs = []
    for (lane, rule), rows in res.items():
        r = {**head, "lane": lane, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 4) for k in rows[0]})
        runs.append(r)
    cons = []
    for lane in LANES:
        con = {**head, "lane": lane}
        for key in ("delay", "blocked_s", "sred_share", "s_full_s", "green_A", "switches", "upstream"):
            d = [a[key] - b[key] for a, b in zip(res[lane, "g1"], res[lane, "g0"])]
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 4), round(lo, 4), round(hi, 4)
        for rule in RULES:
            con[f"disagree_share_{rule}"] = round(mean([x["disagree_share"] for x in res[lane, rule]]), 4)
        cons.append(con)
    return runs, cons


def hd_condition(cond):
    scenario, vph, p, red = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "green_s": RM_GREEN, "red_s": red, "lost_s": GR_LOST,
            "phase_s": 0, "short_cells": SHORT, "slot_s": SLOT}
    prof = {lane: {k: ctm.free_flow_profile(junction(lane, scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
            for lane in LANES}
    res = {}
    for seed in HD_SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for lane in LANES:
            j = junction(lane, scenario, (RM_GREEN, red), seed)
            for rule in HD_RULES:
                o = ctm.simulate(rule.rstrip("h"), SLOT, j, arr, dests, lost=GR_LOST, test="entry",
                                 hold=rule.endswith("h"))
                o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof[lane])
                row = {k: o[k] for k in HD_KEYS}
                row["sred_share"] = o["switchins_A_Sred"] / max(1.0, o["switchins_A"])
                res.setdefault((lane, rule), []).append(row)
    runs = []
    for (lane, rule), rows in res.items():
        r = {**head, "lane": lane, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 4) for k in rows[0]})
        runs.append(r)
    cons = []
    for lane in LANES:
        for a, b in HD_PAIRS:
            con = {**head, "lane": lane, "pair": f"{a}-{b}"}
            for key in ("delay", "blocked_s", "switches", "green_A", "sred_share"):
                d = [x[key] - y[key] for x, y in zip(res[lane, a], res[lane, b])]
                lo, hi = base.boot_ci(d, resamples=2000)
                con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 4), round(lo, 4), round(hi, 4)
            cons.append(con)
    return runs, cons


def dd_condition(cond):
    scenario, vph, p, short, slot, red = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "short_cells": short, "slot_s": slot, "green_s": DD_GREEN,
            "red_s": red, "lost_s": DD_LOST, "phase_s": 0, "lane": "fifo"}
    prof = {k: ctm.free_flow_profile(junction("fifo", scenario, 60, 0, short), k) for k in (ctm.S, ctm.T, ctm.B)}
    res = {}
    for seed in DD_SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        j = junction("fifo", scenario, (DD_GREEN, red), seed, short)
        for rule in RULES:
            o = ctm.simulate(rule, slot, j, arr, dests, lost=DD_LOST, test="entry")
            o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
            res.setdefault(rule, []).append({k: o[k] for k in ("delay", "blocked_s", "switches", "left")})
    runs = []
    for rule, rows in res.items():
        r = {**head, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 3) for k in rows[0]})
        runs.append(r)
    con = dict(head)
    for key in ("delay", "blocked_s", "switches"):
        d = [a[key] - b[key] for a, b in zip(res["g1"], res["g0"])]
        lo, hi = base.boot_ci(d, resamples=2000)
        con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 3), round(lo, 3), round(hi, 3)
    return runs, [con]


def dd_conditions():
    return [(*c, L, slot, r) for c in cells() for L in DD_SHORTS for slot in DD_SLOTS for r in DD_REDS]


def rt_condition(cond):
    scenario, vph, p, lost, slot = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "lost_s": lost, "slot_s": slot, "green_s": 20, "red_s": 40,
            "short_cells": SHORT, "phase_s": 0, "lane": "fifo"}
    prof = {k: ctm.free_flow_profile(junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    j = junction("fifo", scenario, (20, 40), 0)
    res = {}
    for seed in RT_SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for rule in RULES:
            o = ctm.simulate(rule, slot, j, arr, dests, lost=lost, test="entry")
            o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
            o["switch_share"] = o["switches"] / ((ctm_horizon() - 1) // slot)
            res.setdefault(rule, []).append({k: o[k] for k in ("delay", "blocked_s", "switches", "switch_share", "left")})
    runs = []
    for rule, rows in res.items():
        r = {**head, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 4) for k in rows[0]})
        runs.append(r)
    con = dict(head)
    for key in ("delay", "blocked_s", "switches"):
        d = [a[key] - b[key] for a, b in zip(res["g1"], res["g0"])]
        lo, hi = base.boot_ci(d, resamples=2000)
        con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 3), round(lo, 3), round(hi, 3)
    return runs, [con]


def sl_condition(cond):
    scenario, vph, p, lost, slot = cond
    head = {"scenario": scenario, "vph": vph, "p": p, "lost_s": lost, "slot_s": slot, "green_s": 20, "red_s": 40,
            "short_cells": SHORT, "phase_s": 0, "lane": "fifo"}
    prof = {k: ctm.free_flow_profile(junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    j = junction("fifo", scenario, (20, 40), 0)
    keys = ("delay", "blocked_s", "switches", "left", "disagree", "dis_shadow_oracle", "sred_decisions",
            "sred_oracle_mismatch")
    res = {}
    for seed in SL_SEEDS:
        arr, dests = heavy.inputs(seed, vph, p)
        for rule in SL_RULES:
            kw = {"g0": {"shadow": "g1", "oracle": True}, "g1": {"oracle": True}, "oracle": {}}[rule]
            o = ctm.simulate(rule, slot, j, arr, dests, lost=lost, test="entry", **kw)
            o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
            res.setdefault(rule, []).append({k: o[k] for k in keys})
    runs = []
    for rule, rows in res.items():
        r = {**head, "rule": rule}
        r.update({k: round(mean([x[k] for x in rows]), 4) for k in rows[0]})
        runs.append(r)
    cons = []
    g0 = res["g0"]
    m_den = sum(x["disagree"] for x in g0)
    e_den = sum(x["sred_decisions"] for x in g0)
    for rule in ("g1", "oracle"):
        con = {**head, "rule": rule,
               "m": round(sum(x["dis_shadow_oracle"] for x in g0) / m_den, 4) if m_den else "",
               "disagree_g0": m_den,
               "e_g0": round(sum(x["sred_oracle_mismatch"] for x in g0) / e_den, 4) if e_den else ""}
        for key in ("delay", "blocked_s", "switches"):
            d = [a[key] - b[key] for a, b in zip(res[rule], g0)]
            lo, hi = base.boot_ci(d, resamples=2000)
            con[f"d_{key}"], con[f"d_{key}_lo"], con[f"d_{key}_hi"] = round(mean(d), 3), round(lo, 3), round(hi, 3)
        cons.append(con)
    return runs, cons


def sl_conditions():
    return [(*c, lost, slot) for c in cells() for lost in SL_LOSTS for slot in SL_SLOTS]


def ctm_horizon():
    return HORIZON


def rt_conditions():
    return [(*c, lost, slot) for c in cells() for lost, slot in RT_POINTS]


def hd_conditions():
    return [(*c, r) for c in cells() for r in RM_REDS]


def rm_conditions():
    return [(*c, r) for c in cells() for r in RM_REDS]


def gr_conditions():
    return [(*c, g, r) for c in cells() for g in GREENS for r in REDS]


def run(processes=4, which="timing"):
    fn, conds = {"redgreen": (gr_condition, gr_conditions()), "redmech": (rm_condition, rm_conditions()),
                 "hold": (hd_condition, hd_conditions()),
                 "deduce": (dd_condition, dd_conditions()),
                 "ratio": (rt_condition, rt_conditions()),
                 "slot": (sl_condition, sl_conditions()),
                 "timing": (condition, conditions())}[which]
    with Pool(processes) as pool:
        out = pool.map(fn, conds, chunksize=1)
    ab.write(HERE / f"{which}_runs.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / f"{which}_contrasts.csv", [c for _, cs in out for c in cs])


if __name__ == "__main__":
    args = sys.argv[1:]
    which = args[0] if args and args[0] in ("redgreen", "redmech", "hold", "deduce", "ratio", "slot") else "timing"
    args = args[1:] if which != "timing" else args
    run(int(args[0]) if args else 4, which)
