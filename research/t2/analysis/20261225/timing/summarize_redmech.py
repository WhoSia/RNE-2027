"""Judge V0-V3 of REDMECH_PLAN.md from redmech_contrasts.csv. Prints verdicts and markdown tables."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
REDS = ("40", "50", "60")
SHOW = (("d_delay", 1000, "Δdelay (k veh·s)"), ("d_blocked_s", 1, "Δblocked green s"),
        ("d_sred_share", 1, "Δshare of switch-ins to A in S red"), ("d_s_full_s", 1, "Δs S full"),
        ("disagree_share_g1", 1, "disagreement share on g1 runs"), ("disagree_share_g0", 1, "disagreement on g0 runs"))


def load():
    rows = list(csv.DictReader(open(HERE / "redmech_contrasts.csv")))
    return {(r["lane"], r["red_s"], r["scenario"], r["vph"], r["p"]): r for r in rows}


def cells(db):
    return sorted({k[2:] for k in db})


def sign(r, key):
    return -1 if float(r[f"{key}_hi"]) < 0 else 1 if float(r[f"{key}_lo"]) > 0 else 0


def verdicts(db, lane):
    cs = cells(db)
    row = lambda red, c: db[lane, red, *c]  # noqa: E731
    d40 = sum(sign(row("40", c), "d_delay") < 0 for c in cs)
    d60 = sum(sign(row("60", c), "d_delay") < 0 for c in cs)
    v1 = sum(float(row("60", c)["disagree_share_g1"]) < float(row("40", c)["disagree_share_g1"]) for c in cs)
    v2a = sum(sign(row("40", c), "d_sred_share") < 0 for c in cs)
    v2b = sum(abs(float(row("60", c)["d_sred_share"])) < abs(float(row("40", c)["d_sred_share"])) for c in cs)
    v3a = sum(sign(row("40", c), "d_blocked_s") < 0 for c in cs)
    v3b = sum(sign(row("60", c), "d_blocked_s") >= 0 for c in cs)
    return {"V0": (d40 >= 4 and d60 <= 2, f"red 40: {d40}/8 below, red 60: {d60}/8 below"),
            "V1": (v1 >= 6, f"g1-run disagreement lower at 60 than 40 in {v1}/8"),
            "V2": (v2a >= 4 and v2b >= 6, f"red 40 Δsred below 0 in {v2a}/8; |Δ| smaller at 60 in {v2b}/8"),
            "V3": (v3a >= 4 and v3b >= 6, f"red 40 Δblocked below 0 in {v3a}/8; red 60 not below in {v3b}/8")}


def table(db, lane, key, scale):
    out = ["| cell | red 40 | red 50 | red 60 |", "| --- | --- | --- | --- |"]
    for c in cells(db):
        line = [f"{c[0]} {c[1]} p{c[2]}"]
        for red in REDS:
            r = db[lane, red, *c]
            v = float(r[key]) / scale
            mark = ""
            if f"{key}_lo" in r:
                s = sign(r, key)
                mark = "↓" if s < 0 else "↑" if s > 0 else ""
            line.append(f"{v:+.3f}{mark}" if scale == 1 and abs(v) < 5 else f"{v:+.1f}{mark}")
        out.append("| " + " | ".join(line) + " |")
    return "\n".join(out)


def main():
    db = load()
    for lane in ("fifo", "bypass"):
        print(f"\n## {lane}")
        for k, v in verdicts(db, lane).items():
            print(k, v)
        for key, scale, title in SHOW:
            print(f"\n### {lane}: {title} (g1 − g0 unless named; ↓/↑ interval below/above 0)\n")
            print(table(db, lane, key, scale))


if __name__ == "__main__":
    main()
