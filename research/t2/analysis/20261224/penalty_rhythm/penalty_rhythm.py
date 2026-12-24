"""Dose of the occupancy penalty, and periodic versus irregular downstream signals. See PLAN.md."""
import csv
import random
import sys
from functools import lru_cache
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "blocked_green"))
import ablation as ab  # noqa: E402

base = ab.base
CU, HEADWAY, HORIZON = base.CU, base.HEADWAY, base.HORIZON
RULES = ("queue_only", "g0", "g0.5", "g1", "g1.5")
SLOTS = (5, 15, 30, 60)
TRAIN, TEST = range(200, 220), range(250, 290)


@lru_cache(maxsize=None)
def irregular_reds(seed, approach):
    rng = random.Random(f"downstream:{seed}:{approach}")
    t, windows = 0, []
    while t < HORIZON:
        cycle = rng.randint(40, 80)
        windows.append((t + round(cycle / 3), t + cycle))
        t += cycle
    return tuple(windows)


def make_link(spec, downstream, seed, approach):
    cells, green, offset = spec
    if downstream == "irregular" and green < 60:
        return base.ReceivingCells(base.LinkConfig(cells=cells, downstream_green_s=60,
                                                   closure_windows=irregular_reds(seed, approach)))
    return base.ReceivingCells(base.LinkConfig(cells=cells, downstream_green_s=green,
                                               downstream_offset_s=offset))


def choose(rule, waiting, links, cells, current):
    def can_send(a):
        return bool(waiting[a]) and len(links[a]) < cells[a]

    def key(a):
        q = min(waiting[a], CU)
        factor = 0.0 if rule == "queue_only" else (CU / cells[a]) ** float(rule[1:])
        w = max(q - factor * len(links[a]), 0.0) if q else 0.0
        return (round(w, 9), can_send(a), a == current)

    pick = max((0, 1), key=key)
    if len(links[pick]) >= cells[pick] and can_send(1 - pick):
        return 1 - pick
    return pick


def simulate(policy, param, scenario, short, vph, lost, downstream, seed):
    spec = ab.links_for(scenario, short)
    cells = [s[0] for s in spec]
    links = [make_link(s, downstream, seed, a) for a, s in enumerate(spec)]
    arr = ab.demand(seed, vph)
    waiting, arrived, left = [0, 0], [0, 0], [0, 0]
    last_dis = [-HEADWAY, -HEADWAY]
    phase, ready_at, total, switch_at = 0, 0, 0, 0
    for t in range(HORIZON):
        for a in (0, 1):
            if links[a].tick(t) is not None:
                left[a] += 1
        for a in (0, 1):
            if arr[t][a]:
                waiting[a] += 1
                arrived[a] += 1
        if policy == "fixed":
            if t == 0:
                switch_at = param[0]
            elif t == switch_at:
                phase, ready_at = 1 - phase, t + lost
                switch_at = t + param[phase]
        elif t and t % param == 0:
            new = choose(policy, waiting, links, cells, phase)
            if new != phase:
                phase, ready_at = new, t + lost
        if t >= ready_at and waiting[phase] and t - last_dis[phase] >= HEADWAY:
            if links[phase].accept((arrived[phase] - waiting[phase], phase, t)):
                waiting[phase] -= 1
                last_dis[phase] = t
        total += waiting[0] + waiting[1] + len(links[0]) + len(links[1])
    for a in (0, 1):
        assert arrived[a] == waiting[a] + len(links[a]) + left[a], "vehicle conservation"
    return total


def condition(cond):
    scenario, short, vph, lost, downstream = cond
    run = lambda p, k, seeds: [simulate(p, k, scenario, short, vph, lost, downstream, s) for s in seeds]
    head = {"scenario": scenario, "short_cells": short, "vph": vph, "lost_s": lost, "downstream": downstream}
    dose, waits = [], {}
    for slot in SLOTS:
        res = {r: run(r, slot, TEST) for r in RULES}
        for r in RULES:
            diff = [a - b for a, b in zip(res[r], res["g0"])]
            lo, hi = base.boot_ci(diff, resamples=2000)
            dose.append({**head, "slot_s": slot, "rule": r, "wait": round(ab.mean(res[r]), 1),
                         "diff_vs_g0": round(ab.mean(diff), 1), "lo": round(lo, 1), "hi": round(hi, 1)})
        waits[slot] = res["g0"]
    slot = min(SLOTS, key=lambda s: ab.mean(run("g0", s, TRAIN)))
    plans = {g: ab.mean(run("fixed", g, TRAIN)) for g in product(ab.GREENS, ab.GREENS)}
    plan = min(plans, key=plans.get)
    fixed = run("fixed", plan, TEST)
    diff = [a - b for a, b in zip(waits[slot], fixed)]
    lo, hi = base.boot_ci(diff, resamples=2000)
    rhythm = {**head, "plan": f"{plan[0]}/{plan[1]}", "slot_s": slot, "fixed_wait": round(ab.mean(fixed), 1),
              "skip_minus_fixed": round(ab.mean(diff), 1), "lo": round(lo, 1), "hi": round(hi, 1)}
    return dose, rhythm


def run(processes=2):
    conds = list(product(("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4),
                         ("periodic", "irregular")))
    with Pool(processes) as pool:
        out = pool.map(condition, conds, chunksize=1)
    ab.write(HERE / "dose.csv", [row for d, _ in out for row in d])
    ab.write(HERE / "rhythm.csv", [r for _, r in out])


if __name__ == "__main__":
    run()
