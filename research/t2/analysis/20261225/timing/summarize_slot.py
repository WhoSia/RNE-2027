"""Verdicts for SLOT_PLAN.md from slot_contrasts.csv (rules as fixed in the plan)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS, LOSTS = (10, 12, 14, 16, 18, 20, 25, 30), (0, 4)
INF = 99


def num(x):
    return float(x) if x not in ("", None) else None


rows = list(csv.DictReader(open(HERE / "slot_contrasts.csv")))
for r in rows:
    for k in ("slot_s", "lost_s", "vph"):
        r[k] = int(float(r[k]))
    r["p"] = float(r["p"])
    for k in ("m", "e_g0", "d_delay", "d_delay_lo", "d_delay_hi"):
        r[k] = num(r[k])


def sel(rule, slot, lost):
    return [r for r in rows if r["rule"] == rule and r["slot_s"] == slot and r["lost_s"] == lost]


def n_gain(rule, slot, lost):
    return sum(r["d_delay_hi"] < 0 for r in sel(rule, slot, lost))


def n_loss(rule, slot, lost):
    return sum(r["d_delay_lo"] > 0 for r in sel(rule, slot, lost))


v = {}
a, b = n_gain("g1", 20, 0), n_gain("g1", 10, 0)
v["J0"] = a >= 4 and b <= 1
print(f"J0 n_gain(g1) at (20,0) = {a}, at (10,0) = {b} -> {'held' if v['J0'] else 'failed'}")

sig = [r for r in rows if r["rule"] == "g1" and (r["d_delay_hi"] < 0 or r["d_delay_lo"] > 0)]
match = sum((r["m"] is not None) and ((r["d_delay_hi"] < 0 and r["m"] > 0.5) or (r["d_delay_lo"] > 0 and r["m"] < 0.5))
            for r in sig)
gain_sig = [r for r in sig if r["d_delay_hi"] < 0]
loss_sig = [r for r in sig if r["d_delay_lo"] > 0]
gm = sum(r["m"] is not None and r["m"] > 0.5 for r in gain_sig)
lm = sum(r["m"] is not None and r["m"] < 0.5 for r in loss_sig)
if len(sig) < 20:
    v["J1"] = None
    print(f"J1 untestable: {len(sig)} combinations exclude 0")
else:
    v["J1"] = match / len(sig) >= 0.8
    print(f"J1 match {match}/{len(sig)} = {match / len(sig):.2f} (gains {gm}/{len(gain_sig)} with m>0.5, "
          f"losses {lm}/{len(loss_sig)} with m<0.5) -> {'held' if v['J1'] else 'failed'}")

pts = [(s, l) for s in SLOTS for l in LOSTS if n_gain("g1", s, l) >= 4]
if len(pts) < 2:
    v["J2"] = None
    print(f"J2 untestable: {len(pts)} points with n_gain(g1) >= 4")
else:
    ok = [(p, n_gain("g1", *p), n_gain("oracle", *p)) for p in pts]
    v["J2"] = all(o >= g - 1 for _, g, o in ok)
    print(f"J2 points (slot, lost, g1, g*): {ok} -> {'held' if v['J2'] else 'failed'}")

j3 = True
for l in LOSTS:
    ss = [s for s in SLOTS if s <= 20]
    ng = [n_gain("g1", s, l) for s in ss]
    e = [sum(r["e_g0"] for r in sel("g1", s, l)) / 8 for s in ss]
    a_ok = all(ng[i + 1] >= ng[i] - 1 for i in range(len(ng) - 1))
    b_ok = all(e[i + 1] >= e[i] - 0.02 for i in range(len(e) - 1))
    print(f"J3 lost {l}: n_gain {ng} (a {'ok' if a_ok else 'fails'}); e {[round(x, 3) for x in e]} "
          f"(b {'ok' if b_ok else 'fails'})")
    j3 = j3 and a_ok and b_ok
v["J3"] = j3
print(f"J3 -> {'held' if j3 else 'failed'}")


def dmin(sc, vph, p, l):
    for s in SLOTS:
        if any(r["d_delay_hi"] < 0 for r in sel("g1", s, l) if r["scenario"] == sc and r["vph"] == vph and r["p"] == p):
            return s
    return INF


comp = []
for sc in ("one_block", "two_block"):
    for vph in (650, 700):
        for l in LOSTS:
            comp.append(((sc, vph, l), dmin(sc, vph, 0.75, l), dmin(sc, vph, 0.5, l)))
k = sum(x <= y for _, x, y in comp)
v["J4"] = k >= 6
print(f"J4 Δmin (p 0.75, p 0.5; 99 = none): {[(c, x, y) for c, x, y in comp]} -> {k}/8 "
      f"{'held' if v['J4'] else 'failed'}; strict (both have a gain and 0.75 < 0.5): "
      f"{sum(x < y for _, x, y in comp)}/8, both none: {sum(x == y == INF for _, x, y in comp)}")

print()
print("| Δ | ℓ | g1 gain | g1 loss | g★ gain | g★ loss | mean Δdelay g1 (k veh·s) | mean Δdelay g★ | mean m | mean e |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for l in LOSTS:
    for s in SLOTS:
        g1, go = sel("g1", s, l), sel("oracle", s, l)
        ms = [r["m"] for r in g1 if r["m"] is not None]
        print(f"| {s} | {l} | {n_gain('g1', s, l)} | {n_loss('g1', s, l)} | {n_gain('oracle', s, l)} | "
              f"{n_loss('oracle', s, l)} | {sum(r['d_delay'] for r in g1) / 8000:+.1f} | "
              f"{sum(r['d_delay'] for r in go) / 8000:+.1f} | {sum(ms) / len(ms) if ms else float('nan'):.2f} | "
              f"{sum(r['e_g0'] for r in g1) / 8:.3f} |")
