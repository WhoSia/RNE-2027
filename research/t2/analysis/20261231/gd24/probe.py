"""Exploratory diagnostic after the gd-24 run: why does the travel-time shift change no decision at Delta 10 with
4 s lost time?

Logs, at every decision of gd (no shift) and gdT (shift), the two estimates and the two usable-slot budgets, so
the share of decisions where the budget, not the link room, decides the comparison can be counted.

    python probe.py      (prints a table; writes probe.csv here)
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
import gd24 as g  # noqa: E402

ctm, tm, heavy, ab = g.ctm, g.tm, g.heavy, g.ab
SEEDS = (3400, 3405, 3411, 3424)
POINTS = ((10, 0), (10, 4), (15, 0))
CELLS = tm.cells()


def budgets(phase, t, slot, ready_at, lost_for):
    out = {}
    for a in (0, 1):
        start = max(ready_at, t) if a == phase else t + lost_for(a)
        out[a] = ctm.Q * max(0, t + slot - start)
    return out


def logged_run(shift, seed, slot, lost, phase, scenario, vph, p):
    """One run of the count rule with shift, returning (delay, decisions) with budgets."""
    j = tm.junction("fifo", scenario, (g.GREEN, g.RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    inner, rows = [], []
    v = g.make_variant(shift, True, inner)

    def spy(app, links, cur, t, *rest, **kw):
        out = v(app, links, cur, t, *rest, **kw)
        rows.append((t, cur, out[0], out[1][0], out[1][1], *budgets(cur, t, slot, rest[1], rest[2])))
        return out

    real = ctm.count_pick
    ctm.count_pick = spy
    try:
        o = ctm.simulate("gd", slot, j, arr, dests, lost=lost, test="entry", grid_phase=phase)
    finally:
        ctm.count_pick = real
    o["delay"] = ctm.delay(o["wait"], j, arr, dests, profiles=prof)
    return o["delay"], rows


def main():
    out = []
    for slot, lost in POINTS:
        for shift in (False, True):
            dec, sat, picks_a, n = 0, 0, 0, 0
            for seed in SEEDS:
                for cell in CELLS:
                    _, rows = logged_run(shift, seed, slot, lost, 0, *cell)
                    for _, cur, pick, ea, eb, ba, bb in rows:
                        dec += 1
                        # room did not bind on either approach: both estimates equal their own budget
                        sat += int(ea >= ba - 1e-9 and eb >= bb - 1e-9)
                        picks_a += int(pick == 0)
                        n += 1
            out.append({"slot_s": slot, "lost_s": lost, "shift": int(shift), "decisions": n,
                        "both_saturated": sat, "sat_share": round(sat / n, 4),
                        "pick_a_share": round(picks_a / n, 4)})
    ab.write(HERE / "probe.csv", out)
    for r in out:
        print(f"Delta {r['slot_s']:2d} l {r['lost_s']} shift {r['shift']}: decisions {r['decisions']:4d} "
              f"both estimates at their budget {r['sat_share']:.3f}, pick A {r['pick_a_share']:.3f}")
    # how many decisions does the shift change inside a run whose trajectory is still identical?
    for slot, lost in POINTS:
        n_cells = 0
        for seed in SEEDS:
            for cell in CELLS:
                _, a = logged_run(False, seed, slot, lost, 0, *cell)
                _, b = logged_run(True, seed, slot, lost, 0, *cell)
                n_cells += int(any(x[2] != y[2] for x, y in zip(a, b)))
        print(f"Delta {slot:2d} l {lost}: cells with at least one different pick {n_cells} of {len(SEEDS) * len(CELLS)}")


if __name__ == "__main__":
    main()
