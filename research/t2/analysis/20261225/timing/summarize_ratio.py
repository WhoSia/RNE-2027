"""Judge F0-F4 of RATIO_PLAN.md from ratio_contrasts.csv and ratio_runs.csv."""
import csv
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q = 0.5


def load():
    con, runs = {}, {}
    for r in csv.DictReader(open(HERE / "ratio_contrasts.csv")):
        con.setdefault((int(r["lost_s"]), int(r["slot_s"])), []).append(r)
    for r in csv.DictReader(open(HERE / "ratio_runs.csv")):
        runs.setdefault((int(r["lost_s"]), int(r["slot_s"]), r["rule"]), []).append(r)
    return con, runs


def n_gain(rows):
    return sum(float(r["d_delay_hi"]) < 0 for r in rows)


def n_loss(rows):
    return sum(float(r["d_delay_lo"]) > 0 for r in rows)


def spread(ng, pts):
    vals = [ng[p] for p in pts]
    return max(vals) - min(vals)


def main():
    con, runs = load()
    ng = {p: n_gain(v) for p, v in con.items()}
    ratio_groups = {0.0: [(0, 10), (0, 15), (0, 20)], 0.2: [(2, 10), (3, 15), (4, 20)],
                    0.4: [(4, 10), (6, 15), (8, 20)], 0.6: [(6, 10), (9, 15), (12, 20)]}
    usable_pairs = {6: [(4, 10), (9, 15)], 8: [(2, 10), (12, 20)], 12: [(3, 15), (8, 20)]}
    lost_groups = {l: [p for p in ng if p[0] == l] for l in (0, 2, 4, 6, 8)}
    slot_groups = {d: [p for p in ng if p[1] == d] for d in (10, 15, 20)}
    f0 = ng[6, 15] >= 4
    f1a = all(spread(ng, g) <= 1 for g in ratio_groups.values())
    f1b = ng[9, 15] <= 1 and ng[12, 20] <= 1
    f2a = ng[9, 15] >= 4 and ng[12, 20] >= 4
    f2b = all(spread(ng, g) <= 1 for g in usable_pairs.values())
    f3 = all(spread(ng, g) <= 1 for g in lost_groups.values())
    f4 = all(spread(ng, g) <= 1 for g in slot_groups.values())
    print(f"F0 (6,15) n_gain {ng[6, 15]} -> {'held' if f0 else 'failed'}")
    print("F1 ratio groups:", {k: [ng[p] for p in g] for k, g in ratio_groups.items()},
          f"(a) {'held' if f1a else 'failed'}; (b) (9,15)={ng[9, 15]}, (12,20)={ng[12, 20]} -> {'held' if f1b else 'failed'}",
          f"-> F1 {'held' if f1a and f1b else 'failed'}")
    print("F2 usable-green pairs:", {k: [ng[p] for p in g] for k, g in usable_pairs.items()},
          f"split points >= 4: {'yes' if f2a else 'no'}; pairs within 1: {'yes' if f2b else 'no'}",
          f"-> F2 {'held' if f2a and f2b else 'failed'}")
    print("F3 lost groups:", {k: [ng[p] for p in sorted(g)] for k, g in lost_groups.items()}, f"-> {'held' if f3 else 'failed'}")
    print("F4 slot groups:", {k: [ng[p] for p in sorted(g)] for k, g in slot_groups.items()}, f"-> {'held' if f4 else 'failed'}")
    print("\n| ℓ | Δ | ℓ/Δ | Δ − ℓ | gain cells | loss cells | mean Δdelay (k veh·s) | switch share g0 | g1 | s* 650 / 700 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for (l, d) in sorted(ng, key=lambda p: (p[0] / p[1], p[1])):
        rows = con[l, d]
        md = st.mean(float(r["d_delay"]) for r in rows) / 1000
        s0 = st.mean(float(r["switch_share"]) for r in runs[l, d, "g0"])
        s1 = st.mean(float(r["switch_share"]) for r in runs[l, d, "g1"])
        sstar = " / ".join("∞" if l == 0 else f"{(1 - 2 * v / 3600 / Q) * d / l:.2f}" for v in (650, 700))
        print(f"| {l} | {d} | {l / d:.2f} | {d - l} | {ng[l, d]} | {n_loss(rows)} | {md:+.1f} | {s0:.2f} | {s1:.2f} | {sstar} |")


if __name__ == "__main__":
    main()
