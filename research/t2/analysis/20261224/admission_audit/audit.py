"""Paired selector-only sensitivity; frozen simulator and discharge unchanged."""
import csv
import sys
from itertools import islice, product
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared_lane"))
import shared_lane as sl

LEGACY = sl.can_send
CHOOSE = sl.choose
SEEDS = range(450, 462)
SLOT = 15


def exact(lane, queue, links):
    if not queue:
        return False
    if lane == "fifo":
        return 0 not in links[queue[0][1]].occupied
    return any(0 not in links[k].occupied for _, k in islice(queue, sl.CU))


def simulate(variant, rule, lane, p, scenario, short, vph, lost, seed):
    counters = dict(false_positive=0, decision_disagreement=0, decisions=0)
    def choose(rule, lane, queues, links, current):
        sl.can_send = LEGACY
        old = CHOOSE(rule, lane, queues, links, current)
        sl.can_send = exact
        new = CHOOSE(rule, lane, queues, links, current)
        counters["false_positive"] += sum(
            LEGACY(lane, q, links) and not exact(lane, q, links) for q in queues
        )
        counters["decision_disagreement"] += old != new
        counters["decisions"] += 1
        return old if variant == "legacy" else new

    sl.choose = choose
    try:
        out = sl.simulate(rule, SLOT, lane, p, scenario, short, vph, lost, seed)
    finally:
        sl.choose = CHOOSE
        sl.can_send = LEGACY
    return {**out, **counters}


def cell(cond):
    lane, p, scenario, short, vph, lost = cond
    rows = []
    for seed, rule, variant in product(SEEDS, ("g0", "g1"), ("legacy", "exact")):
        head = dict(lane=lane, p=p, scenario=scenario, short=short, vph=vph, lost=lost,
                    seed=seed, rule=rule, variant=variant)
        rows.append({**head, **simulate(variant, rule, *cond, seed)})
    return rows


def run():
    conds = list(product(sl.LANES, (.5, .75), ("one_block", "two_block"),
                         (5,), (400, 500), (0, 4)))
    with Pool(4) as pool:
        rows = [r for group in pool.map(cell, conds) for r in group]
    with (HERE / "runs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "runs")


if __name__ == "__main__":
    run()
