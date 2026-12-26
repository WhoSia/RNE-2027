"""Verdicts for PLAN.md from contrasts.csv (rules as fixed in the plan)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS, LOSTS, REDS = (10, 15, 20), (0, 6), (40, 60)
rows = list(csv.DictReader(open(HERE / "contrasts.csv")))
for r in rows:
    for k in ("slot_s", "lost_s", "red_s", "vph"):
        r[k] = int(float(r[k]))
    for k in list(r):
        if k.startswith("d_"):
            r[k] = float(r[k])
    r["gain"] = r["d_delay_hi"] < 0
    r["loss"] = r["d_delay_lo"] > 0
    r["bdown"] = r["d_blocked_s_hi"] < 0


def sel(rule, **kw):
    return [r for r in rows if r["rule"] == rule and all(r[k] == v for k, v in kw.items())]


def ng(rule, slot, lost, red):
    return sum(r["gain"] for r in sel(rule, slot_s=slot, lost_s=lost, red_s=red))


v = {}
k0 = sel("oracle", red_s=40)
s0 = sum(r["gain"] for r in k0) / len(k0)
v["K0"] = s0 >= 0.8
print(f"K0 g★ delay down at red 40: {sum(r['gain'] for r in k0)}/{len(k0)} = {s0:.2f} -> {'held' if v['K0'] else 'failed'}")

look = [r for r in rows if r["rule"] in ("oracle", "gd", "gd0")]
bd = [r for r in look if r["bdown"]]
share1 = sum(r["gain"] for r in bd) / len(bd) if bd else float("nan")
if len(bd) < 30:
    v["K1"] = None
    print(f"K1 untestable: {len(bd)} blocked-down combinations")
else:
    v["K1"] = share1 >= 0.8
    per = {ru: (sum(r['gain'] for r in bd if r['rule'] == ru), sum(r['rule'] == ru for r in bd)) for ru in ("oracle", "gd", "gd0")}
    print(f"K1 look-ahead: delay down among blocked down {sum(r['gain'] for r in bd)}/{len(bd)} = {share1:.2f} "
          f"(by rule {per}) -> {'held' if v['K1'] else 'failed'}")

g1 = sel("g1")
bd1 = [r for r in g1 if r["bdown"]]
if len(bd1) < 10:
    v["K2"] = None
    print(f"K2 untestable: g1 blocked down in {len(bd1)}")
else:
    share2 = sum(r["gain"] for r in bd1) / len(bd1)
    v["K2"] = share2 <= share1 - 0.3
    print(f"K2 g1: delay down among blocked down {sum(r['gain'] for r in bd1)}/{len(bd1)} = {share2:.2f} "
          f"vs K1 {share1:.2f} (difference {share1 - share2:.2f}) -> {'held' if v['K2'] else 'failed'}")

pts = [(s, l, rd) for rd in REDS for s in SLOTS for l in LOSTS]
k3 = [(p, ng("gd", *p), ng("oracle", *p)) for p in pts]
c3 = sum(a >= b - 1 for _, a, b in k3)
v["K3"] = c3 >= 9
print(f"K3 gd vs g★ n_gain: {c3}/12 within 1 -> {'held' if v['K3'] else 'failed'}")

g0 = sel("gd0")
s4 = sum(r["gain"] for r in g0) / len(g0)
v["K4"] = s4 >= 0.5
print(f"K4 gd0 delay down {sum(r['gain'] for r in g0)}/{len(g0)} = {s4:.2f} -> {'held' if v['K4'] else 'failed'}")

k5 = [(p, ng("gd", *p)) for p in pts if p[2] == 60]
c5 = sum(n >= 6 for _, n in k5)
v["K5"] = c5 >= 4
print(f"K5 gd n_gain at red 60: {[n for _, n in k5]} -> {c5}/6 points with >= 6 -> {'held' if v['K5'] else 'failed'}")

print()
print("| red | Δ | ℓ | g1 gain/loss | g★ gain/loss | gd gain/loss | gd0 gain/loss | blocked down g1 / g★ / gd / gd0 |")
print("| --- | --- | --- | --- | --- | --- | --- | --- |")
for rd in REDS:
    for s in SLOTS:
        for l in LOSTS:
            cells = []
            bds = []
            for ru in ("g1", "oracle", "gd", "gd0"):
                x = sel(ru, slot_s=s, lost_s=l, red_s=rd)
                cells.append(f"{sum(r['gain'] for r in x)}/{sum(r['loss'] for r in x)}")
                bds.append(str(sum(r["bdown"] for r in x)))
            print(f"| {rd} | {s} | {l} | " + " | ".join(cells) + " | " + " / ".join(bds) + " |")

print()
for ru in ("g1", "oracle", "gd", "gd0"):
    x = sel(ru)
    print(f"{ru}: delay down {sum(r['gain'] for r in x)}/96, up {sum(r['loss'] for r in x)}; blocked down "
          f"{sum(r['bdown'] for r in x)}; both {sum(r['bdown'] and r['gain'] for r in x)}; "
          f"mean Δdelay {sum(r['d_delay'] for r in x) / len(x) / 1000:+.1f}k veh·s")
