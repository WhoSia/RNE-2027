"""Verdicts for PLAN.md from contrasts.csv, anatomy.csv, anatomy_decisions.csv and anatomy_contrasts.csv."""
import csv
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS = {50: (15, 20, 25), 60: (10, 12, 15, 20, 25, 30), 75: (20, 25, 30)}
TEXT_KEYS = {"scenario": 1, "rule": 1, "lane": 1}
ONE_BLOCK = (("one_block", 650, 0.5), ("one_block", 650, 0.75), ("one_block", 700, 0.5), ("one_block", 700, 0.75))


def parse_value(k: str, v: str):
    """Convert one CSV field: text keys stay, phase/time keys become int, other numbers float, else the text."""
    if TEXT_KEYS.get(k) is not None:
        return v
    if k.endswith("_s") or k == "vph":
        return int(float(v))
    try:
        return float(v)
    except ValueError:
        return v


def load(name: str) -> list:
    """Read one result CSV here, converting numeric fields to int or float and adding gain/loss flags."""
    with open(HERE / name) as f:
        rows = list(csv.DictReader(f))
    out = [{k: parse_value(k, v) for k, v in r.items()} for r in rows]
    for r in out:
        if r.get("d_delay_hi") is not None:
            r["gain"] = r["d_delay_hi"] < 0
            r["loss"] = r["d_delay_lo"] > 0
    return out


ROWS = load("contrasts.csv")
ANAT = {(r["phase_s"], r["scenario"], r["vph"], r["p"], r["rule"]): r for r in load("anatomy.csv")}
ACON = load("anatomy_contrasts.csv")
ADEC = {(r["phase_s"], r["scenario"], r["vph"], r["p"]): r for r in load("anatomy_decisions.csv")}


def sel(rule: str, cycle: int, slot: int, phase: int) -> list:
    """Contrast rows of one (rule, cycle, slot, phase) point."""
    return [r for r in ROWS if r["rule"] == rule and r["cycle_s"] == cycle and r["slot_s"] == slot
            and r["phase_s"] == phase]


def phases(cycle: int, slot: int) -> list:
    """Lattice phases present for one (cycle, slot) class."""
    return sorted({r["phase_s"] for r in ROWS if r["cycle_s"] == cycle and r["slot_s"] == slot})


def ng(rule: str, cycle: int, slot: int, phase: int) -> int:
    """Number of cells (of 8) whose interval is below 0."""
    return sum(r["gain"] for r in sel(rule, cycle, slot, phase))


def nl(rule: str, cycle: int, slot: int, phase: int) -> int:
    """Number of cells (of 8) whose interval is above 0."""
    return sum(r["loss"] for r in sel(rule, cycle, slot, phase))


def pooled(rule: str, cycle: int, slot: int, phase: int) -> float:
    """Pooled mean d_delay of one point: mean over its 8 cells (veh*s)."""
    x = sel(rule, cycle, slot, phase)
    return sum(r["d_delay"] for r in x) / len(x)


def rng(rule: str, cycle: int, slot: int) -> float:
    """Across-phase range of the pooled mean d_delay of one (cycle, slot) class (veh*s)."""
    ps = [pooled(rule, cycle, slot, ph) for ph in phases(cycle, slot)]
    return max(ps) - min(ps)


def pavg(rule: str, cycle: int, slot: int) -> float:
    """Phase-averaged mean d_delay of one (cycle, slot) class: mean of the pooled mean over its lattice."""
    ps = [pooled(rule, cycle, slot, ph) for ph in phases(cycle, slot)]
    return sum(ps) / len(ps)


def rank(values: list) -> list:
    """Average ranks (1-based) of a list, ties sharing the mean of the positions they span."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    grouped = {}
    for pos, i in enumerate(order):
        grouped.setdefault(values[i], []).append(pos)
    avg = {val: sum(ps) / len(ps) + 1 for val, ps in grouped.items()}
    return [avg[x] for x in values]


def spearman(xs: list, ys: list) -> float:
    """Spearman rank correlation with average ranks for ties."""
    rx, ry = rank(xs), rank(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den


def g_verdicts() -> dict:
    """G1-G6 of PLAN.md from contrasts.csv."""
    v = {}
    # G1
    r60 = {d: rng("g1", 60, d) for d in SLOTS[60]}
    r50 = {d: rng("g1", 50, d) for d in SLOTS[50]}
    r75 = {d: rng("g1", 75, d) for d in SLOTS[75]}
    v["G1"] = (r60[30] >= 3 * r60[25] and r60[20] >= 3 * r60[25] and r60[25] < 12000
               and r50[25] >= 3 * r50[15] and r50[15] < 12000
               and r75[25] >= 3 * r75[20] and r75[20] < 12000)
    print("G1 ranges (veh*s): C60 d30 %.0f, d20 %.0f, d25 %.0f | C50 d25 %.0f, d15 %.0f | C75 d25 %.0f, d20 %.0f"
          % (r60[30], r60[20], r60[25], r50[25], r50[15], r75[25], r75[20]))
    # G2
    gs = {d: gcd(d, 60) for d in SLOTS[60]}
    ds = list(SLOTS[60])
    rho = spearman([gs[d] for d in ds], [r60[d] for d in ds])
    v["G2"] = (all(r60[d] >= 25000 for d in (20, 30)) and all(r60[d] < 20000 for d in (10, 12, 15, 25))
               and rho >= 0.8)
    print("G2 C60 gcd%s range%s spearman %.3f" % (gs, {d: round(r60[d]) for d in ds}, rho))
    # G3
    p20 = {ph: pooled("g1", 60, 20, ph) for ph in phases(60, 20)}
    amax = max(p20, key=p20.get)
    amin = min(p20, key=p20.get)
    v["G3"] = r60[20] >= 1.5 * 23400 and amax not in (0, 5, 10, 15) and amin not in (0, 5, 10, 15)
    print("G3 C60 d20 1 s range %.0f (ratio %.2f), max at p%d, min at p%d" % (r60[20], r60[20] / 23400, amax, amin))
    # G4
    pv = {c: {d: pavg("g1", c, d) for d in SLOTS[c]} for c in SLOTS}
    allpv = [p for c in SLOTS for p in pv[c].values()]
    low = sum(1 for c in SLOTS for d in SLOTS[c]
              if min(pooled("g1", c, d, ph) for ph in phases(c, d)) <= -12000)
    v["G4"] = min(allpv) >= -4000 and low >= 4
    print("G4 phase-averaged g1: min %.0f | classes with a phase <= -12k: %d of 12" % (min(allpv), low))
    print("   phase-averaged by class: " + "; ".join(
        "C%d " % c + " ".join("d%d %+.1f" % (d, pv[c][d] / 1000) for d in SLOTS[c]) for c in SLOTS))
    # G5
    a = all(nl("gd", 60, 20, ph) == 0 and ng("gd", 60, 20, ph) >= 4 for ph in phases(60, 20))
    b = all(nl("gd", 60, 25, ph) == 0 for ph in phases(60, 25))
    g30 = [ng("gd", 60, 30, ph) for ph in phases(60, 30)]
    c = min(g30) <= 2 and max(g30) >= 6
    d_ = pavg("gd", 60, 20) <= -8000
    v["G5"] = a and b and c and d_
    print("G5 gd: d20 all-nl0/ng>=4 %s (n_gain %s) | d25 all-nl0 %s | d30 n_gain %s | phase-avg d20 %.0f"
          % (a, [ng("gd", 60, 20, ph) for ph in phases(60, 20)], b, g30, pavg("gd", 60, 20)))
    # G6
    v["G6"] = r75[30] >= 25000 and r60[15] < 20000
    print("G6 C75 d30 (g15) range %.0f vs C60 d15 (g15) range %.0f" % (r75[30], r60[15]))
    return v


def a_verdicts_head() -> dict:
    """A1-A3 of PLAN.md: replication, first-half cession and where the disagreements sit."""
    v = {}
    ob = ONE_BLOCK

    def acon(phase, rule):
        return [r for r in ACON if r["phase_s"] == phase and r["rule"] == rule]
    # A1
    gd10 = [r for r in acon(10, "gd")]
    orc10 = [r for r in acon(10, "oracle") if r["scenario"] == "one_block"]
    v["A1"] = (sum(r["loss"] for r in gd10) == 0 and sum(r["gain"] for r in gd10) == 8
               and sum(r["d_delay_lo"] > 0 for r in orc10) >= 2)
    print("A1 phase 10: gd gain/loss %d/%d; one_block g-star losses %d of 4"
          % (sum(r["gain"] for r in gd10), sum(r["loss"] for r in gd10), sum(r["d_delay_lo"] > 0 for r in orc10)))
    # A2
    gaps, share_ok = [], 0
    for sc, vph, p in ob:
        o, g = ANAT[(10, sc, vph, p, "oracle")], ANAT[(10, sc, vph, p, "gd")]
        gaps.append(g["a_h1"] - o["a_h1"])
        share_ok += o["h2_share"] > g["h2_share"]
    v["A2"] = sum(gap > 0 for gap in gaps) >= 3 and sum(gaps) / 4 >= 15 and share_ok >= 3
    print("A2 phase 10 one_block A_h1 gaps (gd - g-star): %s mean %.1f s; h2 share higher in %d of 4"
          % ([round(x, 1) for x in gaps], sum(gaps) / 4, share_ok))
    for sc, vph, p in ob:
        o, g = ANAT[(10, sc, vph, p, "oracle")], ANAT[(10, sc, vph, p, "gd")]
        print("   %s %d p%.2f: g-star a_h1 %.1f a_h2 %.1f share %.3f | gd a_h1 %.1f a_h2 %.1f share %.3f"
              % (sc, vph, p, o["a_h1"], o["a_h2"], o["h2_share"], g["a_h1"], g["a_h2"], g["h2_share"]))
    # A3
    d10 = [ADEC[(10, sc, vph, p)] for sc, vph, p in ob]
    nd = sum(d["n_dis"] for d in d10)
    r50 = sum(d["dis_r50"] for d in d10)
    ba = sum(d["ba_r50"] for d in d10)
    ab = sum(d["ab_r50"] for d in d10)
    socc = sum(d["ba_socc"] for d in d10) / max(1, ba)
    ge4 = sum(d["ba_ge4"] for d in d10) / max(1, ba)
    v["A3"] = (r50 / max(1, nd) >= 0.40 and ba >= 1.5 * ab and socc >= 4.0 and ge4 >= 0.60)
    print("A3 phase 10 one_block: n_dis %d, r50 %d (%.3f), BA %d vs AB %d (%.2fx), BA socc %.2f, ge4 %.2f"
          % (nd, r50, r50 / max(1, nd), ba, ab, ba / max(1, ab), socc, ge4))
    return v


def a_verdicts_tail() -> dict:
    """A4-A6 of PLAN.md: one-slot undervaluation, blocked green and the phase-0 control."""
    v = {}
    ob = ONE_BLOCK
    d10 = [ADEC[(10, sc, vph, p)] for sc, vph, p in ob]
    ba = sum(d["ba_r50"] for d in d10)
    all_cells = [(sc, vph, p) for sc in ("one_block", "two_block") for vph in (650, 700) for p in (0.5, 0.75)]
    # A4
    gotA = sum(d["ba_gotA"] for d in d10) / max(1, ba)
    gotB = sum(d["ba_gotB"] for d in d10) / max(1, ba)
    estA = sum(d["ba_estA"] for d in d10) / max(1, ba)
    estB = sum(d["ba_estB"] for d in d10) / max(1, ba)
    less = sum(d["ba_gotA"] < d["ba_estA"] for d in d10 if d["ba_r50"] > 0)
    estb_lt = sum(d["ba_estB"] < d["ba_estA"] for d in d10 if d["ba_r50"] > 0)
    v["A4"] = less >= 3 and gotA <= 4.5 and estA >= 6.5 and estb_lt >= 3
    print("A4 r50 BA: gotA %.2f estA %.2f gotB %.2f estB %.2f | cells gotA<estA %d, estB<estA %d"
          % (gotA, estA, gotB, estB, less, estb_lt))
    # A5
    les_blk = les_gA = more_del = 0
    for sc, vph, p in ob:
        o, g = ANAT[(10, sc, vph, p, "oracle")], ANAT[(10, sc, vph, p, "gd")]
        les_blk += o["blocked_s"] < g["blocked_s"]
        les_gA += o["green_A"] < g["green_A"]
        more_del += o["delay"] > g["delay"]
    v["A5"] = les_blk >= 3 and les_gA >= 3 and more_del >= 3
    print("A5 phase 10 one_block: g-star lower blocked_s %d, lower green_A %d, higher delay %d of 4"
          % (les_blk, les_gA, more_del))
    # A6
    eq = True
    for sc, vph, p in all_cells:
        for rule in ("g0", "g1", "oracle", "gd"):
            r = ANAT[(0, sc, vph, p, rule)]
            eq = eq and r["a_h1"] == r["a_h2"]
    gap0 = sum(ANAT[(0, sc, vph, p, "oracle")]["delay"] - ANAT[(0, sc, vph, p, "gd")]["delay"] for sc, vph, p in ob) / 4
    gap10 = sum(ANAT[(10, sc, vph, p, "oracle")]["delay"] - ANAT[(10, sc, vph, p, "gd")]["delay"]
                for sc, vph, p in ob) / 4
    v["A6"] = eq and gap0 <= 3000 and gap10 >= 4000
    print("A6 phase 0: a_h1 == a_h2 everywhere %s; mean one_block delay(g-star) - delay(gd): phase 0 %.0f, phase 10 %.0f"
          % (eq, gap0, gap10))
    return v


def a_verdicts() -> dict:
    """A1-A6 of PLAN.md from the anatomy files."""
    return {**a_verdicts_head(), **a_verdicts_tail()}


if __name__ == "__main__":
    v = g_verdicts()
    v.update(a_verdicts())
    print()
    print("verdicts:", v)

    print("\n=== sweep table (g1; gd at C 60) ===")
    print("| C | Δ | g | L | phases | range(k) | phase-avg(k) | phase 0(k) | min..max(k) | g1 gain/loss | gd range(k) | gd phase-avg(k) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in SLOTS:
        for d in SLOTS[c]:
            phs = phases(c, d)
            means = [pooled("g1", c, d, ph) / 1000 for ph in phs]
            g, L = gcd(d, c), c // gcd(d, c)
            gd_r = "%.1f" % (rng("gd", c, d) / 1000) if c == 60 else ""
            gd_p = "%+.1f" % (pavg("gd", c, d) / 1000) if c == 60 else ""
            gl = "%d/%d" % (sum(ng("g1", c, d, ph) for ph in phs), sum(nl("g1", c, d, ph) for ph in phs))
            print("| %d | %d | %d | %d | %d | %.1f | %+.1f | %+.1f | %+.1f..%+.1f | %s | %s | %s |"
                  % (c, d, g, L, len(phs), max(means) - min(means), sum(means) / len(means), means[0],
                     min(means), max(means), gl, gd_r, gd_p))

    print("\n=== 1 s phase map C 60 Δ 20 (pooled mean d_delay, k veh*s) ===")
    print("phase: " + " ".join("%d:%+.1f" % (ph, pooled("g1", 60, 20, ph) / 1000) for ph in phases(60, 20)))
    print("gd:    " + " ".join("%d:%+.1f" % (ph, pooled("gd", 60, 20, ph) / 1000) for ph in phases(60, 20)))

    print("\n=== anatomy (phase 10, one_block, means over seeds) ===")
    for sc, vph, p in [("one_block", 650, 0.5), ("one_block", 650, 0.75), ("one_block", 700, 0.5), ("one_block", 700, 0.75)]:
        for rule in ("g0", "g1", "oracle", "gd"):
            r = ANAT[(10, sc, vph, p, rule)]
            print("| %d %.2f | %s | %.0f | %.1f | %.1f | %.3f | %.1f | %.1f | %.1f |" % (
                vph, p, rule, r["delay"], r["a_h1"], r["a_h2"], r["h2_share"], r["blocked_s"], r["green_A"], r["left"]))
    print("\n=== anatomy contrasts (d_delay vs g0, phase 10 / phase 0) ===")
    for phase in (10, 0):
        for sc, vph, p in [("one_block", 650, 0.5), ("one_block", 650, 0.75), ("one_block", 700, 0.5), ("one_block", 700, 0.75)]:
            row = {r["rule"]: r for r in ACON if r["phase_s"] == phase and r["scenario"] == sc and r["vph"] == vph and r["p"] == p}
            print("phase %d %d %.2f: " % (phase, vph, p) + " | ".join(
                "%s %+.0f [%+.0f, %+.0f]" % (rule, row[rule]["d_delay"], row[rule]["d_delay_lo"], row[rule]["d_delay_hi"])
                for rule in ("g1", "oracle", "gd")))
    print("\n=== decision disagreements at phase 10 (one_block sums over seeds) ===")
    for sc, vph, p in [("one_block", 650, 0.5), ("one_block", 650, 0.75), ("one_block", 700, 0.5), ("one_block", 700, 0.75)]:
        d = ADEC[(10, sc, vph, p)]
        print("| %d %.2f | %d | %d | r50 %d | BA %d AB %d | BA socc %.2f ge4 %.0f | gotA %.1f estA %.1f gotB %.1f estB %.1f |"
              % (vph, p, d["n_dec"], d["n_dis"], d["dis_r50"], d["ba_r50"], d["ab_r50"], d["ba_socc"] / max(1, d["ba_r50"]),
                 d["ba_ge4"], d["ba_gotA"] / max(1, d["ba_r50"]), d["ba_estA"] / max(1, d["ba_r50"]),
                 d["ba_gotB"] / max(1, d["ba_r50"]), d["ba_estB"] / max(1, d["ba_r50"])))
    print("\n=== totals over all sweep conditions ===")
    for rule in ("g1", "gd"):
        x = [r for r in ROWS if r["rule"] == rule]
        print("%s: cells %d, gain %d, loss %d, mean d_delay %.0f" % (
            rule, len(x), sum(r["gain"] for r in x), sum(r["loss"] for r in x),
            sum(r["d_delay"] for r in x) / len(x)))
