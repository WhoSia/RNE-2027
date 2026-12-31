"""Verdicts of PLAN.md (T2-T5) from contrasts.csv and diffs.csv.  python summarize.py"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(n):
    with open(HERE / n) as f:
        return list(csv.DictReader(f))


def pooled(diffs, pair, slot, lost, resamples=2000, seed=1):
    d = [float(r["d"]) for r in diffs if r["pair"] == pair and int(r["slot_s"]) == slot and int(r["lost_s"]) == lost]
    rng, n = random.Random(seed), len(d)
    m = sorted(sum(rng.choices(d, k=n)) / n for _ in range(resamples))
    return sum(d) / n, m[int(0.025 * resamples)], m[int(0.975 * resamples) - 1], n


def gl(cons, pair, slot, lost):
    cs = [c for c in cons if c["pair"] == pair and int(c["slot_s"]) == slot and int(c["lost_s"]) == lost]
    return sum(float(c["d_delay_hi"]) < 0 for c in cs), sum(float(c["d_delay_lo"]) > 0 for c in cs), len(cs)


def main():
    cons, diffs = load("contrasts.csv"), load("diffs.csv")
    slots = sorted({int(r["slot_s"]) for r in cons})
    points = [(s, l) for s in slots for l in (0, 4)]
    pairs = ("gd-g0", "gdT-gd", "gdT-g0", "gdNT-gdT", "gdNT-g0")
    P = {}
    for s, l in points:
        for pair in pairs:
            P[pair, s, l] = pooled(diffs, pair, s, l)
            g, loss, n = gl(cons, pair, s, l)
            m, lo, hi, rows = P[pair, s, l]
            print(f"D {s:2d} l {l} {pair:8s} {m:+9.1f} [{lo:+9.1f}, {hi:+9.1f}]  gain {g:2d} loss {loss:2d} of {n:2d} ({rows} rows)")
    print()
    below = lambda k: P[k][2] < 0
    above = lambda k: P[k][1] > 0
    t2 = all(above(("gd-g0", 10, l)) for l in (0, 4))
    t3 = all(below(("gdT-g0", 10, l)) for l in (0, 4))
    t4 = all(below(("gdT-g0", s, l)) for s, l in points)
    t5 = all(below(("gdNT-gdT", s, l)) for s, l in points)
    print("T2 gd loses to g0 at Delta 10, both lost times:", "held" if t2 else "FAILED")
    print("T3 gdT beats g0 at Delta 10, both lost times:", "held" if t3 else "FAILED")
    print("T4 gdT beats g0 at all 6 points:", "held" if t4 else "FAILED",
          f"({sum(below(('gdT-g0', s, l)) for s, l in points)} of {len(points)})")
    print("T5 gdNT beats gdT at all 6 points:", "held" if t5 else "FAILED",
          f"({sum(below(('gdNT-gdT', s, l)) for s, l in points)} of {len(points)})")
    print()
    for s, l in points:
        d10 = P["gd-g0", s, l][0]
        dt = P["gdT-g0", s, l][0]
        print(f"point {s:2d}/{l}: gd-g0 {d10:+9.1f}, gdT-g0 {dt:+9.1f}, change {dt - d10:+9.1f}")
    # mean delay per rule, for context
    runs = load("runs.csv")
    for s, l in points:
        rs = [r for r in runs if int(r["slot_s"]) == s and int(r["lost_s"]) == l]
        means = {rule: sum(float(r["delay"]) for r in rs if r["rule"] == rule) / len([r for r in rs if r["rule"] == rule])
                 for rule in ("g0", "gd", "gdT", "gdNT")}
        print(f"mean delay {s:2d}/{l}: " + " ".join(f"{k} {v:,.0f}" for k, v in means.items()))


if __name__ == "__main__":
    main()
