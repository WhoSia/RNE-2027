"""Residue-level probe of count_pick at C 60 for Delta 20 (L = 3) (PLAN.md; plan committed before this
code and the run, 3bb95c1d).

    python gd20.py [processes]     (writes residue.csv and phase.csv here)
"""
import sys
from itertools import chain
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261226" / "gd30"))
import gd30 as g30  # noqa: E402

tm, ctm, heavy, ab = g30.tm, g30.ctm, g30.heavy, g30.ab
SEEDS = range(1720, 1760)
SLOT, STEP = 20, 2
CYCLE, GREEN, RED, LOST = 60, 20, 40, 0
RES_KEYS = g30.RES_KEYS
SCENARIOS, VPHS, PS = g30.SCENARIOS, g30.VPHS, g30.PS


def phases() -> tuple:
    """The 2 s phase lattice of Delta 20: 0, 2, ..., 18."""
    return tuple(range(0, SLOT, STEP))


def conditions() -> list:
    """All 80 (slot, phase, cell) conditions of PLAN.md: 10 phases x 8 cells."""
    return [(SLOT, phase, *c) for phase in phases() for c in tm.cells()]


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one probe condition (slot, phase, scenario, vph, p) over `seeds` and return its rows.

    Pre: slot is 20, phase a multiple of 2 below 20, scenario in SCENARIOS, vph in VPHS, p in PS.
    Post: returns (res_rows, phase_row): one residue row per residue r seen (sums and n) and one phase
    row with the mean delay and mean decision count per run. The run is gd30.probe_seed untouched.
    """
    slot, phase, scenario, vph, p = cond
    assert slot == SLOT and 0 <= phase < SLOT and phase % STEP == 0, cond
    assert scenario in SCENARIOS and vph in VPHS and p in PS, cond
    seeds = list(seeds)
    assert seeds and len(set(seeds)) == len(seeds), "need distinct seeds"
    results = [g30.probe_seed(s, slot, phase, scenario, vph, p) for s in seeds]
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
