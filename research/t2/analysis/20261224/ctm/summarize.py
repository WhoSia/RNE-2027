"""Answer Q1-Q3 of PLAN.md from contrasts.csv and runs.csv. Prints markdown."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    with open(HERE / name, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except ValueError:
                pass
    return rows


def sign(x):
    return (x > 0) - (x < 0)


def key(r):
    return (r["p"], r["scenario"], r["short_cells"], r["vph"], r["lost_s"], r["slot_s"])


def main():
    con = load("contrasts.csv")
    runs = load("runs.csv")
    by = defaultdict(dict)
    for r in con:
        by[key(r)][r["model"], r["send_test"]] = r
    print("## Q1 sign of mean delay(g1) - delay(g0): old vs CTM (not_full)\n")
    print("| p | slot | agree | cells | old g1 worse (CI>0) | CTM g1 worse (CI>0) | old g1 better (CI<0) | CTM g1 better (CI<0) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for p in (1.0, 0.75, 0.5):
        for slot in (5.0, 15.0, 60.0):
            cells = [v for k, v in by.items() if k[0] == p and k[5] == slot]
            agree = sum(sign(c["old", "not_full"]["d_g1_g0"]) == sign(c["ctm", "not_full"]["d_g1_g0"]) for c in cells)
            ow = sum(c["old", "not_full"]["lo"] > 0 for c in cells)
            cw = sum(c["ctm", "not_full"]["lo"] > 0 for c in cells)
            ob = sum(c["old", "not_full"]["hi"] < 0 for c in cells)
            cb = sum(c["ctm", "not_full"]["hi"] < 0 for c in cells)
            print(f"| {p} | {slot:.0f} | {agree} | {len(cells)} | {ow} | {cw} | {ob} | {cb} |")
    allc = list(by.values())
    p1 = [c for k, c in by.items() if k[0] == 1.0]
    agree1 = sum(sign(c["old", "not_full"]["d_g1_g0"]) == sign(c["ctm", "not_full"]["d_g1_g0"]) for c in p1)
    print(f"\nAt p = 1: {agree1} of {len(p1)} cells agree ({100 * agree1 / len(p1):.0f} %).")
    lt = [c for k, c in by.items() if k[0] < 1.0]
    agree_lt = sum(sign(c["old", "not_full"]["d_g1_g0"]) == sign(c["ctm", "not_full"]["d_g1_g0"]) for c in lt)
    print(f"At p < 1: {agree_lt} of {len(lt)} cells agree ({100 * agree_lt / len(lt):.0f} %).\n")

    print("## Q2 focus cells (5 cells, 400-500 veh/h, p 0.5 and 0.75) with blocked-behind >= 10 s under g0\n")
    print("| slot | old | CTM | cells |")
    print("| --- | --- | --- | --- |")
    for slot in (5.0, 15.0, 60.0):
        cells = [v for k, v in by.items() if k[0] in (0.5, 0.75) and k[2] == 5 and k[3] in (400, 500) and k[5] == slot]
        o = sum(c["old", "not_full"]["behind_g0"] >= 10 for c in cells)
        m = sum(c["ctm", "not_full"]["behind_g0"] >= 10 for c in cells)
        print(f"| {slot:.0f} | {o} | {m} | {len(cells)} |")

    print("\n## Q3 CTM: sign of mean Δ under not_full vs entry\n")
    diff = sum(sign(c["ctm", "not_full"]["d_g1_g0"]) != sign(c["ctm", "entry"]["d_g1_g0"]) for c in allc)
    print(f"Sign differs in {diff} of {len(allc)} cells ({100 * diff / len(allc):.0f} %).")
    for slot in (5.0, 15.0, 60.0):
        cells = [v for k, v in by.items() if k[5] == slot]
        d = sum(sign(c["ctm", "not_full"]["d_g1_g0"]) != sign(c["ctm", "entry"]["d_g1_g0"]) for c in cells)
        print(f"- slot {slot:.0f} s: {d} of {len(cells)}")

    print("\n## Descriptive: means over all 96 conditions\n")
    agg = defaultdict(list)
    for r in runs:
        agg[r["model"], r["send_test"], r["rule"], r["slot_s"]].append(r)
    print("| model | send test | rule | slot | delay | blocked green s | blocked-behind s | left |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for (m, t, rule, slot), rs in sorted(agg.items()):
        mean = lambda k: sum(x[k] for x in rs) / len(rs)  # noqa: E731
        print(f"| {m} | {t} | {rule} | {slot:.0f} | {mean('delay'):,.0f} | {mean('blocked_s'):.1f} | "
              f"{mean('behind_s'):.1f} | {mean('left'):.1f} |")


if __name__ == "__main__":
    main()
