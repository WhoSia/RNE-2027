"""Factor tie-breaking and skip override independently, with paired fresh seeds."""
import csv
from itertools import product
from multiprocessing import Pool
from statistics import mean
import audit

sl = audit.sl
VARIANTS = ("LL", "EL", "LE", "EE")
PRED = {"L": audit.LEGACY, "E": audit.exact}
SEEDS = range(470, 478)


def selector(variant):
    tie, skip = map(PRED.get, variant)
    def choose(rule, lane, queues, links, current):
        def key(a):
            return (round(sl.weight(rule, queues[a], links), 9),
                    tie(lane, queues[a], links), a == current)
        pick = max((0, 1), key=key)
        if rule != "linear" and not skip(lane, queues[pick], links) and skip(lane, queues[1-pick], links):
            return 1-pick
        return pick
    return choose


def simulate(variant, rule, slot, lane, scenario, seed):
    sl.choose = selector(variant)
    try:
        return sl.simulate(rule, slot, lane, .5, scenario, 5, 500, 0, seed)
    finally:
        sl.choose = audit.CHOOSE


def test_endpoints():
    for variant, predicate in (("LL", audit.LEGACY), ("EE", audit.exact)):
        for rule, lane, slot in product(("g0", "g1"), sl.LANES, (5, 15, 60)):
            sl.can_send = predicate
            try:
                expected = sl.simulate(rule, slot, lane, .5, "two_block", 5, 500, 0, 469)
            finally:
                sl.can_send = audit.LEGACY
            assert expected == simulate(variant, rule, slot, lane, "two_block", 469)
    print("24 endpoint parity checks passed")


def cell(cond):
    lane, scenario, slot, rule = cond
    rows, values = [], {}
    for seed, variant in product(SEEDS, VARIANTS):
        value = simulate(variant, rule, slot, lane, scenario, seed)
        values[seed, variant] = value
        rows.append(dict(lane=lane, scenario=scenario, slot=slot, rule=rule,
                         seed=seed, variant=variant, **value))
    head = dict(lane=lane, scenario=scenario, slot=slot, rule=rule)
    for metric in ("wait", "upstream", "blocked_s", "left"):
        for variant in VARIANTS[1:]:
            head[f"{metric}_{variant}_minus_LL"] = round(mean(
                values[s, variant][metric]-values[s, "LL"][metric] for s in SEEDS),3)
        head[f"{metric}_interaction"] = round(mean(
            values[s,"EE"][metric]-values[s,"EL"][metric]-values[s,"LE"][metric]+values[s,"LL"][metric]
            for s in SEEDS),3)
    return rows, head


def write(name, rows):
    with (audit.HERE / name).open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run():
    test_endpoints()
    conds=list(product(sl.LANES, ("one_block", "two_block"), (5,15,60), ("g0","g1")))
    with Pool(4) as pool:
        results=pool.map(cell, conds)
    write("factor_runs.csv", [r for rows,_ in results for r in rows])
    write("factor_contrasts.csv", [c for _,c in results])
    print(len(conds)*len(SEEDS)*len(VARIANTS), "runs")


if __name__=="__main__":
    run()
