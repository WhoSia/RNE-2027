"""Apply the criteria fixed in C2_PLAN.md to c2_contrasts.csv. Prints markdown."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATE = 10.0


def load():
    with open(HERE / "c2_contrasts.csv", encoding="utf-8") as f:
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


def focus(rows, test="entry", slot=15):
    return [r for r in rows if r["send_test"] == test and r["slot_s"] == slot and r["short_cells"] == 5
            and r["vph"] in (400, 500) and r["p"] in (0.5, 0.75)]


def judge(cells, gated_by=None):
    gated = [r for r in cells if r["behind_g0_fifo"] >= GATE] if gated_by is None else gated_by
    return {
        "gated": len(gated),
        "P2_I_below": sum(r["I_hi"] < 0 for r in gated),
        "P2_I_above": sum(r["I_lo"] > 0 for r in gated),
        "P3_d_fifo_below": sum(r["d_fifo_hi"] < 0 for r in gated),
        "P4_not_increasing": sum(r.get("fifo_dose_increasing", 1) == 0 for r in gated),
        "sens_sign_disagree": sum(sign(r["up_I"]) != sign(r["I"]) for r in gated),
    }, gated


def main():
    rows = load()
    p1 = [r for r in rows if r["p"] == 1.0 and r["send_test"] == "entry"]
    print(f"P0: lanes identical at p = 1 in {int(sum(r['lanes_identical'] for r in p1))} of {len(p1)} cells.\n")
    f15 = focus(rows)
    out, gated = judge(f15)
    print(f"P1: gate passed in {out['gated']} of {len(f15)} focus cells (need 9).\n")
    print("| cell | behind g0 | Δ fifo [CI] | Δ bypass [CI] | I [CI] |")
    print("| --- | --- | --- | --- | --- |")
    for r in sorted(f15, key=lambda r: (r["scenario"], r["p"], r["vph"], r["lost_s"])):
        mark = "" if r["behind_g0_fifo"] >= GATE else " (not gated)"
        print(f"| {r['scenario']} p{r['p']} {int(r['vph'])} lost{int(r['lost_s'])}{mark} | {r['behind_g0_fifo']:.0f} | "
              f"{r['d_fifo']:,.0f} [{r['d_fifo_lo']:,.0f}, {r['d_fifo_hi']:,.0f}] | "
              f"{r['d_bypass']:,.0f} [{r['d_bypass_lo']:,.0f}, {r['d_bypass_hi']:,.0f}] | "
              f"{r['I']:,.0f} [{r['I_lo']:,.0f}, {r['I_hi']:,.0f}] |")
    print(f"\nP2: I below 0 in {out['P2_I_below']}, above 0 in {out['P2_I_above']} of {out['gated']} gated cells.")
    print(f"P3: Δ_fifo below 0 in {out['P3_d_fifo_below']} gated cells.")
    print(f"P4: delay not increasing in g in {out['P4_not_increasing']} of {out['gated']} gated cells.")
    print(f"Upstream-only sign disagreement with I: {out['sens_sign_disagree']} of {out['gated']}.\n")
    keys = {(r["scenario"], r["p"], r["vph"], r["lost_s"]) for r in gated}
    for test, slot in (("entry", 60), ("not_full", 15)):
        cells = [r for r in focus(rows, test, slot) if (r["scenario"], r["p"], r["vph"], r["lost_s"]) in keys]
        o, _ = judge(cells, gated_by=cells)
        print(f"Secondary {test}, {slot} s, same gated cells: I below {o['P2_I_below']}, above {o['P2_I_above']}, "
              f"Δ_fifo below {o['P3_d_fifo_below']} of {o['gated']}.")
    allc = [r for r in rows if r["send_test"] == "entry" and r["slot_s"] == 15 and r["p"] < 1]
    print(f"\nExploratory, all {len(allc)} p < 1 cells at 15 s: I below 0 in {sum(r['I_hi'] < 0 for r in allc)}, "
          f"above 0 in {sum(r['I_lo'] > 0 for r in allc)}; Δ_fifo below 0 in {sum(r['d_fifo_hi'] < 0 for r in allc)}, "
          f"above 0 in {sum(r['d_fifo_lo'] > 0 for r in allc)}.")


if __name__ == "__main__":
    main()
