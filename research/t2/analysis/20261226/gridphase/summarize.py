"""Verdicts for PLAN.md from contrasts.csv (rules and thresholds as fixed in the plan)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS, PHASES, LOSTS = (20, 25, 30), (0, 5, 10, 15), (0, 4)
with open(HERE / "contrasts.csv") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    for k in ("slot_s", "phase_s", "lost_s", "vph"):
        r[k] = int(float(r[k]))
    r["p"] = float(r["p"])
    for k in ("d_delay", "d_delay_lo", "d_delay_hi"):
        r[k] = float(r[k])
    r["gain"] = r["d_delay_hi"] < 0
    r["loss"] = r["d_delay_lo"] > 0


def sel(rule, slot, phase, lost):
    return [r for r in rows if r["rule"] == rule and r["slot_s"] == slot and r["phase_s"] == phase
            and r["lost_s"] == lost]


def ng(rule, slot, phase, lost):
    return sum(r["gain"] for r in sel(rule, slot, phase, lost))


def nl(rule, slot, phase, lost):
    return sum(r["loss"] for r in sel(rule, slot, phase, lost))


def pooled(rule, slot, phase, lost):
    x = sel(rule, slot, phase, lost)
    return sum(r["d_delay"] for r in x) / len(x)


def phase_range(rule, slot, lost):
    ps = [pooled(rule, slot, ph, lost) for ph in PHASES]
    return max(ps) - min(ps), ps


v = {}
v["L0"] = ng("g1", 20, 0, 0) >= 4 and ng("g1", 20, 0, 4) >= 6
print(f"L0 n_gain(g1) at (20, 0, lost 0) = {ng('g1', 20, 0, 0)}, at (20, 0, lost 4) = {ng('g1', 20, 0, 4)}"
      f" -> {'held' if v['L0'] else 'failed'}")

for name, slot in (("L1", 20), ("L2", 30)):
    ok = True
    for lost in LOSTS:
        gains = [ng("g1", slot, ph, lost) for ph in PHASES]
        losses = [nl("g1", slot, ph, lost) for ph in PHASES]
        ok = ok and max(gains) >= 4 and max(losses) >= 4
        print(f"{name} slot {slot} lost {lost}: n_gain {gains}, n_loss {losses}")
    v[name] = ok
    print(f"{name} -> {'held' if ok else 'failed'}")

ok = True
for lost in LOSTS:
    rng = {s: phase_range("g1", s, lost)[0] for s in SLOTS}
    ok = ok and rng[25] < rng[20] and rng[25] < rng[30]
    print(f"L3 lost {lost}: across-phase range (veh·s) " + ", ".join(f"slot {s} = {rng[s]:.0f}" for s in SLOTS))
v["L3"] = ok
print(f"L3 -> {'held' if ok else 'failed'}")

pts20 = [(ph, lost) for ph in PHASES for lost in LOSTS]
v["L4"] = all(ng("oracle", 20, ph, lost) >= 4 and nl("oracle", 20, ph, lost) <= 2 for ph, lost in pts20)
print("L4 g★ at slot 20 n_gain/n_loss: " + ", ".join(f"p{ph}l{lost} {ng('oracle', 20, ph, lost)}/{nl('oracle', 20, ph, lost)}"
                                                     for ph, lost in pts20) + f" -> {'held' if v['L4'] else 'failed'}")

pts30 = [(ph, lost) for ph in PHASES for lost in LOSTS]
g30 = [ng("oracle", 30, ph, lost) for ph, lost in pts30]
v["L5"] = min(g30) <= 2 and max(g30) >= 6
print(f"L5 g★ at slot 30 n_gain {g30} -> {'held' if v['L5'] else 'failed'}")

same = 0
for slot in SLOTS:
    for ph in PHASES:
        for lost in LOSTS:
            a, b = pooled("gd", slot, ph, lost), pooled("oracle", slot, ph, lost)
            same += (a < 0) == (b < 0)
v["L6"] = same >= 22
print(f"L6 same sign of pooled mean Δdelay gd vs g★: {same}/24 -> {'held' if v['L6'] else 'failed'}")

print()
print("| Δ | phase | ℓ | g1 gain/loss | g★ gain/loss | gd gain/loss | mean Δdelay g1 (k) | g★ (k) | gd (k) |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for slot in SLOTS:
    for ph in PHASES:
        for lost in LOSTS:
            print(f"| {slot} | {ph} | {lost} | {ng('g1', slot, ph, lost)}/{nl('g1', slot, ph, lost)} | "
                  f"{ng('oracle', slot, ph, lost)}/{nl('oracle', slot, ph, lost)} | "
                  f"{ng('gd', slot, ph, lost)}/{nl('gd', slot, ph, lost)} | "
                  f"{pooled('g1', slot, ph, lost) / 1000:+.1f} | {pooled('oracle', slot, ph, lost) / 1000:+.1f} | "
                  f"{pooled('gd', slot, ph, lost) / 1000:+.1f} |")
print()
for rule in ("g1", "oracle", "gd"):
    x = [r for r in rows if r["rule"] == rule]
    print(f"{rule}: delay down {sum(r['gain'] for r in x)}/192, up {sum(r['loss'] for r in x)}, "
          f"mean Δdelay {sum(r['d_delay'] for r in x) / len(x):.0f} veh·s")
print("verdicts", v)
