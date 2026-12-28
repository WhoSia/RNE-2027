"""Verdicts for PLAN.md (gd-20 residue probe) from residue.csv, phase.csv and the gcdphase sweep."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "summarize_gd30", HERE.parents[1] / "20261226" / "gd30" / "summarize.py")
sm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sm)

SLOT = 20
PHASES = tuple(range(0, 20, 2))
PRE = (50, 52, 54, 56, 58)
PRE_PHASES = (10, 12, 14, 16, 18)
OTHER_PHASES = (0, 2, 4, 6, 8)


def res_margin(rows: list, r: int) -> float:
    """Mean est margin est[A] - est[B] pooled over the 8 cells at residue r of Delta 20."""
    return sm.res_means(sm.res_sum(rows, SLOT, [r]))["margin"]


def n1_coset(rows: list, phase_rows: list, ref_runs: list) -> bool:
    """N1: every phase visits its coset {p, p+20, p+40} mod 60, all n > 0, and the delay joins the sweep."""
    ok = len(phase_rows) == 80
    seen_all = set()
    for ph in PHASES:
        seen = sorted({r["r"] for r in rows if r["slot_s"] == SLOT and r["phase_s"] == ph})
        ns = [r["n"] for r in rows if r["slot_s"] == SLOT and r["phase_s"] == ph]
        ok = ok and seen == sm.coset(SLOT, ph) and len(ns) == 3 and all(n > 0 for n in ns)
        seen_all.update(seen)
    ok = ok and seen_all == set(range(0, 60, 2))
    worst = sm.verify_join(phase_rows, ref_runs)
    print("N1 coset: %d phases, %d even residues covered, all n > 0: %s | join max |probe - sweep| %.4f (<= 0.01)"
          % (len(PHASES), len(seen_all), ok, worst))
    return ok and worst <= 0.01


def n2_share(rows: list) -> bool:
    """N2: the 5 pre-green phases have pre-green share 1/3 (+-0.02); the other 5 have share 0."""
    shares = {ph: sm.phase_margin(rows, SLOT, ph)[2] for ph in PHASES}
    ok = all(abs(shares[ph] - 1 / 3) <= 0.02 for ph in PRE_PHASES)
    ok = ok and all(abs(shares[ph]) <= 1e-9 for ph in OTHER_PHASES)
    print("N2 pre-green share: %s" % {ph: round(shares[ph], 3) for ph in PHASES})
    return ok


def n3_gain(ref: list) -> bool:
    """N3: on the sweep at the 10 probed phases n_loss 0, range < 25k, and pre-green phases gain >= 3k more."""
    pts = {ph: sm.sweep_point(ref, SLOT, ph) for ph in PHASES}
    dl = [p[0] for p in pts.values()]
    rng = max(dl) - min(dl)
    nl = sum(p[2] for p in pts.values())
    pre = sum(pts[ph][0] for ph in PRE_PHASES) / len(PRE_PHASES)
    oth = sum(pts[ph][0] for ph in OTHER_PHASES) / len(OTHER_PHASES)
    ok = nl == 0 and rng < 25000 and pre <= oth - 3000
    print("N3 sweep at probed phases: n_loss %d | range %.0f | pre-green mean %.0f vs other %.0f (gap %.0f)"
          % (nl, rng, pre, oth, oth - pre))
    return ok


def n4_pregreen(rows: list) -> bool:
    """N4: pooled over the 5 even pre-green residues, pick-A >= 0.5 and mean est margin >= +2."""
    m = sm.res_means(sm.res_sum(rows, SLOT, PRE))
    ok = m["pick_a"] >= 0.5 and m["margin"] >= 2.0
    print("N4 pre-green residues r 50-58: pick-A %.3f margin %+.2f (n %d)"
          % (m["pick_a"], m["margin"], m["n"]))
    return ok


def n5_no_cap(rows: list, ref: list) -> bool:
    """N5: no entry-skip cap at r 56-58: pick-A(56,58) >= 0.5 and >= pick-A(50-54) - 0.05; |d| p 16,18 >= p 10-14."""
    hi = sm.res_means(sm.res_sum(rows, SLOT, (56, 58)))
    lo = sm.res_means(sm.res_sum(rows, SLOT, (50, 52, 54)))
    d_hi = sum(abs(sm.sweep_point(ref, SLOT, ph)[0]) for ph in (16, 18)) / 2
    d_lo = sum(abs(sm.sweep_point(ref, SLOT, ph)[0]) for ph in (10, 12, 14)) / 3
    ok = hi["pick_a"] >= 0.5 and hi["pick_a"] >= lo["pick_a"] - 0.05 and d_hi >= d_lo
    print("N5 cap check: pick-A r 56,58 %.3f (S occ %.2f) vs r 50-54 %.3f (S occ %.2f) | |d| p 16,18 %.0f vs p 10-14 %.0f"
          % (hi["pick_a"], hi["socc"], lo["pick_a"], lo["socc"], d_hi, d_lo))
    return ok


def exploratory(rows: list, ref: list) -> dict:
    """Exploratory (not judged by PLAN.md): which residue feature orders the Delta 20 phase means."""
    dl = [sm.sweep_point(ref, SLOT, ph)[0] for ph in PHASES]
    pm = [sm.phase_margin(rows, SLOT, ph)[1] for ph in PHASES]
    m1 = [res_margin(rows, ph) for ph in PHASES]
    m2 = [res_margin(rows, (ph + 20) % 60) for ph in PHASES]
    m3 = [res_margin(rows, (ph + 40) % 60) for ph in PHASES]
    out = {"phase_margin": sm.spearman(dl, pm), "margin_r1": sm.spearman(dl, m1),
           "margin_r2": sm.spearman(dl, m2), "margin_r3": sm.spearman(dl, m3),
           "margin_diff31": sm.spearman(dl, [c - a for a, c in zip(m1, m3)]),
           "margin_r1_r3": sm.spearman(m1, m3), "margin_r1_r2": sm.spearman(m1, m2),
           "margin_r2_r3": sm.spearman(m2, m3)}
    print("EXPLORATORY Delta 20: Spearman(d_delay, phase margin) %+.3f | (r=p) %+.3f (r=p+20) %+.3f (r=p+40) %+.3f"
          % (out["phase_margin"], out["margin_r1"], out["margin_r2"], out["margin_r3"]))
    print("EXPLORATORY Delta 20: diff m(p+40)-m(p) %+.3f | Spearman m(p),m(p+40) %+.3f, m(p),m(p+20) %+.3f, m(p+20),m(p+40) %+.3f"
          % (out["margin_diff31"], out["margin_r1_r3"], out["margin_r1_r2"], out["margin_r2_r3"]))
    print("EXPLORATORY Delta 20 pre-green residues: r, phase, pickA, margin, S occupancy")
    for r in PRE:
        sel = [x for x in rows if x["slot_s"] == SLOT and x["r"] == r]
        m = sm.res_means({k: sum(x[k] for x in sel) for k in ("n", "pick_a", "est_a", "est_b", "socc",
                                                              "green", "a_q", "b_q")})
        ph = (r - 40) % 60
        print("   r %d (p %d): pickA %.3f margin %+.2f S occ %.2f" % (r, ph, m["pick_a"], m["margin"], m["socc"]))
    return out


def tables(rows: list, ref: list) -> None:
    """Print the Delta 20 residue table (even residues) and the phase coset table."""
    print("=== Delta 20 residue table (pooled 8 cells x 40 seeds, even residues) ===")
    print("| r | n | pickA | margin | S occ | green | A q | B q |")
    for r in range(0, 60, 2):
        sel = [x for x in rows if x["slot_s"] == SLOT and x["r"] == r]
        if sel:
            m = sm.res_means({k: sum(x[k] for x in sel) for k in ("n", "pick_a", "est_a", "est_b", "socc",
                                                                  "green", "a_q", "b_q")})
            print("| %d | %d | %.3f | %+.2f | %.2f | %.2f | %.1f | %.1f |"
                  % (r, m["n"], m["pick_a"], m["margin"], m["socc"], m["green"], m["a_q"], m["b_q"]))
    print("\n=== Delta 20 phase table (sweep pooled d_delay, probe pickA/margin/pre-share) ===")
    for ph in PHASES:
        d, ng, nl = sm.sweep_point(ref, SLOT, ph)
        pa, mg, pre = sm.phase_margin(rows, SLOT, ph)
        print("p %2d residues %s: d_delay %+8.0f n_gain %d n_loss %d | pickA %.3f margin %+.2f pre %.3f"
              % (ph, sm.coset(SLOT, ph), d, ng, nl, pa, mg, pre))


def main() -> dict:
    """Print the tables and return the N1-N5 verdicts of PLAN.md."""
    rows = sm.load(HERE / "residue.csv")
    phase_rows = sm.load(HERE / "phase.csv")
    ref = sm.load(HERE.parents[1] / "20261226" / "gcdphase" / "contrasts.csv")
    ref_runs = sm.load(HERE.parents[1] / "20261226" / "gcdphase" / "runs.csv")
    assert len(phase_rows) == 80, len(phase_rows)
    tables(rows, ref)
    v = {"N1": n1_coset(rows, phase_rows, ref_runs), "N2": n2_share(rows), "N3": n3_gain(ref),
         "N4": n4_pregreen(rows), "N5": n5_no_cap(rows, ref)}
    exploratory(rows, ref)
    print("\nverdicts:", v)
    return v


if __name__ == "__main__":
    main()
