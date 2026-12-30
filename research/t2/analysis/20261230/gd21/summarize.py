"""Pooled residue table and K1-K4 verdicts of gd-21 (PLAN.md) from residue.csv and phase.csv here.

    python summarize.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = ("n", "pick_a", "est_a", "est_b", "socc", "pre_a", "skip", "skip_from_a", "skip_from_b",
        "cs_a_false", "cs_b_false")


def pool(rows, rs):
    """Sum KEYS over rows whose r is in rs."""
    out = {k: 0.0 for k in KEYS}
    for row in rows:
        if int(row["r"]) in rs:
            for k in KEYS:
                out[k] += float(row[k])
    return out


def main():
    rows = list(csv.DictReader(open(HERE / "residue.csv")))
    prow = list(csv.DictReader(open(HERE / "phase.csv")))
    bad = sum(int(r["k1_bad"]) for r in prow)
    print("| r | n | pick-A | pre-A | skip A->B | skip B->A | margin | S occ | cs A false | cs B false |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in range(0, 60, 2):
        d = pool(rows, {r})
        n = d["n"]
        print(f"| {r} | {n:,.0f} | {d['pick_a']/n:.3f} | {d['pre_a']/n:.3f} | {d['skip_from_a']/n:.3f} | "
              f"{d['skip_from_b']/n:.3f} | {(d['est_a']-d['est_b'])/n:+.2f} | {d['socc']/n:.2f} | "
              f"{d['cs_a_false']/n:.3f} | {d['cs_b_false']/n:.3f} |")
    lo, hi = pool(rows, {50, 52, 54}), pool(rows, {56, 58})
    pa_lo, pa_hi = lo["pick_a"] / lo["n"], hi["pick_a"] / hi["n"]
    pre_lo = lo["pre_a"] / lo["n"]
    ret_b = lo["n"] - lo["pick_a"]
    share = lo["skip_from_a"] / ret_b if ret_b else float("nan")
    sa_lo, sa_hi = lo["skip_from_a"] / lo["n"], hi["skip_from_a"] / hi["n"]
    print()
    print(f"K1 bad decisions {bad} -> {'yes' if bad == 0 else 'no'}")
    print(f"K2 pick-A r50-54 {pa_lo:.3f} (<=0.45), r56-58 {pa_hi:.3f} (>=0.55) -> "
          f"{'yes' if pa_lo <= 0.45 and pa_hi >= 0.55 else 'no'}")
    print(f"K3 pre-A r50-54 {pre_lo:.3f} (>=0.55), skip-from-A / returned B {share:.3f} (>=0.5) -> "
          f"{'yes' if pre_lo >= 0.55 and share >= 0.5 else 'no'}")
    print(f"K4 skip-from-A rate r50-54 {sa_lo:.3f} vs r56-58 {sa_hi:.3f}, diff {sa_lo-sa_hi:.3f} (>=0.15) -> "
          f"{'yes' if sa_lo - sa_hi >= 0.15 else 'no'}")
    for ph in range(0, 20, 2):
        ds = [float(r["delay"]) for r in prow if int(r["phase_s"]) == ph]
        print(f"phase {ph} mean delay {sum(ds)/len(ds):,.0f}")


if __name__ == "__main__":
    main()
