"""Skip-flag probe of count_pick at C 60, Delta 20, fresh seeds 3100-3139 (PLAN.md; plan committed before
this code and the run).

    python gd21.py [processes]     (writes residue.csv and phase.csv here)
"""
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "20261229" / "gd20"))
import gd20 as g20  # noqa: E402

g30, tm, ctm, heavy, ab = g20.g30, g20.tm, g20.ctm, g20.heavy, g20.ab
SEEDS = range(3100, 3140)
SLOT, CYCLE, GREEN, RED, LOST = g20.SLOT, g20.CYCLE, g20.GREEN, g20.RED, g20.LOST
RES_KEYS = g20.RES_KEYS + ("pre_a", "skip", "skip_from_a", "skip_from_b", "cs_a_false", "cs_b_false")
phases, conditions = g20.phases, g20.conditions


def pre_skip(est: dict, phase: int) -> int:
    """The pick of count_pick before its skip line: other if est[other] > est[phase] + EPS, else phase."""
    other = 1 - phase
    return other if est[other] > est[phase] + ctm.EPS else phase


def probe_seed(seed: int, slot: int, phase: int, scenario: str, vph: int, p: float) -> tuple:
    """Run one seed of gd with a spy on count_pick and return (delay, log).

    Post: one tuple per decision: (r, pick, est_a, est_b, S occ, S green, A amount, B amount, pre, cs_a, cs_b);
    pick is the returned one, pre the pick before the skip, cs_a/cs_b can_send of A/B under the run's test.
    The spy returns the rule's own result untouched.
    """
    j = tm.junction("fifo", scenario, (GREEN, RED), 0)
    prof = {k: ctm.free_flow_profile(tm.junction("fifo", scenario, 60, 0), k) for k in (ctm.S, ctm.T, ctm.B)}
    arr, dests = heavy.inputs(seed, vph, p)
    log = []
    real = ctm.count_pick

    def spy(app, links, cur, t, *rest, **kw):
        pick, est = real(app, links, cur, t, *rest, **kw)
        test = kw.get("test", rest[3] if len(rest) > 3 else "entry")
        log.append((t % CYCLE, pick, est[0], est[1], links[ctm.S].occupancy(),
                    int(links[ctm.S].spec.is_green(t)), app[0].amount(), app[1].amount(), pre_skip(est, cur),
                    int(ctm.can_send(app[0], links, test)), int(ctm.can_send(app[1], links, test))))
        return pick, est

    ctm.count_pick = spy
    try:
        o = ctm.simulate("gd", slot, j, arr, dests, lost=LOST, test="entry", grid_phase=phase)
    finally:
        ctm.count_pick = real
    return ctm.delay(o["wait"], j, arr, dests, profiles=prof), log


def k1_ok(rec: tuple) -> bool:
    """K1 for one logged decision: a skip only when can_send(pre) false and can_send(other) true."""
    pick, pre, cs = rec[1], rec[8], (rec[9], rec[10])
    if pick != pre:
        return (not cs[pre]) and bool(cs[1 - pre]) and pick == 1 - pre
    return not ((not cs[pre]) and cs[1 - pre])


def condition(cond: tuple, seeds=SEEDS) -> tuple:
    """Run one condition (slot, phase, scenario, vph, p) over `seeds`; return (res_rows, phase_row, k1_bad)."""
    slot, phase, scenario, vph, p = cond
    assert slot == SLOT and 0 <= phase < SLOT and phase % 2 == 0, cond
    seeds = list(seeds)
    assert seeds and len(set(seeds)) == len(seeds), "need distinct seeds"
    results = [probe_seed(s, *cond) for s in seeds]
    per_r, bad = {}, 0
    for _, log in results:
        for rec in log:
            r, pick, ea, eb, socc, green, aq, bq, pre, csa, csb = rec
            bad += int(not k1_ok(rec))
            d = per_r.setdefault(r, {k: 0.0 for k in RES_KEYS})
            skip = int(pick != pre)
            for k, v in (("n", 1), ("pick_a", int(pick == 0)), ("est_a", ea), ("est_b", eb), ("socc", socc),
                         ("green", green), ("a_q", aq), ("b_q", bq), ("pre_a", int(pre == 0)), ("skip", skip),
                         ("skip_from_a", skip * int(pre == 0)), ("skip_from_b", skip * int(pre == 1)),
                         ("cs_a_false", 1 - csa), ("cs_b_false", 1 - csb)):
                d[k] += v
    head = {"slot_s": slot, "phase_s": phase, "scenario": scenario, "vph": vph, "p": p}
    res_rows = [{**head, "r": r, **{k: round(per_r[r][k], 4) for k in RES_KEYS}} for r in sorted(per_r)]
    phase_row = {**head, "delay": round(tm.mean([x[0] for x in results]), 4),
                 "n_dec": round(tm.mean([len(x[1]) for x in results]), 3), "k1_bad": bad}
    return res_rows, phase_row


def run(processes: int = 4) -> None:
    """Run every condition with `processes` workers and write residue.csv and phase.csv here."""
    with Pool(processes) as pool:
        out = pool.map(condition, conditions(), chunksize=1)
    assert len(out) == len(conditions())
    ab.write(HERE / "residue.csv", [r for rs, _ in out for r in rs])
    ab.write(HERE / "phase.csv", [p for _, p in out])


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
