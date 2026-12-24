"""Shared-lane spillback test of the occupancy penalty. See PLAN.md (committed before the run, ceccaf0).

Approach A has one lane with two movements: to the short link S and to an open link T.
`fifo`: only the front vehicle may leave. `bypass`: the first of the first C_u vehicles whose link accepts leaves.
At p = 1 both reduce to the model of ../blocked_green and ../penalty_rhythm.
"""
import csv
import random
import sys
from collections import deque
from functools import lru_cache
from itertools import islice, product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "blocked_green"))
import ablation as ab  # noqa: E402

base = ab.base
CU, HEADWAY, HORIZON = base.CU, base.HEADWAY, base.HORIZON
RULES = ("linear", "queue_only", "g0", "g0.5", "g1", "g1.5")
SLOTS = (5, 15, 30, 60)
TRAIN, TEST = range(300, 320), range(350, 400)
LANES = ("fifo", "bypass")
PS = (1.0, 0.75, 0.5, 0.25)
OPEN = (20, 60, 0)
S, T, B = 0, 1, 2  # link indices


@lru_cache(maxsize=None)
def dest_draws(seed):
    """One uniform per A arrival, in arrival order. Same for every rule, lane and p."""
    rng = random.Random(f"dest:{seed}")
    return tuple(rng.random() for _ in range(HORIZON))


def make_links(scenario, short):
    s_spec, b_spec = ab.links_for(scenario, short)
    return [base.ReceivingCells(base.LinkConfig(cells=n, downstream_green_s=g, downstream_offset_s=o))
            for n, g, o in (s_spec, OPEN, b_spec)]


def full(link):
    return len(link) >= link.config.cells


def can_send(lane, queue, links):
    if not queue:
        return False
    if lane == "fifo":
        return not full(links[queue[0][1]])
    return any(not full(links[k]) for _, k in islice(queue, CU))


def weight(rule, queue, links):
    if not queue:
        return 0.0
    if rule == "queue_only":
        return float(min(len(queue), CU))
    g = 0.0 if rule == "linear" else float(rule[1:])
    counts = {}
    for _, k in islice(queue, CU):
        counts[k] = counts.get(k, 0) + 1
    w = 0.0
    for k, q in counts.items():
        factor = (CU / links[k].config.cells) ** g
        w += max(q - factor * len(links[k]), 0.0)
    return w


def choose(rule, lane, queues, links, current):
    def key(a):
        return (round(weight(rule, queues[a], links), 9), can_send(lane, queues[a], links), a == current)

    pick = max((0, 1), key=key)
    if rule != "linear" and not can_send(lane, queues[pick], links) and can_send(lane, queues[1 - pick], links):
        return 1 - pick
    return pick


def discharge(lane, queue, links, t, approach):
    """Try to move one vehicle across the stopline. Returns (moved_link or None, blocked, blocked_behind)."""
    if lane == "fifo":
        vid, k = queue[0]
        if 0 not in links[k].occupied:
            links[k].accept((vid, approach, t))
            queue.popleft()
            return k, 0, 0
        behind = any(0 not in links[j].occupied for _, j in islice(queue, 1, CU))
        return None, 1, int(behind)
    for i, (vid, k) in enumerate(islice(queue, CU)):
        if 0 not in links[k].occupied:
            links[k].accept((vid, approach, t))
            del queue[i]
            return k, 0, 0
    return None, 1, 0


def simulate(rule, slot, lane, p, scenario, short, vph, lost, seed):
    links = make_links(scenario, short)
    arr = ab.demand(seed, vph)
    u = dest_draws(seed)
    queues = [deque(), deque()]
    arrived, crossed = [0, 0], [0, 0]
    entered, left = [0, 0, 0], [0, 0, 0]
    in_queue = [0, 0, 0]  # queued vehicles by destination link
    last_dis = [-HEADWAY, -HEADWAY]
    phase, ready_at = 0, 0
    out = dict.fromkeys(("wait", "upstream", "blocked_s", "behind_s", "wait_S", "wait_T", "wait_B"), 0)
    for t in range(HORIZON):
        for k in (S, T, B):
            if links[k].tick(t) is not None:
                left[k] += 1
        for a in (0, 1):
            if arr[t][a]:
                k = B if a == 1 else (S if u[arrived[0]] < p else T)
                queues[a].append((arrived[a], k))
                in_queue[k] += 1
                arrived[a] += 1
        if t and t % slot == 0:
            new = choose(rule, lane, queues, links, phase)
            if new != phase:
                phase, ready_at = new, t + lost
        if t >= ready_at and queues[phase] and t - last_dis[phase] >= HEADWAY:
            k, blocked, behind = discharge(lane, queues[phase], links, t, phase)
            if k is not None:
                in_queue[k] -= 1
                entered[k] += 1
                crossed[phase] += 1
                last_dis[phase] = t
            out["blocked_s"] += blocked
            out["behind_s"] += behind
        up = len(queues[0]) + len(queues[1])
        out["upstream"] += up
        out["wait"] += up + sum(len(x) for x in links)
        for name, k in (("wait_S", S), ("wait_T", T), ("wait_B", B)):
            out[name] += in_queue[k] + len(links[k])
    for a in (0, 1):
        assert arrived[a] == len(queues[a]) + crossed[a], "approach conservation"
    for k in (S, T, B):
        assert entered[k] == len(links[k]) + left[k], "link conservation"
        assert in_queue[k] == sum(1 for q in queues for _, j in q if j == k), "destination count"
    out["left"] = sum(left)
    out["crossed"] = sum(crossed)
    return out


def mean(xs):
    return sum(xs) / len(xs)


def condition(cond):
    p, scenario, short, vph, lost = cond
    head = {"p": p, "scenario": scenario, "short_cells": short, "vph": vph, "lost_s": lost}
    runs, test, tuned = [], {}, {}
    for lane in LANES:
        for rule in RULES:
            train = {s: mean([simulate(rule, s, lane, p, scenario, short, vph, lost, x)["wait"] for x in TRAIN])
                     for s in SLOTS}
            tuned[lane, rule] = min(SLOTS, key=lambda s: train[s])
            for s in SLOTS:
                res = [simulate(rule, s, lane, p, scenario, short, vph, lost, x) for x in TEST]
                test[lane, rule, s] = res
                row = {**head, "lane": lane, "rule": rule, "slot_s": s, "tuned": int(s == tuned[lane, rule]),
                       "train_wait": round(train[s], 1)}
                row.update({k: round(mean([r[k] for r in res]), 2) for k in res[0]})
                runs.append(row)

    def series(lane, rule, key="wait", slot=None):
        return [r[key] for r in test[lane, rule, slot or tuned[lane, rule]]]

    def ci(d):
        lo, hi = base.boot_ci(d, resamples=2000)
        return round(mean(d), 1), round(lo, 1), round(hi, 1)

    con = dict(head)
    for key, tag in (("wait", ""), ("upstream", "up_")):
        delta = {}
        for lane in LANES:
            delta[lane] = [a - b for a, b in zip(series(lane, "g1", key), series(lane, "g0", key))]
            con[f"{tag}d_{lane}"], con[f"{tag}d_{lane}_lo"], con[f"{tag}d_{lane}_hi"] = ci(delta[lane])
        inter = [f - b for f, b in zip(delta["fifo"], delta["bypass"])]
        con[f"{tag}I"], con[f"{tag}I_lo"], con[f"{tag}I_hi"] = ci(inter)
    con["slot_g0_fifo"], con["slot_g1_fifo"] = tuned["fifo", "g0"], tuned["fifo", "g1"]
    con["slot_g0_bypass"], con["slot_g1_bypass"] = tuned["bypass", "g0"], tuned["bypass", "g1"]
    con["behind_g0_fifo"] = round(mean(series("fifo", "g0", "behind_s")), 2)
    con["behind_g0_bypass"] = round(mean(series("bypass", "g0", "behind_s")), 2)
    dose = [mean(series("fifo", r)) for r in ("g0", "g0.5", "g1", "g1.5")]
    con["fifo_dose_increasing"] = int(all(b > a for a, b in zip(dose, dose[1:])))
    dose_b = [mean(series("bypass", r)) for r in ("g0", "g0.5", "g1", "g1.5")]
    con["bypass_dose_increasing"] = int(all(b > a for a, b in zip(dose_b, dose_b[1:])))
    con["lanes_identical"] = int(all(test["fifo", r, s] == test["bypass", r, s] for r in RULES for s in SLOTS))
    return runs, con


def conditions():
    return list(product(PS, ("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4)))


def run(processes=4):
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    ab.write(HERE / "runs.csv", [row for r, _ in out for row in r])
    ab.write(HERE / "contrasts.csv", [c for _, c in out])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
