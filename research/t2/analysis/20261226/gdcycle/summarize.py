"""Verdicts for PLAN.md (gd at cycles 50 and 75 s) from contrasts.csv, with the g1 reference of gcdphase."""
import csv
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS = {50: (15, 25), 75: (20, 25)}
DIVIDING = {50: 25, 75: 25}
CONTROL = {50: 15, 75: 20}
TEXT_KEYS = ("scenario", "rule", "lane")


def parse_value(k: str, v: str):
    """Convert one CSV field: text keys stay text, vph and *_s keys become int, other numbers float."""
    if k in TEXT_KEYS:
        return v
    if k == "vph" or k.endswith("_s"):
        return int(float(v))
    try:
        return float(v)
    except ValueError:
        return v


def load(path: Path) -> list:
    """Read one result CSV, converting numeric fields and adding gain/loss flags from the interval."""
    with open(path) as f:
        rows = list(csv.DictReader(f))
    out = [{k: parse_value(k, v) for k, v in r.items()} for r in rows]
    for r in out:
        if r.get("d_delay_hi") is not None:
            r["gain"] = r["d_delay_hi"] < 0
            r["loss"] = r["d_delay_lo"] > 0
    return out


def sel(rows: list, rule: str, cycle: int, slot: int, phase: int) -> list:
    """Contrast rows of one (rule, cycle, slot, phase) point."""
    return [r for r in rows if r["rule"] == rule and r["cycle_s"] == cycle and r["slot_s"] == slot
            and r["phase_s"] == phase]


def phases(rows: list, rule: str, cycle: int, slot: int) -> list:
    """Lattice phases present for one (rule, cycle, slot) class."""
    return sorted({r["phase_s"] for r in rows if r["rule"] == rule and r["cycle_s"] == cycle
                   and r["slot_s"] == slot})


def ng(rows: list, rule: str, cycle: int, slot: int, phase: int) -> int:
    """Number of cells (of 8) whose interval is below 0."""
    return sum(r["gain"] for r in sel(rows, rule, cycle, slot, phase))


def nl(rows: list, rule: str, cycle: int, slot: int, phase: int) -> int:
    """Number of cells (of 8) whose interval is above 0."""
    return sum(r["loss"] for r in sel(rows, rule, cycle, slot, phase))


def pooled(rows: list, rule: str, cycle: int, slot: int, phase: int) -> float:
    """Pooled mean d_delay of one point: mean over its 8 cells (veh*s)."""
    x = sel(rows, rule, cycle, slot, phase)
    assert len(x) == 8, (rule, cycle, slot, phase, len(x))
    return sum(r["d_delay"] for r in x) / len(x)


def rng(rows: list, rule: str, cycle: int, slot: int) -> float:
    """Across-phase range of the pooled mean d_delay of one (rule, cycle, slot) class (veh*s)."""
    ps = [pooled(rows, rule, cycle, slot, ph) for ph in phases(rows, rule, cycle, slot)]
    return max(ps) - min(ps)


def pavg(rows: list, rule: str, cycle: int, slot: int) -> float:
    """Phase-averaged mean d_delay of one class: mean of the pooled mean over its lattice."""
    ps = [pooled(rows, rule, cycle, slot, ph) for ph in phases(rows, rule, cycle, slot)]
    return sum(ps) / len(ps)


def verdicts(rows: list) -> dict:
    """B1-B4 of PLAN.md from the 30-seed contrasts of gd."""
    v = {}
    classes = [(c, d) for c in SLOTS for d in SLOTS[c]]
    pavgs = {(c, d): pavg(rows, "gd", c, d) for c, d in classes}
    v["B1"] = all(x < 0 for x in pavgs.values()) and sum(pavgs.values()) / len(pavgs) <= -5000
    v["B2"] = all(all(nl(rows, "gd", c, d, ph) == 0 for ph in phases(rows, "gd", c, d))
                  and rng(rows, "gd", c, d) < 12000 for c, d in ((50, 15), (75, 20)))
    phs50 = phases(rows, "gd", 50, 25)
    v["B3a"] = (rng(rows, "gd", 50, 25) >= 20000
                and any(ng(rows, "gd", 50, 25, ph) <= 3 or nl(rows, "gd", 50, 25, ph) >= 1 for ph in phs50))
    v["B3b"] = all(nl(rows, "gd", 75, 25, ph) == 0 for ph in phases(rows, "gd", 75, 25))
    v["B4"] = (rng(rows, "gd", 50, 25) >= 3 * rng(rows, "gd", 50, 15)
               and rng(rows, "gd", 75, 25) >= 3 * rng(rows, "gd", 75, 20))
    return v


def report(rows: list, label: str) -> None:
    """Print the class table and per-phase n_gain/n_loss for one rule of `rows`."""
    print("=== %s ===" % label)
    print("| C | Δ | g | L | phases | range(k) | phase-avg(k) | min..max(k) | gain/loss |")
    for c in SLOTS:
        for d in SLOTS[c]:
            phs = phases(rows, "gd", c, d)
            means = [pooled(rows, "gd", c, d, ph) / 1000 for ph in phs]
            g, L = gcd(d, c), c // gcd(d, c)
            print("| %d | %d | %d | %d | %d | %.1f | %+.1f | %+.1f..%+.1f | %d/%d |"
                  % (c, d, g, L, len(phs), max(means) - min(means), sum(means) / len(means), min(means), max(means),
                     sum(ng(rows, "gd", c, d, ph) for ph in phs),
                     sum(nl(rows, "gd", c, d, ph) for ph in phs)))
            print("   phase: " + " ".join("p%d:%+.1f" % (ph, m) for ph, m in zip(phs, means)))
            print("   n_gain: %s" % [ng(rows, "gd", c, d, ph) for ph in phs])
            print("   n_loss: %s" % [nl(rows, "gd", c, d, ph) for ph in phs])


def main() -> dict:
    """Print the gd tables, the g1 reference and the B1-B4 verdicts; return the verdicts."""
    rows = load(HERE / "contrasts.csv")
    assert len(rows) == 352, len(rows)
    report(rows, "gd, 30 fresh seeds 2000-2029")
    ref = load(HERE.parent / "gcdphase" / "contrasts.csv")
    print("\n=== g1 reference from gcdphase (seeds 1720-1759) ===")
    for c in SLOTS:
        for d in SLOTS[c]:
            print("C %d Δ %d: range %.1f k, phase-avg %+.1f k"
                  % (c, d, rng(ref, "g1", c, d) / 1000, pavg(ref, "g1", c, d) / 1000))
    v = verdicts(rows)
    print("\nverdicts:", v)
    return v


if __name__ == "__main__":
    main()
