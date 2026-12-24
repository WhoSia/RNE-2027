"""Apply the criteria fixed in HEAVY_PLAN.md to heavy_contrasts.csv. Prints markdown."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPLICATE = {("one_block", 0.75, 600), ("one_block", 0.75, 700), ("one_block", 0.5, 700), ("two_block", 0.5, 700)}


def load():
    with open(HERE / "heavy_contrasts.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except ValueError:
                pass
    return rows


def main():
    rows = load()
    ctrl = [r for r in rows if r["p"] == 1.0]
    main_ = [r for r in rows if r["p"] < 1.0]
    print(f"H0: fifo = bypass at p = 1 in {int(sum(r['lanes_identical'] for r in ctrl))} of {len(ctrl)} control cells.\n")

    rep = [r for r in main_ if (r["scenario"], r["p"], r["vph"]) in REPLICATE and r["lost_s"] == 4]
    print("H1 replication (lost 4 s):\n")
    print("| cell | Δ fifo [CI] | I [CI] |")
    print("| --- | --- | --- |")
    for r in rep:
        print(f"| {r['scenario']} p{r['p']} {int(r['vph'])} | {r['d_fifo']:,.0f} [{r['d_fifo_lo']:,.0f}, {r['d_fifo_hi']:,.0f}] | "
              f"{r['I']:,.0f} [{r['I_lo']:,.0f}, {r['I_hi']:,.0f}] |")
    print(f"\nH1: Δ_fifo below 0 in {sum(r['d_fifo_hi'] < 0 for r in rep)} of {len(rep)} (need 3).\n")

    series = defaultdict(dict)
    for r in main_:
        series[r["scenario"], r["p"], r["vph"]][r["lost_s"]] = r
    mono = sum(all(s[a]["d_fifo"] > s[b]["d_fifo"] for a, b in ((0, 2), (2, 4), (4, 6))) for s in series.values())
    zero_below = sum(r["d_fifo_hi"] < 0 for r in main_ if r["lost_s"] == 0)
    print(f"H2: Δ_fifo strictly decreasing in lost time in {mono} of {len(series)} series; "
          f"interval below 0 at 0 s lost time in {zero_below} cells (need 0).\n")
    print("| lost s | Δ_fifo below 0 | above 0 | mean Δ_fifo |")
    print("| --- | --- | --- | --- |")
    for lost in (0, 2, 4, 6):
        c = [r for r in main_ if r["lost_s"] == lost]
        print(f"| {lost} | {sum(r['d_fifo_hi'] < 0 for r in c)} | {sum(r['d_fifo_lo'] > 0 for r in c)} | "
              f"{sum(r['d_fifo'] for r in c) / len(c):,.0f} |")

    h3 = [r for r in main_ if r["lost_s"] >= 4 and r["behind_g0_fifo"] >= 10 and r["d_fifo_hi"] < 0]
    print(f"\nH3: {len(h3)} cells qualify (lost >= 4, behind >= 10 s, Δ_fifo below 0). "
          f"I below 0 in {sum(r['I_hi'] < 0 for r in h3)}, above 0 in {sum(r['I_lo'] > 0 for r in h3)}.")
    print(f"H4: g1 switches less than g0 (interval below 0) in {sum(r['sw_d_fifo_hi'] < 0 for r in h3)} of {len(h3)}.")
    print(f"Upstream-only sign agrees with Δ_fifo in "
          f"{sum((r['up_d_fifo'] > 0) == (r['d_fifo'] > 0) for r in main_)} of {len(main_)} cells.\n")

    print("Blocked green against delay, fifo, g1 − g0 (cells where blocked green fell):")
    fell = [r for r in main_ if r["bl_d_fifo_hi"] < 0]
    print(f"blocked green fell in {len(fell)} of {len(main_)}; delay fell in {sum(r['d_fifo_hi'] < 0 for r in fell)}, "
          f"rose in {sum(r['d_fifo_lo'] > 0 for r in fell)}.")


if __name__ == "__main__":
    main()
