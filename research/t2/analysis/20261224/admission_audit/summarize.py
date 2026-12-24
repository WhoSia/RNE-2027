"""Recompute descriptive paired contrasts from runs.csv."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
KEYS = ("lane", "p", "scenario", "short", "vph", "lost")
METRICS = ("wait", "upstream", "blocked_s", "behind_s", "left", "crossed")
rows = list(csv.DictReader((HERE / "runs.csv").open()))
cells = defaultdict(dict)
for row in rows:
    k = tuple(row[x] for x in KEYS)
    idx = (row["seed"], row["rule"], row["variant"])
    assert idx not in cells[k]
    cells[k][idx] = row
assert len(cells) == 32
out = []
for k, data in sorted(cells.items()):
    assert len(data) == 48
    seeds = sorted({x[0] for x in data})
    assert seeds == [str(i) for i in range(450, 462)]
    item = dict(zip(KEYS, k))
    for m in METRICS:
        for variant in ("legacy", "exact"):
            item[f"{m}_penalty_{variant}"] = round(mean(
                int(data[s, "g1", variant][m]) - int(data[s, "g0", variant][m])
                for s in seeds), 3)
        for rule in ("g0", "g1"):
            item[f"{m}_selector_{rule}"] = round(mean(
                int(data[s, rule, "exact"][m]) - int(data[s, rule, "legacy"][m])
                for s in seeds), 3)
    for rule in ("g0", "g1"):
        for m in ("false_positive", "decision_disagreement", "decisions"):
            item[f"{m}_{rule}"] = sum(int(data[s, rule, "legacy"][m]) for s in seeds)
    out.append(item)

with (HERE / "contrasts.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for metric in ("wait", "upstream", "blocked_s", "behind_s"):
    for rule in ("g0", "g1"):
        v = [r[f"{metric}_selector_{rule}"] for r in out]
        print(metric, rule, "exact-minus-legacy:", sum(x<0 for x in v), sum(x==0 for x in v), sum(x>0 for x in v), "mean", round(mean(v),2), "range", min(v), max(v))
    v = [(r[f"{metric}_penalty_legacy"], r[f"{metric}_penalty_exact"]) for r in out]
    print(metric, "penalty signs legacy/exact:", [(sum(x[i]<0 for x in v),sum(x[i]==0 for x in v),sum(x[i]>0 for x in v)) for i in (0,1)], "strict flips",sum(a*b<0 for a,b in v))
    for r,(a,b) in zip(out,v):
        if a*b<0:
            print("flip", {k:r[k] for k in KEYS}, a,b)
for rule in ("g0", "g1"):
    print(rule, "decision counts", {m:sum(r[f"{m}_{rule}"] for r in out) for m in ("false_positive", "decision_disagreement", "decisions")})
