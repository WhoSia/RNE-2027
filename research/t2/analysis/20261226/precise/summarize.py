"""Verdicts for PLAN.md (A1 precision re-test) from contrasts.csv and the two earlier samples."""
import csv
from math import erf, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
Z95 = 1.96
ONE_BLOCK = (("one_block", 650, 0.5), ("one_block", 650, 0.75), ("one_block", 700, 0.5), ("one_block", 700, 0.75))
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


def normal_power(delta: float, sigma: float, n: int) -> float:
    """Normal-theory power of a two-sided 5 % test of mean `delta` with sd `sigma` and n seeds.

    Post: returns Phi(|delta| * sqrt(n) / sigma - 1.96); 1.0 if delta != 0 and sigma == 0, else 0.025.
    """
    assert n >= 1, n
    if sigma <= 0:
        return 1.0 if delta != 0 else 0.025
    z = abs(delta) * sqrt(n) / sigma - Z95
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def count_distribution(powers: list) -> list:
    """Exact Poisson-binomial law of the number of successes over independent cells with given powers.

    Post: returns a list of length len(powers) + 1; entry k is P(exactly k successes).
    """
    dist = [1.0]
    for p in powers:
        n = len(dist)
        dist = [(dist[k] if k < n else 0.0) * (1.0 - p) + (dist[k - 1] if k >= 1 else 0.0) * p for k in range(n + 1)]
    return dist


def pooled(rows: list, rule: str, scenario: str) -> tuple:
    """Pooled mean over the 4 cells of one scenario: (mean, lo, hi, se) with the independent-cell SE.

    Pre: rows holds exactly 4 contrast rows of `rule` in `scenario` with d_delay, d_delay_sd, n_seeds.
    """
    sel = [r for r in rows if r["rule"] == rule and r["scenario"] == scenario]
    assert len(sel) == 4, (rule, scenario, len(sel))
    m = sum(r["d_delay"] for r in sel) / 4
    se = (sum((r["d_delay_sd"] / sqrt(r["n_seeds"])) ** 2 for r in sel) ** 0.5) / 4
    return m, m - Z95 * se, m + Z95 * se, se


def old_gridphase(rule: str) -> list:
    """The 60-seed grid-phase contrast rows of `rule` at (slot 20, phase 10, lost 0), one per cell."""
    rows = load(HERE.parent / "gridphase" / "contrasts.csv")
    return [r for r in rows if r["rule"] == rule and r["slot_s"] == 20 and r["phase_s"] == 10 and r["lost_s"] == 0]


def old_gcdphase(rule: str) -> list:
    """The 40-seed gcd-phase anatomy contrast rows of `rule` at phase 10, one per cell."""
    rows = load(HERE.parent / "gcdphase" / "anatomy_contrasts.csv")
    return [r for r in rows if r["rule"] == rule and r["phase_s"] == 10]


def old_se(r: dict) -> float:
    """Standard error of an earlier sample's mean, from its 95 % interval half-width."""
    return (r["d_delay_hi"] - r["d_delay_lo"]) / (2 * Z95)


def find_cell(rows: list, cell: tuple) -> dict:
    """The row of one (scenario, vph, p) cell in a list of contrast rows."""
    sc, vph, p = cell
    m = [r for r in rows if r["scenario"] == sc and r["vph"] == vph and r["p"] == p]
    assert len(m) == 1, (cell, len(m))
    return m[0]


def z_diff(new_row: dict, old_row: dict) -> float:
    """z of the difference between the 200-seed mean and one earlier mean (independent seeds)."""
    se_new = new_row["d_delay_sd"] / sqrt(new_row["n_seeds"])
    se_old = old_se(old_row)
    return (old_row["d_delay"] - new_row["d_delay"]) / sqrt(se_old ** 2 + se_new ** 2)


def pooled_old(rows: list) -> tuple:
    """Pooled one_block mean and SE of an earlier sample from its four one_block rows."""
    se = (sum(old_se(r) ** 2 for r in rows) ** 0.5) / 4
    return sum(r["d_delay"] for r in rows) / 4, se


def weighted_mean(samples: list) -> float:
    """Inverse-variance weighted mean of [(mean, se), ...] independent samples."""
    w = [1.0 / (se ** 2) for _m, se in samples]
    return sum(wi * m for wi, (m, _se) in zip(w, samples)) / sum(w)


def p1_p3(rows: list) -> dict:
    """P1-P3 of PLAN.md: pooled one_block excess, its size against gd, and the 40/60-seed power."""
    v = {}
    m, lo, hi, se = pooled(rows, "oracle", "one_block")
    gd_m, gd_lo, gd_hi, _ = pooled(rows, "gd", "one_block")
    ob = [r for r in rows if r["rule"] == "oracle" and r["scenario"] == "one_block"]
    v["P1"] = m > 0 and lo > 0
    v["P2"] = 0 < m < 2500 and m <= 0.5 * abs(gd_m)
    p40 = [normal_power(r["d_delay"], r["d_delay_sd"], 40) for r in ob]
    p60 = [normal_power(r["d_delay"], r["d_delay_sd"], 60) for r in ob]
    d40, d60 = count_distribution(p40), count_distribution(p60)
    v["P3"] = sum(p < 0.5 for p in p40) >= 2 and d40[1] >= 0.05 and d60[3] >= 0.05
    print("P1 one_block pooled g-star %+.1f [%+.1f, %+.1f] (se %.1f), gd %+.1f [%+.1f, %+.1f]"
          % (m, lo, hi, se, gd_m, gd_lo, gd_hi))
    print("P3 powers at n 40: %s | n 60: %s" % ([round(p, 3) for p in p40], [round(p, 3) for p in p60]))
    print("P3 count law n 40: %s | P(1)=%.3f ; n 60: %s | P(3)=%.3f"
          % ([round(x, 3) for x in d40], d40[1], [round(x, 3) for x in d60], d60[3]))
    return v


def p4_compat(rows: list) -> dict:
    """P4 of PLAN.md: each earlier sample against the 200-seed estimate, per one_block cell and pooled."""
    new = [r for r in rows if r["rule"] == "oracle" and r["scenario"] == "one_block"]
    g60 = [find_cell(old_gridphase("oracle"), c) for c in ONE_BLOCK]
    g40 = [find_cell(old_gcdphase("oracle"), c) for c in ONE_BLOCK]
    ok = True
    out = []
    for cell, nr, r60, r40 in zip(ONE_BLOCK, new, g60, g40):
        z60, z40 = z_diff(nr, r60), z_diff(nr, r40)
        ok = ok and abs(z60) <= Z95 and abs(z40) <= Z95
        out.append((cell, nr["d_delay"], nr["d_delay_sd"], r60["d_delay"], z60, r40["d_delay"], z40))
    # pooled
    m, _lo, _hi, se_new = pooled(rows, "oracle", "one_block")
    pm60, se60 = pooled_old(g60)
    pm40, se40 = pooled_old(g40)
    z60p = (pm60 - m) / sqrt(se60 ** 2 + se_new ** 2)
    z40p = (pm40 - m) / sqrt(se40 ** 2 + se_new ** 2)
    ok = ok and abs(z60p) <= Z95 and abs(z40p) <= Z95
    print("P4 per cell (new | old60 z | old40 z):")
    for cell, nm, nsd, o60, z60, o40, z40 in out:
        print("   %-9s %3d p%.2f: new %+8.1f (sd %7.1f) | old60 %+8.1f z %+5.2f | old40 %+8.1f z %+5.2f"
              % (cell[0], cell[1], cell[2], nm, nsd, o60, z60, o40, z40))
    print("P4 pooled: new %+.1f | old60 %+.1f z %+.2f | old40 %+.1f z %+.2f" % (m, pm60, z60p, pm40, z40p))
    # weighted mean over the three independent samples (60 + 40 + 200 seeds)
    w_cells = []
    for cell, nr, r60, r40 in zip(ONE_BLOCK, new, g60, g40):
        w_cells.append(weighted_mean([(nr["d_delay"], nr["d_delay_sd"] / sqrt(nr["n_seeds"])),
                                      (r60["d_delay"], old_se(r60)), (r40["d_delay"], old_se(r40))]))
    w_pool = weighted_mean([(m, se_new), (pm60, se60), (pm40, se40)])
    print("P4 300-seed weighted means per one_block cell: %s | pooled %+.1f"
          % ([round(x, 1) for x in w_cells], w_pool))
    return {"P4": ok}


def p5_gd(rows: list) -> dict:
    """P5 of PLAN.md: gd on the 200 seeds (gains, losses, pooled one_block and two_block means)."""
    gd = [r for r in rows if r["rule"] == "gd"]
    gain, loss = sum(r["gain"] for r in gd), sum(r["loss"] for r in gd)
    m1, lo1, hi1, _ = pooled(rows, "gd", "one_block")
    m2, lo2, hi2, _ = pooled(rows, "gd", "two_block")
    v = gain == 8 and loss == 0 and m1 <= -2500 and m2 < 0
    print("P5 gd: gain %d loss %d | one_block %+.1f [%+.1f, %+.1f] | two_block %+.1f [%+.1f, %+.1f]"
          % (gain, loss, m1, lo1, hi1, m2, lo2, hi2))
    return {"P5": v}


def g1_exploratory(rows: list) -> None:
    """Exploratory g1 summary at the point (not judged by PLAN.md)."""
    g1 = [r for r in rows if r["rule"] == "g1"]
    m1, lo1, hi1, _ = pooled(rows, "g1", "one_block")
    m2, lo2, hi2, _ = pooled(rows, "g1", "two_block")
    print("g1 exploratory: gain %d loss %d | one_block %+.1f [%+.1f, %+.1f] | two_block %+.1f [%+.1f, %+.1f]"
          % (sum(r["gain"] for r in g1), sum(r["loss"] for r in g1), m1, lo1, hi1, m2, lo2, hi2))


def main() -> dict:
    """Print the precision tables and return the P1-P5 verdicts."""
    rows = load(HERE / "contrasts.csv")
    assert len(rows) == 24, len(rows)
    print("=== 200-seed contrasts at (C 60, Delta 20, phase 10, lost 0) ===")
    for rule in ("g1", "oracle", "gd"):
        print("--- %s ---" % rule)
        for r in rows:
            if r["rule"] == rule:
                print("  %-9s %3d p%.2f: %+9.1f [%+9.1f, %+9.1f] sd %8.1f gain %d loss %d"
                      % (r["scenario"], r["vph"], r["p"], r["d_delay"], r["d_delay_lo"], r["d_delay_hi"],
                         r["d_delay_sd"], r["gain"], r["loss"]))
    v = {}
    v.update(p1_p3(rows))
    v.update(p4_compat(rows))
    v.update(p5_gd(rows))
    g1_exploratory(rows)
    print("\nverdicts:", v)
    return v


if __name__ == "__main__":
    main()
