"""Parity and fallback tests for the rne-kernels ctypes bridge (research/t2/rne_kernels.py).

Every kernel result must equal the pure-Python result exactly (dict equality on ints and
floats).  With the crate built (crates/rne-kernels/target/release/librne_kernels.so) the
tests compare kernel vs Python; with RNE_KERNELS=0 both sides are the Python paths.
"""
import random
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "analysis" / "20261224" / "ctm"))

import ctm  # noqa: E402
import dual_lane_v11 as dl  # noqa: E402
import rne_kernels  # noqa: E402
import spatial_v10 as sv  # noqa: E402


def _both(fn):
    """Run fn() with kernels enabled and disabled; return (enabled_result, python_result).

    The caller's enabled/disabled state (e.g. RNE_KERNELS=0) is restored afterwards.
    """
    prev_off = rne_kernels._FORCE_OFF
    rne_kernels.set_enabled(True)
    try:
        a = fn()
    finally:
        rne_kernels._FORCE_OFF = prev_off
    rne_kernels.set_enabled(False)
    try:
        b = fn()
    finally:
        rne_kernels._FORCE_OFF = prev_off
    return a, b


def _demand(seed, vph=700, horizon=500):
    rng = random.Random("demand:%d:%d:%d" % (seed, vph, horizon))
    n = vph * horizon // 3600
    a = [False] * horizon
    for t in sorted(rng.randrange(horizon) for _ in range(n)):
        a[t] = True
    b = [False] * horizon
    for t in sorted(rng.randrange(horizon) for _ in range(n)):
        b[t] = True
    dests = [0 if rng.random() < 0.5 else 1 for _ in range(sum(a))]
    return [(a[t], b[t]) for t in range(horizon)], dests


class Round9(unittest.TestCase):
    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_round9_matches_python_round(self):
        lib = rne_kernels._get()
        rng = random.Random(2027)
        cases = [0.0, 1.0, 0.5, 2.5, 0.1234567895, 1.0000000005, 123456.12345678949, 1e-10, 1e-9]
        for _ in range(20000):
            e = rng.uniform(-8, 8)
            x = rng.random() * (10.0 ** e)
            if rng.random() < 0.3:
                x = round(x, 9) + 5e-10 * rng.choice((-1, 1))
            cases.append(x)
        for x in cases:
            self.assertEqual(lib.rne_round9(x), round(x, 9), repr(x))


class CtmLoop(unittest.TestCase):
    def _parity(self, **kw):
        args = dict(policy="gd", param=20, lost=0, test="entry", horizon=500, trace=None,
                    lost_mode="both", grid_phase=0, shadow=None, hold=False, oracle=False)
        args.update(kw)
        a, b = _both(lambda: ctm.simulate(args["policy"], args["param"], args["j"], args["arrivals"],
                                          args["dests"], lost=args["lost"], test=args["test"],
                                          horizon=args["horizon"], trace=args["trace"],
                                          lost_mode=args["lost_mode"], grid_phase=args["grid_phase"],
                                          shadow=args["shadow"], hold=args["hold"], oracle=args["oracle"]))
        self.assertEqual(a, b, args["policy"])
        return a

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_simulate_policies_match_python(self):
        arrivals, dests = _demand(3201, 700, 500)
        for scenario, pocket in (("one_block", 0), ("two_block", 10)):
            j = ctm.scenario(scenario, 5, pocket=pocket, shared_stopline=(pocket > 0))
            for policy in ("linear", "queue_only", "g0", "g0.5", "g1", "g1.5", "gd", "gd0"):
                for test in ("entry", "not_full"):
                    for lost, mode in ((0, "both"), (4, "into_B")):
                        out = self._parity(policy=policy, param=20, j=j, arrivals=arrivals,
                                           dests=dests, lost=lost, test=test, lost_mode=mode)
                        self.assertGreater(out["left"], 0)

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_simulate_lost_modes_and_grid_phases(self):
        arrivals, dests = _demand(3202, 650, 500)
        j = ctm.scenario("one_block", 5)
        for mode in ("both", "into_A", "into_B", "none"):
            for phase in (0, 5, 10, 15):
                self._parity(policy="gd", param=20, j=j, arrivals=arrivals, dests=dests,
                             lost=4, lost_mode=mode, grid_phase=phase)
        for policy in ("g0", "g1.5"):
            self._parity(policy=policy, param=15, j=j, arrivals=arrivals, dests=dests, grid_phase=10)

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_simulate_count_pick_variants_match_python(self):
        gd22_dir = HERE / "analysis" / "20261230" / "gd22"
        sys.path.insert(0, str(gd22_dir))
        import gd22
        real = ctm.count_pick
        try:
            plain = gd22.run_rule("gd", 3201, 10, "two_block", 650, 0.5)
            for mode, rule in (("N", "gdN"), ("P", "gdP")):
                wrapper = gd22.make_variant(real, mode)
                self.assertEqual(getattr(wrapper, "rne_kernel_variant", None), 1 if mode == "N" else 2)
                for phase in (0, 5, 10, 15):
                    ctm.count_pick = wrapper
                    a, b = _both(lambda: gd22.run_rule(rule, 3201, phase, "two_block", 650, 0.5))
                    self.assertEqual(a, b, (rule, phase))
                ctm.count_pick = real
            ctm.count_pick = gd22.make_variant(real, "P")
            self.assertNotEqual(gd22.run_rule("gdP", 3201, 10, "two_block", 650, 0.5), plain)
            # a logging wrapper must stay on the Python path (no kernel tag)
            log = []
            ctm.count_pick = gd22.make_variant(real, "N", log)
            self.assertFalse(hasattr(ctm.count_pick, "rne_kernel_variant"))
            gd22.run_rule("gdN", 3201, 0, "two_block", 650, 0.5)
            self.assertTrue(log)
        finally:
            ctm.count_pick = real
            if str(gd22_dir) in sys.path:
                sys.path.remove(str(gd22_dir))

    def test_free_flow_profile_matches_python(self):
        for scenario, pocket in (("one_block", 0), ("two_block", 10)):
            for shared in (False, True):
                for k in (ctm.S, ctm.T, ctm.B):
                    a, b = _both(lambda: ctm.free_flow_profile(
                        ctm.scenario(scenario, 5, pocket=pocket, shared_stopline=shared and pocket > 0),
                        k, horizon=150))
                    self.assertEqual(a, b)
                    self.assertEqual(len(a), 150)

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_traced_and_shadow_runs_stay_on_python_and_agree(self):
        arrivals, dests = _demand(7, 650, 500)
        j = ctm.scenario("one_block", 5)
        plain = self._parity(policy="gd", param=15, j=j, arrivals=arrivals, dests=dests)
        prev_off = rne_kernels._FORCE_OFF
        frames_k, frames_b = [], []
        rne_kernels.set_enabled(True)
        try:
            traced_k = ctm.simulate("gd", 15, j, arrivals, dests, horizon=500, trace=frames_k)
            rne_kernels.set_enabled(False)
            traced_b = ctm.simulate("gd", 15, j, arrivals, dests, horizon=500, trace=frames_b)
        finally:
            rne_kernels._FORCE_OFF = prev_off
        self.assertEqual(frames_k, frames_b)
        self.assertEqual(len(frames_k), 500)
        self.assertEqual(traced_k, traced_b)
        for key in plain:
            self.assertEqual(traced_k[key], plain[key])
        shadow = self._parity(policy="g0", param=20, j=j, arrivals=arrivals, dests=dests, shadow="g1")
        self.assertGreater(shadow["decisions"], 0)


class DualLaneLoop(unittest.TestCase):
    def _parity(self, c, events):
        a, b = _both(lambda: dl.run(c, events))
        self.assertEqual(a, b)
        return a

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_run_variants_match_python(self):
        cfg = dl.DualConfig
        base = sv.Config(seed=3, duration_s=720)
        cases = [
            cfg(base=base),
            cfg(base=sv.Config(seed=4, duration_s=720, pocket_length_m=14., phase_order="lagging"),
                receiver_mode="cells", receiver_slots=4, through_B_share=.5, downstream_green_s=30),
            cfg(base=sv.Config(seed=5, duration_s=720, pocket_length_m=0.),
                receiver_mode="cells", receiver_slots=3, through_B_share=.3, downstream_green_s=20,
                downstream_offset_s=10),
            cfg(base=sv.Config(seed=6, duration_s=720, pocket_length_m=28.),
                receiver_mode="cells", receiver_slots=4, receiver_split=True, through_B_share=.5),
            cfg(base=sv.Config(seed=6, duration_s=720, pocket_length_m=28.),
                receiver_mode="cells", receiver_slots=4, receiver_split=True, receiver_split_left_free=True),
            cfg(base=sv.Config(seed=7, duration_s=720, pocket_length_m=70., demand_vph=1800, left_fraction=.5),
                through_B_share=.5, allow_lane_changes=True, change_zone_m=70.,
                lane_change_windows=tuple((20 + 120 * k, 35 + 120 * k) for k in range(6)),
                receiver_mode="cells", receiver_slots=4),
            cfg(base=sv.Config(seed=8, duration_s=720, pocket_length_m=28., demand_vph=1800, left_fraction=.5),
                through_B_share=.5, allow_lane_changes=True, change_zone_m=70.,
                lane_change_gap_confirmation_s=2, lane_change_target_gap_cells=2,
                receiver_mode="cells", receiver_slots=4),
            cfg(base=sv.Config(seed=9, duration_s=720), through_B_share=.5, receiver_mode="fifo",
                receiver_slots=3, receiver_headway_s=2),
            cfg(base=sv.Config(seed=10, duration_s=720, pocket_length_m=28.), through_B_share=.5,
                receiver_mode="cells", receiver_slots=4, receiver_headway_s=2,
                receiver_closures=((100, 140), (300, 320))),
            cfg(base=sv.Config(seed=11, duration_s=720, pocket_length_m=28., left_fraction=.4),
                through_B_share=1.0, receiver_mode="cells", receiver_slots=2, downstream_conflict_gap_s=1),
            cfg(base=sv.Config(seed=12, duration_s=720, pocket_length_m=28., left_fraction=.3),
                through_B_share=0.0, receiver_mode="cells", receiver_slots=2, downstream_conflict_gap_s=2,
                downstream_cycle_s=45, downstream_green_s=25, downstream_offset_s=7, receiver_headway_s=3),
        ]
        for i, c in enumerate(cases):
            tape = sv.arrivals(c.base)
            out = self._parity(c, tape)
            self.assertEqual(out["generated"], len(tape))
            self.assertEqual(out["remaining"] + out["network_out_S"] + out["network_out_L"], out["generated"])
            if rne_kernels.available():
                self.assertIsNotNone(rne_kernels.dual_lane_run(c, tape), "case %d not on the kernel" % i)

    def test_checkpoint_resume_and_trace_agree_with_kernel_run(self):
        base = sv.Config(seed=13, duration_s=480, pocket_length_m=28.)
        c = dl.DualConfig(base=base, through_B_share=.5, receiver_mode="cells", receiver_slots=4)
        stream = sv.arrivals(base)
        kres = self._parity(c, stream)
        cp = dl.run(c, stream, checkpoint_at=84)
        self.assertEqual(dl.run(c, stream, resume_from=cp), kres)
        traced = dl.run(c, stream, trace=True)
        self.assertEqual({k: v for k, v in traced.items() if k not in (
            "frames", "service_events", "access_events", "lane_change_events")}, kres)
        self.assertEqual(len(traced["frames"]), 480)

    @unittest.skipUnless(rne_kernels.available(), "rne-kernels library not built")
    def test_events_none_uses_python_arrivals(self):
        c = dl.DualConfig(base=sv.Config(seed=14, duration_s=480), receiver_mode="cells", receiver_slots=4)
        a, b = _both(lambda: dl.run(c))
        self.assertEqual(a, b)
        self.assertIsNotNone(rne_kernels.dual_lane_run(c, sv.arrivals(c.base)))


if __name__ == "__main__":
    unittest.main()
