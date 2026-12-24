"""Apply the criteria fixed in PLAN.md to contrasts.csv. Prints markdown."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATE = 10.0


def load(path=HERE / "contrasts.csv"):
    with open(path, encoding="utf-8") as f:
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


def verdict(rows):
    focus = [r for r in rows if r["short_cells"] == 5 and r["vph"] in (400, 500) and r["p"] in (0.5, 0.75)]
    gated = [r for r in focus if r["behind_g0_fifo"] >= GATE]
    p1 = [r for r in rows if r["p"] == 1.0]
    p1_short5 = [r for r in p1 if r["short_cells"] == 5]
    out = {
        "focus": len(focus), "gated": len(gated),
        "P0_identical": sum(int(r["lanes_identical"]) for r in p1), "P0_cells": len(p1),
        "P0_delta_pos_mean": sum(r["d_fifo"] > 0 for r in p1_short5),
        "P0_delta_pos_ci": sum(r["d_fifo_lo"] > 0 for r in p1_short5), "P0_short5": len(p1_short5),
        "P2_I_below": sum(r["I_hi"] < 0 for r in gated),
        "P2_I_above": sum(r["I_lo"] > 0 for r in gated),
        "P3_delta_fifo_below": sum(r["d_fifo_hi"] < 0 for r in gated),
        "P4_not_increasing": sum(r["fifo_dose_increasing"] == 0 for r in gated),
        "sens_sign_disagree": sum(sign(r["up_I"]) != sign(r["I"]) for r in gated),
    }
    out["P1"] = out["gated"] >= 9
    out["P2"] = out["gated"] > 0 and out["P2_I_below"] * 2 > out["gated"]
    out["P3"] = out["P3_delta_fifo_below"] >= 1
    out["P4"] = out["gated"] > 0 and out["P4_not_increasing"] * 2 > out["gated"]
    return out, focus


def by_p(rows):
    lines = ["| p | cells | gate passed | I < 0 | I unclear | I > 0 | Δ_fifo < 0 | Δ_fifo > 0 | Δ_bypass > 0 |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p in (1.0, 0.75, 0.5, 0.25):
        rs = [r for r in rows if r["p"] == p]
        below = sum(r["I_hi"] < 0 for r in rs)
        above = sum(r["I_lo"] > 0 for r in rs)
        lines.append(f"| {p} | {len(rs)} | {sum(r['behind_g0_fifo'] >= GATE for r in rs)} | {below} | "
                     f"{len(rs) - below - above} | {above} | {sum(r['d_fifo_hi'] < 0 for r in rs)} | "
                     f"{sum(r['d_fifo_lo'] > 0 for r in rs)} | {sum(r['d_bypass_lo'] > 0 for r in rs)} |")
    return "\n".join(lines)


def focus_table(focus):
    lines = ["| scenario | veh/h | p | lost s | blocked-behind s | Δ_fifo [95 %] | Δ_bypass [95 %] | I [95 %] |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(focus, key=lambda r: (r["scenario"], r["vph"], -r["p"], r["lost_s"])):
        lines.append(f"| {r['scenario']} | {int(r['vph'])} | {r['p']} | {int(r['lost_s'])} | {r['behind_g0_fifo']:.0f} | "
                     f"{r['d_fifo']:,.0f} [{r['d_fifo_lo']:,.0f}, {r['d_fifo_hi']:,.0f}] | "
                     f"{r['d_bypass']:,.0f} [{r['d_bypass_lo']:,.0f}, {r['d_bypass_hi']:,.0f}] | "
                     f"{r['I']:,.0f} [{r['I_lo']:,.0f}, {r['I_hi']:,.0f}] |")
    return "\n".join(lines)


if __name__ == "__main__":
    rows = load(sys.argv[1] if len(sys.argv) > 1 else HERE / "contrasts.csv")
    v, focus = verdict(rows)
    print(v)
    print()
    print(by_p(rows))
    print()
    print(focus_table(focus))
