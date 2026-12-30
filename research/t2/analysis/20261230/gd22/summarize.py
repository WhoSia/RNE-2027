"""Verdicts of PLAN.md (Q1-Q5) from runs.csv, contrasts.csv and diffs.csv.  python summarize.py"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRE, EARLY, ZERO = (10, 12, 14, 16, 18), (2, 4, 6, 8), (0,)


def load(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def pooled(diffs, pair, key, phases, resamples=2000, seed=1):
    d = [float(r["d"]) for r in diffs if r["pair"] == pair and r["key"] == key and int(r["phase_s"]) in phases]
    rng, n = random.Random(seed), len(d)
    means = sorted(sum(rng.choices(d, k=n)) / n for _ in range(resamples))
    return sum(d) / n, means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1], n


def cells(cons, pair, phases):
    return [c for c in cons if c["pair"] == pair and int(c["phase_s"]) in phases]


def gl(cs, key="delay"):
    g = sum(float(c[f"d_{key}_hi"]) < 0 for c in cs)
    lo = sum(float(c[f"d_{key}_lo"]) > 0 for c in cs)
    return g, lo


def main():
    cons, diffs = load("contrasts.csv"), load("diffs.csv")
    z = [abs(float(r["d"])) for r in diffs if r["pair"] == "gdP-gd" and r["key"] == "delay" and r["phase_s"] == "0"]
    print(f"Q1a phase 0 max |gdP-gd| delay = {max(z):.2e} over {len(z)} runs -> {'held' if max(z) < 1e-9 else 'FAILED'}")
    for name, ph in (("pre-green p10-18", PRE), ("early p2-8", EARLY), ("phase 0", ZERO), ("all", PRE + EARLY + ZERO)):
        for pair in ("gdP-gd", "gdN-gd", "gdN-gdP", "gd-g0", "gdP-g0"):
            cs = cells(cons, pair, ph)
            m, lo, hi, n = pooled(diffs, pair, "delay", ph)
            bm, blo, bhi, _ = pooled(diffs, pair, "blocked_s", ph)
            g, l = gl(cs)
            print(f"{name:17s} {pair:8s} cells {len(cs):2d}  d_delay {m:+9.1f} [{lo:+9.1f}, {hi:+9.1f}] gain {g:2d} loss {l:2d}"
                  f"  d_blocked {bm:+7.1f} [{blo:+7.1f}, {bhi:+7.1f}]")
    cs = cells(cons, "gdP-gd", PRE)
    m, lo, hi, _ = pooled(diffs, "gdP-gd", "delay", PRE)
    g, l = gl(cs)
    print(f"Q2 pooled {m:+.1f} [{lo:+.1f}, {hi:+.1f}], gain {g}, loss {l} -> {'held' if hi < 0 and g >= l + 5 else 'FAILED'}")
    bm, blo, bhi, _ = pooled(diffs, "gdP-gd", "blocked_s", PRE)
    print(f"Q3 pooled d_blocked {bm:+.1f} [{blo:+.1f}, {bhi:+.1f}] -> {'held' if blo > 0 else 'FAILED'}")
    m4, lo4, hi4, _ = pooled(diffs, "gdN-gdP", "delay", PRE + EARLY + ZERO)
    print(f"Q4 pooled gdN-gdP {m4:+.1f} [{lo4:+.1f}, {hi4:+.1f}] -> {'held' if lo4 > 0 else 'FAILED'}")
    q5 = sum(float(c["d_blocked_s_lo"]) > 0 and float(c["d_delay_hi"]) < 0 for c in cs)
    print(f"Q5 cells with blocked up and delay down: {q5} of {len(cs)} -> {'held' if q5 >= 10 else 'FAILED'}")
    print("\nper phase gdP-gd (cell-mean d_delay, gain/loss) and gd-g0 / gdP-g0 cell-mean d_delay:")
    for p in PRE + EARLY + ZERO:
        a = cells(cons, "gdP-gd", (p,))
        b, c = cells(cons, "gd-g0", (p,)), cells(cons, "gdP-g0", (p,))
        mean = lambda xs: sum(float(x["d_delay"]) for x in xs) / len(xs)
        print(f"  p {p:2d}: gdP-gd {mean(a):+8.1f} gain {gl(a)[0]} loss {gl(a)[1]} | gd-g0 {mean(b):+9.1f} | gdP-g0 {mean(c):+9.1f}")


if __name__ == "__main__":
    main()
