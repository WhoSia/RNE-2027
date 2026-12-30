"""Verdicts of PLAN.md (R1-R5) from contrasts.csv and diffs.csv.  python summarize.py"""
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
    return sum(d) / n, m[int(0.025 * resamples)], m[int(0.975 * resamples) - 1]


def gl(cons, pair, slot, lost):
    cs = [c for c in cons if c["pair"] == pair and int(c["slot_s"]) == slot and int(c["lost_s"]) == lost]
    return sum(float(c["d_delay_hi"]) < 0 for c in cs), sum(float(c["d_delay_lo"]) > 0 for c in cs), len(cs)


def main():
    cons, diffs = load("contrasts.csv"), load("diffs.csv")
    P = {}
    for slot in (10, 15, 20, 30):
        for lost in (0, 4):
            for pair in ("gdN-gd", "gdN-g0", "gd-g0"):
                P[pair, slot, lost] = pooled(diffs, pair, slot, lost)
                g, l, n = gl(cons, pair, slot, lost)
                m, lo, hi = P[pair, slot, lost]
                print(f"D {slot:2d} l {lost} {pair:7s} {m:+9.1f} [{lo:+9.1f}, {hi:+9.1f}]  gain {g:2d} loss {l:2d} of {n}")
    below = lambda k: P[k][2] < 0
    print("R1", "held" if below(("gdN-gd", 20, 0)) else "FAILED")
    print("R2", "held" if all(below(("gdN-gd", s, 0)) for s in (10, 15, 30)) else "FAILED")
    r3 = sum(below(("gdN-gd", s, 4)) for s in (10, 15, 20, 30))
    print("R3", r3, "of 4 ->", "held" if r3 >= 3 else "FAILED")
    r4 = sum(below(("gdN-g0", s, l)) for s in (10, 15, 20, 30) for l in (0, 4))
    print("R4", r4, "of 8 ->", "held" if r4 == 8 else "FAILED")
    r5 = all(not below(("gd-g0", 10, l)) for l in (0, 4)) and all(below(("gdN-g0", 10, l)) for l in (0, 4))
    print("R5", "held" if r5 else "FAILED")


if __name__ == "__main__":
    main()
