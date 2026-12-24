"""Judge U0-U2 of REDGREEN_PLAN.md from redgreen_contrasts.csv. Prints verdicts and markdown tables."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
GREENS, REDS = ("20", "25", "30"), ("40", "50", "60")


def load():
    rows = list(csv.DictReader(open(HERE / "redgreen_contrasts.csv")))
    return {(r["lane"], r["green_s"], r["red_s"], r["scenario"], r["vph"], r["p"]): r for r in rows}


def cells(db):
    return sorted({k[3:] for k in db})


def sign(r):
    return -1 if float(r["d_delay_hi"]) < 0 else 1 if float(r["d_delay_lo"]) > 0 else 0


def counts(db, lane, g, r, s=-1):
    return sum(sign(db[lane, g, r, *c]) == s for c in cells(db))


def verdicts(db, lane):
    below = {(g, r): counts(db, lane, g, r) for g in GREENS for r in REDS}
    above = {(g, r): counts(db, lane, g, r, 1) for g in GREENS for r in REDS}
    u0 = below["20", "40"] >= 4 and below["30", "60"] <= 2
    u1 = sum(below[g, "40"] - below[g, "60"] >= 3 for g in GREENS)
    u2 = sum(below["20", r] - below["30", r] >= 3 for r in REDS)
    return {"U0": (u0, f"(20,40) {below['20', '40']}/8 below, (30,60) {below['30', '60']}/8 below"),
            "U1": (u1 >= 2, f"drop >= 3 from red 40 to 60 at {u1}/3 green lengths"),
            "U2": (u2 >= 2, f"drop >= 3 from green 20 to 30 at {u2}/3 red lengths"),
            "below": below, "above": above}


def grid_table(v):
    out = ["| green \\ red | 40 | 50 | 60 |", "| --- | --- | --- | --- |"]
    for g in GREENS:
        out.append(f"| {g} | " + " | ".join(f"{v['below'][g, r]} / {v['above'][g, r]}" for r in REDS) + " |")
    return "\n".join(out)


def cell_table(db, lane):
    keys = [(g, r) for g in GREENS for r in REDS]
    out = ["| cell | " + " | ".join(f"G{g}/R{r}" for g, r in keys) + " |", "|" + " --- |" * (len(keys) + 1)]
    for c in cells(db):
        line = [f"{c[0]} {c[1]} p{c[2]}"]
        for g, r in keys:
            row = db[lane, g, r, *c]
            s = sign(row)
            line.append(f"{float(row['d_delay']) / 1000:+.1f}{'↓' if s < 0 else '↑' if s > 0 else ''}")
        out.append("| " + " | ".join(line) + " |")
    return "\n".join(out)


def main():
    db = load()
    for lane in ("fifo", "bypass"):
        v = verdicts(db, lane)
        print(f"\n## {lane}")
        for k in ("U0", "U1", "U2"):
            print(k, v[k])
        print("\ncells below 0 / above 0 (of 8)\n")
        print(grid_table(v))
        print(f"\nmean Δdelay, thousand veh·s ({lane})\n")
        print(cell_table(db, lane))


if __name__ == "__main__":
    main()
