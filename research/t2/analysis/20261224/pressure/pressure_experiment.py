"""Linear, occupancy-normalised and Gregoire back-pressure on two finite links. See PLAN.md."""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from receiving_cells_v15 import LinkConfig, ReceivingCells  # noqa: E402

CU, HEADWAY, LOST, HORIZON = 20, 2, 4, 1800
FIXED_SLOT, M, C_INF = 30, 2, 200.0
SCENARIOS = {
    "open": ((20, 60, 0), (20, 60, 0)),
    "one_block": ((5, 20, 0), (20, 60, 0)),
    "two_block": ((5, 20, 0), (5, 20, 30)),
}
POLICIES = ("fixed", "linear", "normalized", "gregoire")


def pressure(policy, q, c):
    if policy == "linear":
        return float(q)
    if policy == "normalized":
        return q / c
    x = q / c
    return min(1.0, (q / C_INF + (2 - c / C_INF) * x**M) / (1 + x ** (M - 1)))


def arrivals(seed, vph):
    rng = random.Random(f"{seed}:{vph}")
    return [(rng.random() < vph / 3600, rng.random() < vph / 3600) for _ in range(HORIZON)]


def choose(policy, waiting, links, cells, current):
    def key(a):
        q = min(waiting[a], CU)
        occupied = len(links[a])
        w = 0.0
        if q:
            w = max(pressure(policy, q, CU) - pressure(policy, occupied, cells[a]), 0.0)
        return (round(w, 12), q > 0 and occupied < cells[a], a == current)

    return max((0, 1), key=key)


def simulate(policy, scenario, vph, slot, seed, trace=None):
    spec = SCENARIOS[scenario]
    cells = [s[0] for s in spec]
    links = [ReceivingCells(LinkConfig(cells=n, downstream_green_s=g, downstream_offset_s=o))
             for n, g, o in spec]
    demand = arrivals(seed, vph)
    waiting, arrived, left, wait_s = [0, 0], [0, 0], [0, 0], [0, 0]
    last_dis = [-HEADWAY, -HEADWAY]
    phase, ready_at, blocked = 0, 0, 0
    period = FIXED_SLOT if policy == "fixed" else slot
    for t in range(HORIZON):
        for a in (0, 1):
            if links[a].tick(t) is not None:
                left[a] += 1
        for a in (0, 1):
            if demand[t][a]:
                waiting[a] += 1
                arrived[a] += 1
        if t and t % period == 0:
            new = 1 - phase if policy == "fixed" else choose(policy, waiting, links, cells, phase)
            if new != phase:
                phase, ready_at = new, t + LOST
            if trace is not None:
                trace.append(phase)
        if t >= ready_at and waiting[phase] and t - last_dis[phase] >= HEADWAY:
            if links[phase].accept((arrived[phase] - waiting[phase], phase, t)):
                waiting[phase] -= 1
                last_dis[phase] = t
            else:
                blocked += 1
        for a in (0, 1):
            wait_s[a] += waiting[a] + len(links[a])
    for a in (0, 1):
        assert arrived[a] == waiting[a] + len(links[a]) + left[a], "vehicle conservation"
    return {"wait_s": sum(wait_s), "wait_1": wait_s[0], "wait_2": wait_s[1],
            "left": sum(left), "arrived": sum(arrived), "blocked_green_s": blocked}


def boot_ci(diffs, resamples=10_000, seed=1):
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(resamples))
    return means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


def run(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows, raw = [], {}
    for scenario in SCENARIOS:
        for vph in (300, 500, 700):
            for slot in (10, 15, 20):
                for policy in POLICIES:
                    res = [simulate(policy, scenario, vph, slot, s) for s in range(100)]
                    raw[scenario, vph, slot, policy] = res
    for (scenario, vph, slot, policy), res in raw.items():
        base = raw[scenario, vph, slot, "linear"]
        diffs = [r["wait_s"] - b["wait_s"] for r, b in zip(res, base)]
        lo, hi = boot_ci(diffs)
        row = {"scenario": scenario, "vph": vph, "slot_s": slot, "policy": policy}
        row.update({k: round(sum(r[k] for r in res) / len(res), 1) for k in res[0]})
        row.update({"diff_vs_linear": round(sum(diffs) / len(diffs), 1),
                    "ci_lo": round(lo, 1), "ci_hi": round(hi, 1),
                    "seeds_better": sum(d < 0 for d in diffs), "seeds_worse": sum(d > 0 for d in diffs)})
        rows.append(row)
    with (out / "summary.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
