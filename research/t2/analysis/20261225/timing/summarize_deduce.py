"""Judge DEDUCE_PLAN.md from deduce_contrasts.csv: observed boundary R* per (cell, L, slot), E0, E_L, E_Δ, E_λ, law errors."""
import csv
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q, G = 0.5, 30
REDS = (20, 30, 40, 50, 60, 70, 80)
LAWS = {"D1": lambda L, d, lam: 46.667,
        "D3": lambda L, d, lam: L + 41.667,
        "D4": lambda L, d, lam: 3.1111 * d,
        "D2": lambda L, d, lam: Q * G * 0.72724 / lam - G}


def load():
    out = {}
    for r in csv.DictReader(open(HERE / "deduce_contrasts.csv")):
        key = (r["scenario"], int(r["vph"]), float(r["p"]), int(r["short_cells"]), int(r["slot_s"]))
        out.setdefault(key, {})[int(r["red_s"])] = (float(r["d_delay"]), float(r["d_delay_lo"]), float(r["d_delay_hi"]))
    return out


def boundary(series):
    """None if no gain at R = 20; else smallest R not below 0, minus 5; 85 if below 0 everywhere."""
    if not series[20][2] < 0:
        return None
    for R in REDS:
        if not series[R][2] < 0:
            return R - 5
    return 85


def clip(x):
    return max(15.0, min(85.0, x))


def main():
    db = load()
    rows = []
    for key, series in sorted(db.items()):
        sc, vph, p, L, d = key
        rows.append((key, boundary(series)))
    have = [(k, b) for k, b in rows if b is not None]
    none = [k for k, b in rows if b is None]
    print(f"combinations with a boundary: {len(have)} of {len(rows)}; without a gain at R = 20: {len(none)}")

    def mean_b(sel):
        vals = [b for k, b in have if sel(k)]
        return (st.mean(vals), len(vals)) if vals else (None, 0)

    e0 = sum(1 for k, b in rows if k[3] == 5 and k[4] == 15 and b is not None)
    print(f"E0: cells with a boundary at L = 5, slot 15: {e0}/8 -> {'held' if e0 >= 4 else 'failed'}")
    m25, n25 = mean_b(lambda k: k[3] == 25 and k[4] == 15)
    m5, n5 = mean_b(lambda k: k[3] == 5 and k[4] == 15)
    if m25 is not None and m5 is not None:
        print(f"E_L: mean R*(L=25) - R*(L=5) at slot 15 = {m25 - m5:+.1f} s (n {n25}, {n5}) -> "
              f"{'supports D3' if m25 - m5 >= 10 else 'does not support D3'}")
    m20, n20 = mean_b(lambda k: k[3] == 5 and k[4] == 20)
    m10, n10 = mean_b(lambda k: k[3] == 5 and k[4] == 10)
    if m20 is not None and m10 is not None:
        print(f"E_Δ: mean R*(slot 20) - R*(slot 10) at L = 5 = {m20 - m10:+.1f} s (n {n20}, {n10}) -> "
              f"{'supports D4' if m20 - m10 >= 15 else 'does not support D4'}")
    mh, nh = mean_b(lambda k: k[3] == 5 and k[4] == 15 and k[2] == 0.75)
    ml, nl = mean_b(lambda k: k[3] == 5 and k[4] == 15 and k[2] == 0.5)
    if mh is not None and ml is not None:
        print(f"E_λ: mean R*(p .75) - R*(p .5) at L = 5, slot 15 = {mh - ml:+.1f} s (n {nh}, {nl}) -> "
              f"{'supports D2' if mh - ml <= -10 else 'does not support D2'}")
    else:
        print(f"E_λ: not computable (n {nh}, {nl})")
    print("\nmean absolute error per law (combinations with a boundary):")
    for name, f in LAWS.items():
        errs = [abs(clip(f(k[3], k[4], k[1] / 3600 * k[2])) - b) for k, b in have]
        mae = st.mean(errs) if errs else float("nan")
        print(f"  {name}: {mae:.1f} s {'(fits within 10 s)' if mae <= 10 else '(does not fit)'}")
    print("\n| cell | L | slot 10 | slot 15 | slot 20 |\n| --- | --- | --- | --- | --- |")
    cells = sorted({k[:3] for k in db})
    b = dict(rows)
    for c in cells:
        for L in (5, 15, 25):
            vals = [b[(*c, L, d)] for d in (10, 15, 20)]
            print(f"| {c[0]} {c[1]} p{c[2]} | {L} | " + " | ".join("—" if v is None else str(v) for v in vals) + " |")
    print("\nmean Δdelay by red (thousand veh·s), averaged over cells, per (L, slot):\n")
    print("| L | slot | " + " | ".join(f"R{r}" for r in REDS) + " |\n|" + " --- |" * (len(REDS) + 2))
    for L in (5, 15, 25):
        for d in (10, 15, 20):
            ms = [st.mean(db[(*c, L, d)][r][0] for c in cells) / 1000 for r in REDS]
            print(f"| {L} | {d} | " + " | ".join(f"{m:+.1f}" for m in ms) + " |")


if __name__ == "__main__":
    main()
