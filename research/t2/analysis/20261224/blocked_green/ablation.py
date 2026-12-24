"""Blocked-green ablation. See PLAN.md. Model as ../pressure, with lost time, slot and fixed split free."""
import csv
import random
import sys
from functools import lru_cache
from itertools import product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pressure"))
import pressure_experiment as base  # noqa: E402

CU, HEADWAY, HORIZON = base.CU, base.HEADWAY, base.HORIZON
RULES = ("linear", "linear_skip", "normalized", "gregoire")
SLOTS = (5, 10, 15, 20, 30, 60)
GREENS = (10, 20, 30, 40, 50)
TRAIN, TEST = range(100, 120), range(150, 200)


@lru_cache(maxsize=None)
def demand(seed, vph):
    return tuple(base.arrivals(seed, vph))


def links_for(scenario, short):
    other = (short, 20, 30) if scenario == "two_block" else (20, 60, 0)
    return ((short, 20, 0), other)


def choose(rule, waiting, links, cells, current):
    if rule != "linear_skip":
        return base.choose(rule, waiting, links, cells, current)
    pick = base.choose("linear", waiting, links, cells, current)
    other = 1 - pick
    if len(links[pick]) >= cells[pick] and waiting[other] and len(links[other]) < cells[other]:
        return other
    return pick


def simulate(policy, param, scenario, short, vph, lost, seed):
    """policy 'fixed': param = (green_1, green_2). Otherwise param = slot seconds."""
    spec = links_for(scenario, short)
    cells = [s[0] for s in spec]
    links = [base.ReceivingCells(base.LinkConfig(cells=n, downstream_green_s=g, downstream_offset_s=o))
             for n, g, o in spec]
    arr = demand(seed, vph)
    waiting, arrived, left = [0, 0], [0, 0], [0, 0]
    last_dis = [-HEADWAY, -HEADWAY]
    phase, ready_at, blocked, total, switch_at = 0, 0, 0, 0, 0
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
            else:
                blocked += 1
        total += waiting[0] + waiting[1] + len(links[0]) + len(links[1])
    for a in (0, 1):
        assert arrived[a] == waiting[a] + len(links[a]) + left[a], "vehicle conservation"
    return total, blocked


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    scenario, short, vph, lost = cond
    run = lambda p, k, seeds: [simulate(p, k, scenario, short, vph, lost, s) for s in seeds]
    head = {"scenario": scenario, "short_cells": short, "vph": vph, "lost_s": lost}
    cells, adaptive = [], {}
    for slot in SLOTS:
        res = {r: run(r, slot, TEST) for r in RULES}
        for r in RULES[1:]:
            dw = [a[0] - b[0] for a, b in zip(res[r], res["linear"])]
            db = [a[1] - b[1] for a, b in zip(res[r], res["linear"])]
            lo, hi = base.boot_ci(dw, resamples=2000)
            cells.append({**head, "slot_s": slot, "rule": r, "d_blocked_s": round(mean(db), 2),
                          "d_wait": round(mean(dw), 1), "d_wait_lo": round(lo, 1), "d_wait_hi": round(hi, 1),
                          "linear_wait": round(mean([x[0] for x in res["linear"]]), 1),
                          "linear_blocked_s": round(mean([x[1] for x in res["linear"]]), 2)})
        adaptive.update({(r, slot): res[r] for r in RULES})
    train = {k: mean([x[0] for x in run(k[0], k[1], TRAIN)]) for k in adaptive}
    plans = {g: mean([x[0] for x in run("fixed", g, TRAIN)]) for g in product(GREENS, GREENS)}
    plan = min(plans, key=plans.get)
    fixed = [x[0] for x in run("fixed", plan, TEST)]
    tuned = [{**head, "family": "fixed", "param": f"{plan[0]}/{plan[1]}", "wait": round(mean(fixed), 1),
              "diff_vs_fixed": 0.0, "lo": 0.0, "hi": 0.0}]
    for r in RULES:
        slot = min(SLOTS, key=lambda s: train[r, s])
        waits = [x[0] for x in adaptive[r, slot]]
        diff = [a - b for a, b in zip(waits, fixed)]
        lo, hi = base.boot_ci(diff, resamples=2000)
        tuned.append({**head, "family": r, "param": str(slot), "wait": round(mean(waits), 1),
                      "diff_vs_fixed": round(mean(diff), 1), "lo": round(lo, 1), "hi": round(hi, 1)})
    return cells, tuned


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(processes=2):
    conds = list(product(("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4)))
    with Pool(processes) as pool:
        out = pool.map(condition, conds, chunksize=1)
    cells = [row for c, _ in out for row in c]
    tuned = [row for _, t in out for row in t]
    write(HERE / "cells.csv", cells)
    write(HERE / "tuned.csv", tuned)
    return cells, tuned


if __name__ == "__main__":
    run()
