"""Verdicts for PLAN.md (gd-30 residue probe) from residue.csv, phase.csv and the gcdphase sweep."""
import csv
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRE = tuple(range(50, 60))
PRE30 = tuple(range(50, 60, 2))
EARLY = (20, 22, 24, 26, 28)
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
    """Read one CSV, converting numeric fields and adding gain/loss flags when an interval is present."""
    with open(path) as f:
        rows = list(csv.DictReader(f))
    out = [{k: parse_value(k, v) for k, v in r.items()} for r in rows]
    for r in out:
        if r.get("d_delay_hi") is not None:
            r["gain"] = r["d_delay_hi"] < 0
            r["loss"] = r["d_delay_lo"] > 0
    return out


def coset(slot: int, phase: int) -> list:
    """The expected decision residues of one phase over the 60 s cycle: {phase + j*g mod 60}, g = gcd(slot, 60)."""
    g = gcd(slot, 60)
    return sorted({(phase + j * g) % 60 for j in range(60 // g)})


def slot_rows(rows: list, slot: int) -> list:
    """All rows of one slot."""
    return [r for r in rows if r["slot_s"] == slot]


def res_sum(rows: list, slot: int, rlist) -> dict:
    """Sums of the residue fields over the cells and residues in `rlist` of one slot."""
    sel = [r for r in rows if r["slot_s"] == slot and r["r"] in rlist]
    assert sel, (slot, rlist)
    return {k: sum(r[k] for r in sel) for k in ("n", "pick_a", "est_a", "est_b", "socc", "green", "a_q", "b_q")}


def res_means(sums: dict) -> dict:
    """Mean pick-A share, est margin and state values from the sums of one residue set."""
    n = sums["n"]
    return {"n": n, "pick_a": sums["pick_a"] / n, "margin": (sums["est_a"] - sums["est_b"]) / n,
            "socc": sums["socc"] / n, "green": sums["green"] / n, "a_q": sums["a_q"] / n, "b_q": sums["b_q"] / n}


def phase_sums(rows: list, slot: int, phase: int) -> dict:
    """Sums of the residue fields over the 8 cells of one (slot, phase)."""
    sel = [r for r in rows if r["slot_s"] == slot and r["phase_s"] == phase]
    assert len({(r["scenario"], r["vph"], r["p"]) for r in sel}) == 8, (slot, phase, len(sel))
    return {k: sum(r[k] for r in sel) for k in ("n", "pick_a", "est_a", "est_b")}


def phase_margin(rows: list, slot: int, phase: int) -> tuple:
    """(pick-A share, est margin, pre-green share) of one (slot, phase), pooled over its 8 cells."""
    s = phase_sums(rows, slot, phase)
    pre = sum(r["n"] for r in rows if r["slot_s"] == slot and r["phase_s"] == phase and r["r"] in PRE)
    return s["pick_a"] / s["n"], (s["est_a"] - s["est_b"]) / s["n"], pre / s["n"]


def sweep_point(ref: list, slot: int, phase: int) -> tuple:
    """Sweep values of one gd point from gcdphase contrasts: (pooled d_delay, n_gain, n_loss)."""
    sel = [r for r in ref if r["rule"] == "gd" and r["cycle_s"] == 60 and r["slot_s"] == slot
           and r["phase_s"] == phase]
    assert len(sel) == 8, (slot, phase, len(sel))
    return (sum(r["d_delay"] for r in sel) / len(sel), sum(r["gain"] for r in sel), sum(r["loss"] for r in sel))


def spearman(xs: list, ys: list) -> float:
    """Spearman rank correlation with average ranks for ties."""
    def rank(vals: list) -> list:
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        grouped = {}
        for pos, i in enumerate(order):
            grouped.setdefault(vals[i], []).append(pos)
        avg = {val: sum(ps) / len(ps) + 1 for val, ps in grouped.items()}
        return [avg[x] for x in vals]

    rx, ry = rank(xs), rank(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den


def verify_join(phase_rows: list, ref_runs: list) -> float:
    """Max |probe delay - gcdphase gd delay| over all 224 conditions; asserts it is at most 0.01."""
    worst = 0.0
    for r in phase_rows:
        m = [x for x in ref_runs if x["rule"] == "gd" and x["cycle_s"] == 60 and x["slot_s"] == r["slot_s"]
             and x["phase_s"] == r["phase_s"] and x["scenario"] == r["scenario"] and x["vph"] == r["vph"]
             and x["p"] == r["p"]]
        assert len(m) == 1, (r["slot_s"], r["phase_s"], r["scenario"], r["vph"], r["p"])
        worst = max(worst, abs(m[0]["delay"] - r["delay"]))
    assert worst <= 0.01, worst
    return worst


def m1_coset(rows: list) -> bool:
    """M1: the observed residues of every (slot, phase) equal its coset, all with n > 0."""
    ok = True
    for slot in (30, 25):
        phs = sorted({r["phase_s"] for r in rows if r["slot_s"] == slot})
        for ph in phs:
            seen = sorted({r["r"] for r in rows if r["slot_s"] == slot and r["phase_s"] == ph})
            ok = ok and seen == coset(slot, ph)
    return ok


def m2_pre_green(rows: list) -> bool:
    """M2: at Delta 30 the pre-green residues favour A and the early-red residues favour B."""
    pre = res_means(res_sum(rows, 30, PRE30))
    early = res_means(res_sum(rows, 30, EARLY))
    ok = pre["pick_a"] >= 0.6 and pre["margin"] >= 2.0 and early["pick_a"] <= 0.3 and early["margin"] <= -2.0
    print("M2 Delta 30 pre-green (r 50-58): pickA %.3f margin %+.2f | early-red (r 20-28): pickA %.3f margin %+.2f"
          % (pre["pick_a"], pre["margin"], early["pick_a"], early["margin"]))
    return ok


def m3_align(rows: list, ref: list) -> bool:
    """M3: phase pooled d_delay correlates with the phase est margin and is larger for pre-green cosets."""
    phs = sorted({r["phase_s"] for r in rows if r["slot_s"] == 30})
    dl = [sweep_point(ref, 30, ph)[0] for ph in phs]
    mg = [phase_margin(rows, 30, ph)[1] for ph in phs]
    rho = spearman(dl, mg)
    pre_ph = [ph for ph in phs if set(coset(30, ph)) & set(PRE)]
    other = [ph for ph in phs if ph not in pre_ph]
    a = sum(abs(sweep_point(ref, 30, ph)[0]) for ph in pre_ph) / len(pre_ph)
    b = sum(abs(sweep_point(ref, 30, ph)[0]) for ph in other) / len(other)
    ok = rho <= -0.6 and len(pre_ph) == 5 and a >= 2 * b
    print("M3 Delta 30: Spearman(d_delay, margin) %.3f | |d_delay| pre %s %.0f vs other %d %.0f (ratio %.2f)"
          % (rho, pre_ph, a, len(other), b, a / b))
    return ok


def m4_control(rows: list, ref: list) -> bool:
    """M4: the Delta 25 control self-averages (12 residues, 2 pre-green; range < 12k; no loss)."""
    phs = sorted({r["phase_s"] for r in rows if r["slot_s"] == 25})
    ok = all(len(coset(25, ph)) == 12 and len(set(coset(25, ph)) & set(PRE)) == 2 for ph in phs)
    pts = [sweep_point(ref, 25, ph) for ph in phs]
    rng = max(p[0] for p in pts) - min(p[0] for p in pts)
    ok = ok and rng < 12000 and all(p[2] == 0 for p in pts)
    print("M4 Delta 25: %d phases, 12 residues each with 2 pre-green | sweep range %.0f | n_loss total %d"
          % (len(phs), rng, sum(p[2] for p in pts)))
    return ok


def m5_share(rows: list, ref: list) -> bool:
    """M5: the pre-green share of the coset separates the Delta 30 phases (1/2 vs 0) and is 1/6 at Delta 25."""
    phs = sorted({r["phase_s"] for r in rows if r["slot_s"] == 30})
    shares = [phase_margin(rows, 30, ph)[2] for ph in phs]
    pre_ph = [ph for ph in phs if set(coset(30, ph)) & set(PRE)]
    pre_set = set(pre_ph)
    ok = True
    for ph, share in zip(phs, shares):
        ok = ok and (abs(share - 0.5) <= 0.02 if ph in pre_set else abs(share) <= 1e-9)
    phs25 = sorted({r["phase_s"] for r in rows if r["slot_s"] == 25})
    ok = ok and all(abs(phase_margin(rows, 25, ph)[2] - 1 / 6) <= 0.02 for ph in phs25)
    mp = sum(phase_margin(rows, 30, ph)[1] for ph in pre_ph) / len(pre_ph)
    mo = sum(phase_margin(rows, 30, ph)[1] for ph in phs if ph not in pre_set) / (len(phs) - len(pre_ph))
    ok = ok and mp - mo >= 2.0
    print("M5 Delta 30 pre-green share %s | mean margin pre %+.2f vs other %+.2f (gap %+.2f)"
          % ([round(x, 3) for x in shares], mp, mo, mp - mo))
    return ok


def exploratory(rows: list, ref: list) -> dict:
    """Exploratory (not judged by PLAN.md): which probe feature orders the Delta 30 phase means.

    Post: returns the Spearman correlations of the phase pooled d_delay with the estimate margin at the
    first residue r = p, at r = p + 30 and with their difference; prints the pre-green pick-A shares.
    """
    phs = sorted({r["phase_s"] for r in rows if r["slot_s"] == 30})
    dl = [sweep_point(ref, 30, ph)[0] for ph in phs]

    def side(ph: int, off: int) -> tuple:
        rs = [r for r in rows if r["slot_s"] == 30 and r["phase_s"] == ph and r["r"] == (ph + off) % 60]
        n = sum(r["n"] for r in rs)
        return sum(r["pick_a"] for r in rs) / n, sum(r["est_a"] - r["est_b"] for r in rs) / n, \
            sum(r["socc"] for r in rs) / n

    m1 = [side(ph, 0)[1] for ph in phs]
    m2 = [side(ph, 30)[1] for ph in phs]
    out = {"margin_r1": spearman(dl, m1), "margin_r2": spearman(dl, m2),
           "margin_diff": spearman(dl, [b - a for a, b in zip(m1, m2)]),
           "margin_sum": spearman(dl, [a + b for a, b in zip(m1, m2)]),
           "margin_r1_r2": spearman(m1, m2)}
    print("EXPLORATORY Delta 30: Spearman(d_delay, margin at r=p) %+.3f, (r=p+30) %+.3f, diff %+.3f, sum %+.3f; "
          "Spearman(margin r=p, margin r=p+30) %+.3f"
          % (out["margin_r1"], out["margin_r2"], out["margin_diff"], out["margin_sum"], out["margin_r1_r2"]))
    print("EXPLORATORY Delta 30 pre-green residues: r, pickA, margin, S occupancy")
    for r in PRE30:
        sel = [x for x in rows if x["slot_s"] == 30 and x["r"] == r]
        m = res_means({k: sum(x[k] for x in sel) for k in ("n", "pick_a", "est_a", "est_b", "socc", "green",
                                                           "a_q", "b_q")})
        print("   r %d: pickA %.3f margin %+.2f S occ %.2f" % (r, m["pick_a"], m["margin"], m["socc"]))
    return out


def tables(rows: list, ref: list) -> None:
    """Print the Delta 30 residue table, the phase coset table, the Delta 25 table and the join check."""
    print("=== Delta 30 residue table (pooled 8 cells x 40 seeds) ===")
    print("| r | n | pickA | margin | S occ | green | A q | B q |")
    for r in range(0, 60, 2):
        sel = [x for x in rows if x["slot_s"] == 30 and x["r"] == r]
        if sel:
            m = res_means({k: sum(x[k] for x in sel) for k in ("n", "pick_a", "est_a", "est_b", "socc", "green",
                                                               "a_q", "b_q")})
            print("| %d | %d | %.3f | %+.2f | %.2f | %.2f | %.1f | %.1f |"
                  % (r, m["n"], m["pick_a"], m["margin"], m["socc"], m["green"], m["a_q"], m["b_q"]))
    print("\n=== Delta 30 phase table (sweep pooled d_delay, probe pickA/margin/pre-share) ===")
    for ph in sorted({x["phase_s"] for x in rows if x["slot_s"] == 30}):
        d, ng, nl = sweep_point(ref, 30, ph)
        pa, mg, pre = phase_margin(rows, 30, ph)
        print("p %2d residues %s: d_delay %+8.0f n_gain %d n_loss %d | pickA %.3f margin %+.2f pre %.3f"
              % (ph, coset(30, ph), d, ng, nl, pa, mg, pre))
    print("\n=== Delta 25 phase table ===")
    for ph in sorted({x["phase_s"] for x in rows if x["slot_s"] == 25}):
        d, ng, nl = sweep_point(ref, 25, ph)
        pa, mg, pre = phase_margin(rows, 25, ph)
        print("p %2d: d_delay %+8.0f n_gain %d n_loss %d | pickA %.3f margin %+.2f pre %.3f"
              % (ph, d, ng, nl, pa, mg, pre))


def main() -> dict:
    """Print the tables and return the M1-M5 verdicts of PLAN.md."""
    rows = load(HERE / "residue.csv")
    phase_rows = load(HERE / "phase.csv")
    ref = load(HERE.parent / "gcdphase" / "contrasts.csv")
    ref_runs = load(HERE.parent / "gcdphase" / "runs.csv")
    assert len(phase_rows) == 224, len(phase_rows)
    worst = verify_join(phase_rows, ref_runs)
    print("join check: max |probe delay - gcdphase gd delay| = %.4f over 224 conditions" % worst)
    tables(rows, ref)
    v = {"M1": m1_coset(rows), "M2": m2_pre_green(rows), "M3": m3_align(rows, ref),
         "M4": m4_control(rows, ref), "M5": m5_share(rows, ref)}
    exploratory(rows, ref)
    print("\nverdicts:", v)
    return v


if __name__ == "__main__":
    main()
