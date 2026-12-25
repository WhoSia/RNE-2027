"""Judge W0-W2 of HOLD_PLAN.md from hold_contrasts.csv. Prints verdicts and markdown tables."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
REDS = ("40", "50", "60")
PAIRS = ("g1-g0", "g1h-g0", "g1h-g0h", "g0h-g0", "g1h-g1")


def load():
    rows = list(csv.DictReader(open(HERE / "hold_contrasts.csv")))
    return {(r["lane"], r["pair"], r["red_s"], r["scenario"], r["vph"], r["p"]): r for r in rows}


def cells(db):
    return sorted({k[3:] for k in db})


def sign(r, key="d_delay"):
    return -1 if float(r[f"{key}_hi"]) < 0 else 1 if float(r[f"{key}_lo"]) > 0 else 0


def below(db, lane, pair, red):
    return sum(sign(db[lane, pair, red, *c]) < 0 for c in cells(db))


def above(db, lane, pair, red):
    return sum(sign(db[lane, pair, red, *c]) > 0 for c in cells(db))


def verdicts(db, lane):
    w0a, w0b = below(db, lane, "g1-g0", "40"), below(db, lane, "g1-g0", "60")
    w1, w2 = below(db, lane, "g1h-g0", "60"), below(db, lane, "g1h-g0h", "60")
    return {"W0": (w0a >= 4 and w0b <= 2, f"g1-g0 below 0: red 40 {w0a}/8, red 60 {w0b}/8"),
            "W1": (w1 >= 4, f"g1h-g0 below 0 at red 60: {w1}/8"),
            "W2": (w2 >= 4, f"g1h-g0h below 0 at red 60: {w2}/8")}


def count_table(db, lane):
    out = ["| pair | red 40 | red 50 | red 60 |", "| --- | --- | --- | --- |"]
    for pair in PAIRS:
        out.append(f"| {pair} | " + " | ".join(f"{below(db, lane, pair, r)} / {above(db, lane, pair, r)}"
                                              for r in REDS) + " |")
    return "\n".join(out)


def cell_table(db, lane, pair):
    out = ["| cell | red 40 | red 50 | red 60 |", "| --- | --- | --- | --- |"]
    for c in cells(db):
        line = [f"{c[0]} {c[1]} p{c[2]}"]
        for r in REDS:
            row = db[lane, pair, r, *c]
            s = sign(row)
            line.append(f"{float(row['d_delay']) / 1000:+.1f}{'↓' if s < 0 else '↑' if s > 0 else ''}")
        out.append("| " + " | ".join(line) + " |")
    return "\n".join(out)


def main():
    db = load()
    for lane in ("fifo", "bypass"):
        print(f"\n## {lane}")
        for k, v in verdicts(db, lane).items():
            print(k, v)
        print(f"\n### {lane}: cells with Δdelay below 0 / above 0 (of 8)\n")
        print(count_table(db, lane))
        for pair in PAIRS:
            print(f"\n### {lane}: Δdelay {pair} (thousand veh·s; ↓/↑ interval below/above 0)\n")
            print(cell_table(db, lane, pair))


if __name__ == "__main__":
    main()
