"""Apply the criteria fixed in MECH_PLAN.md to mech_contrasts.csv. Prints markdown."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    with open(HERE / "mech_contrasts.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except ValueError:
                pass
    return rows


def cell(r):
    return (r["scenario"], r["p"], r["vph"])


def main():
    rows = load()
    by = defaultdict(dict)
    for r in rows:
        by[r["lane"], cell(r)][r["lost_mode"]] = r
    for lane in ("fifo", "bypass"):
        cells = {c: m for (ln, c), m in by.items() if ln == lane}
        win = {c: m for c, m in cells.items() if m["both"]["d_delay_hi"] < 0}
        n = len(win)
        print(f"## {lane}\n")
        print(f"K1: Δ delay below 0 under `both` in {n} of {len(cells)} cells.\n")
        print("| mode | Δ delay below 0 | above 0 | mean Δ delay |")
        print("| --- | --- | --- | --- |")
        for mode in ("both", "into_A", "into_B", "none"):
            ms = [m[mode] for m in cells.values()]
            print(f"| {mode} | {sum(r['d_delay_hi'] < 0 for r in ms)} | {sum(r['d_delay_lo'] > 0 for r in ms)} | "
                  f"{sum(r['d_delay'] for r in ms) / len(ms):,.0f} |")
        if not n:
            print("\nNo winning cells; K2-K5 not judged.\n")
            continue
        k2 = sum(m["both"]["d_futile_A_hi"] < 0 for m in win.values())
        k3a = sum(m["into_A"]["d_delay_hi"] < 0 for m in win.values())
        k3b = sum(m["into_B"]["d_delay_hi"] < 0 for m in win.values())
        k4 = sum(m["both"]["d_green_A_hi"] < 0 for m in win.values())
        k5 = sum(m["both"]["d_sred_share_hi"] < 0 for m in win.values())
        print(f"\nIn the {n} winning cells (W):")
        print(f"- K2 fewer futile switch-ins with g1: {k2} of {n} "
              f"(mean Δ {sum(m['both']['d_futile_A'] for m in win.values()) / n:.2f} per run)")
        print(f"- K3 Δ delay below 0 under `into_A`: {k3a} of {n}; under `into_B`: {k3b} of {n}")
        print(f"- K4 less green to A with g1: {k4} of {n} "
              f"(mean Δ {sum(m['both']['d_green_A'] for m in win.values()) / n:.1f} s)")
        print(f"- K5 lower share of A switch-ins during S red with g1: {k5} of {n}")
        print(f"- upstream-only agrees in sign with Δ delay: "
              f"{sum((m['both']['d_upstream'] > 0) == (m['both']['d_delay'] > 0) for m in win.values())} of {n}\n")


if __name__ == "__main__":
    main()
