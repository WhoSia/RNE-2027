"""Judge T0-T3 of PLAN.md from timing_contrasts.csv. Prints markdown tables and the verdicts."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETTINGS = (("0", "60"), ("3", "60"), ("6", "60"), ("9", "60"), ("12", "60"),
            ("0", "45"), ("0", "90"), ("0", "50"), ("0", "70"), ("0", "irregular"))
LOCK, NOLOCK = ("45", "60", "90"), ("50", "70", "irregular")


def load():
    rows = list(csv.DictReader(open(HERE / "timing_contrasts.csv")))
    return {(r["lane"], r["lost_s"], r["phase_s"], r["cycle"], r["scenario"], r["vph"], r["p"]): r for r in rows}


def cells(db):
    return sorted({k[4:] for k in db})


def mark(r):
    m, lo, hi = float(r["d_delay"]), float(r["d_delay_lo"]), float(r["d_delay_hi"])
    return m, (-1 if hi < 0 else 1 if lo > 0 else 0)


def table(db, lane, lost):
    head = "| cell | " + " | ".join(f"φ{p}/{c}" for p, c in SETTINGS) + " |"
    out = [head, "|" + " --- |" * (len(SETTINGS) + 1)]
    for c in cells(db):
        line = [f"{c[0]} {c[1]} p{c[2]}"]
        for p, cy in SETTINGS:
            m, s = mark(db[lane, lost, p, cy, *c])
            line.append(f"{m / 1000:+.1f}{'↓' if s < 0 else '↑' if s > 0 else ''}")
        out.append("| " + " | ".join(line) + " |")
    return "\n".join(out)


def verdicts(db, lane):
    cs = cells(db)
    below = lambda lost, p, cy: sum(mark(db[lane, lost, p, cy, *c])[1] < 0 for c in cs)  # noqa: E731
    above = lambda lost, p, cy: sum(mark(db[lane, lost, p, cy, *c])[1] > 0 for c in cs)  # noqa: E731
    t0 = below("6", "0", "60")
    flips = 0
    for c in cs:
        signs = {(mark(db[lane, "6", p, "60", *c])[0] > 0) - (mark(db[lane, "6", p, "60", *c])[0] < 0)
                 for p in ("0", "3", "6", "9", "12")}
        flips += len(signs) > 1
    lock = sum(below("6", "0", cy) for cy in LOCK) / 3
    nolock = sum(below("6", "0", cy) for cy in NOLOCK) / 3
    t3 = sum(below("0", p, cy) for p, cy in SETTINGS)
    return {
        "T0": (t0 >= 4, f"{t0}/8 below 0 at φ0/60 s/lost 6"),
        "T1": (flips >= 5, f"sign not the same across five phases in {flips}/8 cells"),
        "T2": (lock > nolock, f"avg cells below 0: 45/60/90 = {lock:.2f}, 50/70/irregular = {nolock:.2f}"),
        "T3": (t3 == 0, f"{t3} of 80 cell-settings below 0 at lost 0"),
        "per_setting_lost6": {f"φ{p}/{cy}": (below("6", p, cy), above("6", p, cy)) for p, cy in SETTINGS},
        "per_setting_lost0": {f"φ{p}/{cy}": (below("0", p, cy), above("0", p, cy)) for p, cy in SETTINGS},
    }


def main():
    db = load()
    for lane in ("fifo", "bypass"):
        print(f"\n## {lane}")
        for k, v in verdicts(db, lane).items():
            print(k, v)
        for lost in ("6", "0"):
            print(f"\n### {lane}, lost {lost} s — mean Δdelay (g1 − g0), thousand veh·s; ↓/↑ = interval below/above 0\n")
            print(table(db, lane, lost))


if __name__ == "__main__":
    main(*sys.argv[1:])
