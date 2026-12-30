"""ctypes bridge to the std-only Rust hot-path kernels in ``crates/rne-kernels/``.

The kernels are bit-exact stand-ins for two pure-Python simulation loops of the T2
workbench:

* ``ctm_simulate`` / ``ctm_free_flow_profile`` — the shared-lane CTM junction
  (``research/t2/analysis/20261224/ctm/ctm.py``);
* ``dual_lane_run`` — the dual-lane cellular engine (``research/t2/dual_lane_v11.py``).

Every call returns ``None`` when the compiled library is absent, when ``RNE_KERNELS=0``
is set, when the call shape is outside the kernel's coverage, or when the kernel reports
an input/invariant failure — the caller then runs the original Python code unchanged.

The library is looked up in ``RNE_KERNELS_LIB`` (explicit file path) and then in
``crates/rne-kernels/target/{release,debug}/`` next to this repository.
"""
import ctypes
import os
from array import array
from ctypes import POINTER, Structure, c_double, c_int, c_int64

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))

_FORCE_OFF = os.environ.get("RNE_KERNELS", "").strip() == "0"
_lib = None
_tried = False
_load_error = None


class _CLinkSpec(Structure):
    _fields_ = [("cells", c_int), ("green", c_int), ("offset", c_int), ("cycle", c_int)]


class _CJunction(Structure):
    _fields_ = [("s", _CLinkSpec), ("t", _CLinkSpec), ("b", _CLinkSpec),
                ("approach_cells", c_int), ("pocket", c_int), ("shared_stopline", c_int)]


class _CSimParams(Structure):
    _fields_ = [("policy", c_int), ("param", c_int), ("lost", c_int), ("test", c_int),
                ("lost_mode", c_int), ("horizon", c_int), ("grid_phase", c_int),
                ("variant", c_int), ("dests_len", c_int)]


class _DualParams(Structure):
    _fields_ = [
        ("duration_s", c_int), ("cycle_s", c_int), ("left_green_s", c_int),
        ("through_green_s", c_int), ("clearance_s", c_int), ("phase_order", c_int),
        ("approach_length_m", c_double), ("pocket_length_m", c_double), ("cell_m", c_double),
        ("departure_headway_s", c_int), ("signal_offset_s", c_int), ("entry_headway_s", c_int),
        ("seed", c_int64), ("through_b_share", c_double), ("allow_lane_changes", c_int),
        ("change_zone_m", c_double), ("downstream_conflict_gap_s", c_int),
        ("receiver_slots", c_int), ("receiver_headway_s", c_int), ("receiver_mode", c_int),
        ("downstream_cycle_s", c_int), ("downstream_green_s", c_int),
        ("downstream_offset_s", c_int), ("lane_change_target_gap_cells", c_int),
        ("lane_change_gap_confirmation_s", c_int), ("receiver_split", c_int),
        ("receiver_split_left_free", c_int),
    ]


class _DualOut(Structure):
    _fields_ = [
        ("admitted", c_int64), ("exit_s", c_int64), ("exit_l", c_int64),
        ("network_out_s", c_int64), ("network_out_l", c_int64), ("receiver_final", c_int64),
        ("max_receiver", c_int64), ("receiver_full_denied_s", c_int64),
        ("receiver_denied_seconds", c_int64), ("outside_vehicle_seconds", c_int64),
        ("upstream_vehicle_seconds", c_int64), ("receiver_vehicle_seconds", c_int64),
        ("outside_final", c_int64), ("pocket_final", c_int64), ("lane_final_a", c_int64),
        ("lane_final_b", c_int64), ("pocket_block_seconds", c_int64), ("changes_a_to_b", c_int64),
        ("lane_change_target_gap_denials", c_int64),
        ("lane_change_gap_confirmation_wait_s", c_int64),
        ("common_exit_denied_s", c_int64), ("time_s_s", c_int64), ("time_l_s", c_int64),
        ("n_cycles", c_int),
    ]


def _candidates():
    env = os.environ.get("RNE_KERNELS_LIB")
    if env:
        yield env
    names = ("librne_kernels.so", "librne_kernels.dylib", "rne_kernels.dll")
    base = os.path.join(_ROOT, "crates", "rne-kernels", "target")
    for prof in ("release", "debug"):
        for n in names:
            yield os.path.join(base, prof, n)


def _configure(lib):
    lib.rne_struct_sizes.argtypes = [POINTER(c_int)]
    lib.rne_struct_sizes.restype = c_int
    lib.rne_ctm_simulate.argtypes = [POINTER(_CJunction), POINTER(_CSimParams), ctypes.c_void_p,
                                     ctypes.c_void_p, ctypes.c_void_p, POINTER(c_double)]
    lib.rne_ctm_simulate.restype = c_int
    lib.rne_ctm_free_flow_profile.argtypes = [POINTER(_CJunction), c_int, c_int, POINTER(c_double)]
    lib.rne_ctm_free_flow_profile.restype = c_int
    lib.rne_dual_lane_run.argtypes = [POINTER(_DualParams), ctypes.c_void_p, ctypes.c_void_p, c_int,
                                      ctypes.c_void_p, c_int, ctypes.c_void_p, c_int,
                                      POINTER(_DualOut), ctypes.c_void_p, c_int]
    lib.rne_dual_lane_run.restype = c_int
    lib.rne_round9.argtypes = [c_double]
    lib.rne_round9.restype = c_double
    sizes = (c_int * 4)()
    lib.rne_struct_sizes(sizes)
    want = (ctypes.sizeof(_CJunction), ctypes.sizeof(_CSimParams),
            ctypes.sizeof(_DualParams), ctypes.sizeof(_DualOut))
    if tuple(sizes) != want:
        raise OSError("rne-kernels ABI size mismatch: %r != %r" % (tuple(sizes), want))


def _get():
    global _lib, _tried, _load_error
    if _FORCE_OFF:
        return None
    if _tried:
        return _lib
    _tried = True
    for path in _candidates():
        if not os.path.exists(path):
            continue
        try:
            lib = ctypes.CDLL(path)
            _configure(lib)
        except (OSError, AttributeError) as exc:  # wrong build / wrong arch
            _load_error = str(exc)
            continue
        _lib = lib
        break
    return _lib


def available():
    """True when the compiled kernel library is loaded and enabled."""
    return _get() is not None


def set_enabled(flag):
    """Testing hook: temporarily disable (False) or re-enable (True) the kernels."""
    global _FORCE_OFF
    _FORCE_OFF = not flag


def _i32(x):
    x = int(x)
    if not (-2 ** 31 <= x < 2 ** 31):
        raise OverflowError(x)
    return x


def _junction(j):
    specs = []
    for spec in (j.s_link, j.t_link, j.b_link):
        if getattr(spec, "windows", ()):
            return None
        specs.append(_CLinkSpec(_i32(spec.cells), _i32(spec.green), _i32(spec.offset), _i32(spec.cycle)))
    return _CJunction(specs[0], specs[1], specs[2], _i32(j.approach_cells), _i32(j.pocket),
                      1 if j.shared_stopline else 0)


_CTM_POLICY = {"linear": 0, "queue_only": 1, "g0": 2, "g0.5": 3, "g1": 4, "g1.5": 5, "gd": 6, "gd0": 7}
_CTM_TEST = {"entry": 0, "not_full": 1}
_CTM_LOST = {"both": 0, "into_A": 1, "into_B": 2, "none": 3}
_CTM_KEYS = ("wait", "upstream", "blocked_s", "behind_s", "lost_green", "green_s", "switches",
             "green_A", "green_B", "switchins_A", "futile_A", "switchins_A_Sred",
             "disagree", "decisions", "s_full_s", "held", "switchins_A_Sred_Bq",
             "sred_decisions", "sred_oracle_mismatch", "dis_shadow_oracle", "left", "crossed")


def ctm_simulate(j, policy, param, arrivals, dests, *, lost, test, horizon, trace, lost_mode,
                 grid_phase, shadow, hold, oracle, variant=0):
    """Kernel stand-in for ctm.simulate(); returns the 22-key out dict or None."""
    lib = _get()
    if lib is None:
        return None
    if trace is not None or shadow is not None or hold or oracle:
        return None
    code = _CTM_POLICY.get(policy)
    if code is None or type(param) is not int or param <= 0:
        return None
    tcode = _CTM_TEST.get(test)
    lcode = _CTM_LOST.get(lost_mode)
    if tcode is None or lcode is None:
        return None
    if type(lost) is not int or type(grid_phase) is not int or type(horizon) is not int or horizon < 0:
        return None
    if variant not in (0, 1, 2) or (variant and code not in (6, 7)):
        return None
    try:
        junc = _junction(j)
        if junc is None:
            return None
        h = horizon
        if len(arrivals) < h:
            return None
        aa = bytes(1 if arrivals[t][0] else 0 for t in range(h))
        bb = bytes(1 if arrivals[t][1] else 0 for t in range(h))
        dd = bytes(dests)
        params = _CSimParams(code, param, lost, tcode, lcode, h, _i32(grid_phase), variant, len(dd))
    except (TypeError, ValueError, OverflowError, IndexError, AttributeError):
        return None
    out = (c_double * 22)()
    rc = lib.rne_ctm_simulate(ctypes.byref(junc), ctypes.byref(params), aa, bb, dd, out)
    if rc != 0:
        return None
    return dict(zip(_CTM_KEYS, out))


def ctm_free_flow_profile(j, k, horizon=200):
    """Kernel stand-in for ctm.free_flow_profile(); returns a list of floats or None."""
    lib = _get()
    if lib is None or type(k) is not int or type(horizon) is not int or horizon < 0 or k not in (0, 1, 2):
        return None
    try:
        junc = _junction(j)
    except (TypeError, ValueError, OverflowError, AttributeError):
        return None
    if junc is None:
        return None
    out = (c_double * horizon)()
    rc = lib.rne_ctm_free_flow_profile(ctypes.byref(junc), k, horizon, out)
    if rc != 0:
        return None
    return list(out)


def dual_lane_run(c, events, trace=False, checkpoint_at=None, resume_from=None, phase_overrides=()):
    """Kernel stand-in for dual_lane_v11.run(); returns raw output fields or None."""
    lib = _get()
    if lib is None:
        return None
    if trace or checkpoint_at is not None or resume_from is not None or phase_overrides:
        return None
    base = c.base
    try:
        ne = len(events)
        t_arr = array("i", [ev[0] for ev in events])
        r_arr = array("B", [1 if ev[1] == "L" else 0 for ev in events])
        windows = c.lane_change_windows
        w_arr = array("i", [x for pair in windows for x in pair]) if windows else None
        closures = c.receiver_closures
        cl_arr = array("i", [x for pair in closures for x in pair]) if closures else None
        params = _DualParams(
            _i32(base.duration_s), _i32(base.cycle_s), _i32(base.left_green_s),
            _i32(base.through_green_s), _i32(base.clearance_s),
            0 if base.phase_order == "leading" else 1,
            float(base.approach_length_m), float(base.pocket_length_m), float(base.cell_m),
            _i32(base.departure_headway_s), _i32(base.signal_offset_s), _i32(base.entry_headway_s),
            _i32(base.seed), float(c.through_B_share), 1 if c.allow_lane_changes else 0,
            float(c.change_zone_m), _i32(c.downstream_conflict_gap_s),
            _i32(c.receiver_slots), _i32(c.receiver_headway_s),
            1 if c.receiver_mode == "cells" else 0,
            _i32(c.downstream_cycle_s), _i32(c.downstream_green_s), _i32(c.downstream_offset_s),
            _i32(c.lane_change_target_gap_cells), _i32(c.lane_change_gap_confirmation_s),
            1 if c.receiver_split else 0, 1 if c.receiver_split_left_free else 0,
        )
        dur, cyc = int(base.duration_s), int(base.cycle_s)
        cap = dur // cyc + (0 if dur % cyc == 0 else 1)
        cyc_buf = (c_int64 * (cap * 10))()
    except (TypeError, ValueError, OverflowError, AttributeError):
        return None
    out = _DualOut()
    def _addr(buf):
        if buf is None or len(buf) == 0:
            return None
        return ctypes.c_void_p(buf.buffer_info()[0])
    rc = lib.rne_dual_lane_run(
        ctypes.byref(params),
        _addr(t_arr), _addr(r_arr), ne,
        _addr(w_arr), len(windows) if windows else 0,
        _addr(cl_arr), len(closures) if closures else 0,
        ctypes.byref(out), ctypes.cast(cyc_buf, ctypes.c_void_p), cap)
    if rc != 0 or out.n_cycles != cap:
        return None
    cycles = []
    for i in range(cap):
        b = i * 10
        cycles.append({"end_s": int(cyc_buf[b]), "exit_S": int(cyc_buf[b + 1]),
                       "exit_L": int(cyc_buf[b + 2]), "A": int(cyc_buf[b + 3]),
                       "B": int(cyc_buf[b + 4]), "pocket": int(cyc_buf[b + 5]),
                       "outside": int(cyc_buf[b + 6]), "receiver": int(cyc_buf[b + 7]),
                       "network_out_S": int(cyc_buf[b + 8]), "network_out_L": int(cyc_buf[b + 9])})
    return {
        "admitted": int(out.admitted), "exit_S": int(out.exit_s), "exit_L": int(out.exit_l),
        "network_out_S": int(out.network_out_s), "network_out_L": int(out.network_out_l),
        "receiver_final": int(out.receiver_final), "max_receiver": int(out.max_receiver),
        "receiver_full_denied_s": int(out.receiver_full_denied_s),
        "receiver_denied_seconds": int(out.receiver_denied_seconds),
        "outside_vehicle_seconds": int(out.outside_vehicle_seconds),
        "upstream_vehicle_seconds": int(out.upstream_vehicle_seconds),
        "receiver_vehicle_seconds": int(out.receiver_vehicle_seconds),
        "outside": int(out.outside_final), "A": int(out.lane_final_a), "B": int(out.lane_final_b),
        "pocket": int(out.pocket_final),
        "pocket_block_seconds": int(out.pocket_block_seconds),
        "changes_A_to_B": int(out.changes_a_to_b),
        "lane_change_target_gap_denials": int(out.lane_change_target_gap_denials),
        "lane_change_gap_confirmation_wait_s": int(out.lane_change_gap_confirmation_wait_s),
        "common_exit_denied_s": int(out.common_exit_denied_s),
        "time_S_s": int(out.time_s_s), "time_L_s": int(out.time_l_s),
        "cycles": cycles,
    }
