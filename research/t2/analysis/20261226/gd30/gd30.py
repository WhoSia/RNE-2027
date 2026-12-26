"""Residue-level probe of count_pick at C 60 for Delta 30 and Delta 25 (PLAN.md; plan committed before this
code and the run, f2287bbb).

    python gd30.py [processes]     (writes residue.csv and phase.csv here)
"""
import sys
from itertools import chain
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261225" / "timing"))
import timing as tm  # noqa: E402

ctm, heavy, base, ab = tm.ctm, tm.heavy, tm.base, tm.ab
SEEDS = range(1720, 1760)
SLOTS = ((30, 2), (25, 2))
CYCLE, GREEN, RED, LOST = 60, 20, 40, 0
RES_KEYS = ("n", "pick_a", "est_a", "est_b", "socc", "green", "a_q", "b_q")
SCENARIOS, VPHS, PS = ("one_block", "two_block"), (650, 700), (0.5, 0.75)


def phases(slot: int, step: int) -> tuple:
    """The phase lattice of one slot: 0, step, ..., slot - 1."""
    return tuple(range(0, slot, step))


def conditions() -> list:
    """All 224 (slot, phase, cell) conditions of PLAN.md: (15 + 13) phases x 8 cells."""
    return [(slot, phase, *c) for slot, step in SLOTS for phase in phases(slot, step) for c in tm.cells()]


def probe_seed(seed: int, slot: int, phase: int, scenario: str, vph: int, p: float) -> tuple:
    """Run one seed of gd with a spy on count_pick and return (delay, log).

    Post: log holds one tuple per decision point: (r, pick, est_a, est_b, S occupancy, S green, A amount,
    B amount); r = t mod 60, the pick is the returned one (after the entry skip).
    """
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    log = []
    real = ctm.count_pick

    def spy(*args, **kwargs):
        pick, est = real(*args, **kwargs)
        t, links, app = args[3], args[1], args[0]
        log.append((t % CYCLE, pick, est[0], est[1], links[ctm.S].occupancy(),
                    int(links[ctm.S].spec.is_green(t)), app[0].amount(), app[1].amount()))
        return pick, est

    ctm.count_pick = spy
    try:
        o = ctm.simulate("gd", slot, j, arr, dests, lost=LOST, test="entry", grid_phase=phase)
    finally:
        ctm.count_pick = real
    return ctm.delay(o["wait"], j, arr, dests, profiles=prof), log


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one probe condition (slot, phase, scenario, vph, p) over `seeds` and return its rows.

    Pre: slot in (30, 25), phase a multiple of 2 below slot, scenario in SCENARIOS, vph in VPHS, p in PS.
    Post: returns (res_rows, phase_row): one residue row per residue r seen (sums and n) and one phase row
    with the mean delay and mean decision count per run.
    """
    slot, phase, scenario, vph, p = cond
    assert slot in (30, 25) and 0 <= phase < slot and phase % 2 == 0, cond
    assert scenario in SCENARIOS and vph in VPHS and p in PS, cond
    seeds = list(seeds)
    assert seeds and len(set(seeds)) == len(seeds), "need distinct seeds"
    results = [probe_seed(s, slot, phase, scenario, vph, p) for s in seeds]
    log = list(chain.from_iterable(r[1] for r in results))
    per_r = {}
    for r, pick, ea, eb, socc, green, aq, bq in log:
        d = per_r.setdefault(r, {k: 0.0 for k in RES_KEYS})
        d["n"] += 1
        d["pick_a"] += int(pick == 0)
        d["est_a"] += ea
        d["est_b"] += eb
        d["socc"] += socc
        d["green"] += green
        d["a_q"] += aq
        d["b_q"] += bq
    head = {"slot_s": slot, "phase_s": phase, "scenario": scenario, "vph": vph, "p": p}
    res_rows = [{**head, "r": r, **{k: round(per_r[r][k], 4) for k in RES_KEYS}} for r in sorted(per_r)]
    phase_row = {**head, "delay": round(tm.mean([x[0] for x in results]), 4),
                 "n_dec": round(tm.mean([len(x[1]) for x in results]), 3)}
    return res_rows, phase_row


def run(processes: int = 4) -> None:
    """Run every probe condition with `processes` workers and write residue.csv and phase.csv here."""
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    assert len(out) == len(conditions())
    ab.write(HERE / "residue.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "phase.csv", [p for _, p in out])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
