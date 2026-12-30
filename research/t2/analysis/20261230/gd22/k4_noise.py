"""Exploratory (after gd-21's verdicts): cluster bootstrap of gd-21's K4 difference over (phase, cell).
    python k4_noise.py     (reads ../gd21/residue.csv)"""
import csv
import random
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent.parent / "gd21" / "residue.csv")))
cl = {}
for r in rows:
    cl.setdefault((r["phase_s"], r["scenario"], r["vph"], r["p"]), []).append(r)
keys = list(cl)


def rate(ks, res):
    n = s = 0.0
    for k in ks:
        for r in cl[k]:
            if int(r["r"]) in res:
                n += float(r["n"])
                s += float(r["skip_from_a"])
    return s / n


A, B = {50, 52, 54}, {56, 58}
rng = random.Random(1)
bs = sorted(rate(x, A) - rate(x, B) for x in ([rng.choice(keys) for _ in keys] for _ in range(4000)))
print(f"point {rate(keys, A) - rate(keys, B):.4f}  95% [{bs[100]:.4f}, {bs[3899]:.4f}]  share >= 0.15 {sum(b >= 0.15 for b in bs) / len(bs):.3f}")
