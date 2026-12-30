"""Cell transmission model (CTM) for the T2 junction, with a FIFO diverge on the shared lane.

Model (Daganzo 1994, 1995, discrete form; written by Claude from the standard equations, not checked
against the papers line by line):

* Every cell holds at most N = 1 vehicle (jam density), flow capacity Q = 0.5 veh/s (2 s headway),
  free-flow speed v = 1 cell/s and backward wave speed w = 1 cell/s. The fundamental diagram is the
  triangle q = min(k, Q, 1 - k) in cell units, so v = w and both CFL numbers equal 1.
* Sending S_i = min(Q, n_i), receiving R_i = min(Q, N - n_i), flow y = min(S_i, R_{i+1}). All flows in a
  step are computed from the state at the start of the step.
* Approach A is one shared lane carrying vehicles for S and for T. Vehicle order is kept exactly
  (ordered parcels, no mixing inside a cell). At a diverge, parcels leave from the front in order and
  the release stops at the first parcel whose link has no receiving room left: the front vehicle holds
  everyone behind it. Daganzo's proportional rule Y = min(S, R_k / beta_k) is the same constraint
  applied to the composition of the step's batch; `daganzo_fifo` implements it for the tests.
* Optional turn pocket: the last `pocket` cells of A are two parallel lanes (one for S, one for T).
  Then the FIFO diverge sits at the pocket entrance, and the stopline serves both lanes, each at Q.
  pocket = 0 is a single shared lane up to the stopline.
* Vehicles that cannot enter the first approach cell wait in an outside queue (vertical, FIFO).
* Downstream links S, T, B end at their own periodic signal; exit flow min(Q, n_last) on green.

Blocked green ("못 가는 녹색") is a green, ready second in which the green approach has vehicles in a
stopline cell and moves nothing across the stopline because the receiving room it needs is zero.
"""
import copy
from bisect import bisect_right
from collections import deque
from dataclasses import dataclass
from itertools import product
try:
    import rne_kernels  # std-only Rust hot-path kernel bridge (research/t2/rne_kernels.py)
except ImportError:  # imported straight from an experiment directory
    import os as _os, sys as _sys
    _t2 = _os.path.abspath(_os.path.join(_os.path.dirname(__file__), "..", "..", ".."))
    if _t2 not in _sys.path:
        _sys.path.insert(0, _t2)
    import rne_kernels

Q, N, EPS = 0.5, 1.0, 1e-9
S, T, B = 0, 1, 2  # destination link indices (= commodities)


def receiving(n):
    return max(0.0, min(Q, N - n))


def sending(n):
    return min(Q, n)


def daganzo_fifo(send, shares, rooms):
    """Daganzo (1995) FIFO diverge for one step. shares: {k: beta_k}, rooms: {k: R_k}. Returns {k: y_k}."""
    y = send
    for k, b in shares.items():
        if b > EPS:
            y = min(y, rooms[k] / b)
    return {k: b * y for k, b in shares.items()}


@dataclass(frozen=True)
class LinkSpec:
    cells: int
    green: int = 60  # downstream green seconds per cycle
    offset: int = 0
    cycle: int = 60
    # Optional explicit schedule ((start, green_end, end), ...), sorted and contiguous from 0; when given it
    # replaces the periodic signal (green on start <= t < green_end). Added for 20261225/timing/PLAN.md.
    windows: tuple = ()

    def is_green(self, t):
        if self.windows:
            i = bisect_right(self.windows, (t, float("inf"), float("inf"))) - 1
            start, green_end, end = self.windows[i]
            assert start <= t < end, "schedule does not cover t"
            return t < green_end
        return (t + self.offset) % self.cycle < self.green


class Link:
    """Single-commodity chain of cells with an optional signal at its downstream end."""

    def __init__(self, spec):
        self.spec = spec
        self.n = [0.0] * spec.cells
        self.left = 0.0  # vehicles that exited
        self.entered = 0.0

    def room(self):
        return receiving(self.n[0])

    def occupancy(self):
        return sum(self.n)

    def full(self):
        return self.occupancy() >= self.spec.cells - EPS

    def step(self, t, exit_open=None):
        """Internal moves and exit; entry is added separately with `add` (synchronous update)."""
        n, last = self.n, len(self.n) - 1
        green = self.spec.is_green(t) if exit_open is None else exit_open
        out = sending(n[last]) if green else 0.0
        flows = [min(sending(n[i]), receiving(n[i + 1])) for i in range(last)]
        n[last] -= out
        for i, y in enumerate(flows):
            n[i] -= y
            n[i + 1] += y
        self.left += out
        return out

    def add(self, x):
        self.n[0] += x
        self.entered += x


def take_fifo(dq, budget, rooms=None):
    """Remove up to `budget` from the front of an ordered parcel deque.

    rooms: {k: remaining receiving room}, consumed in place; None means no destination constraint.
    Stops at the first parcel that cannot go on (FIFO). Returns a list of (amount, k) in order.
    """
    out = []
    while budget > EPS and dq:
        amt, k = dq[0]
        x = min(amt, budget)
        if rooms is not None:
            x = min(x, rooms[k])
        if x <= EPS:
            break
        if amt - x <= EPS:  # whole parcel leaves (absorb rounding dust)
            x = amt
            dq.popleft()
        else:
            dq[0] = (amt - x, k)
        budget -= x
        if rooms is not None:
            rooms[k] -= x
        if out and out[-1][1] == k:
            out[-1] = (out[-1][0] + x, k)
        else:
            out.append((x, k))
        if dq and x < amt:  # stopped inside a parcel: budget or room exhausted
            break
    return out


def push(dq, parcels):
    for x, k in parcels:
        if dq and dq[-1][1] == k:
            dq[-1] = (dq[-1][0] + x, k)
        else:
            dq.append((x, k))


def total(dq):
    return sum(x for x, _ in dq)


class SharedApproach:
    """Approach A: shared FIFO cells, optional two-lane pocket, outside queue."""

    def __init__(self, cells, pocket, shared_stopline=False):
        self.shared_stopline = shared_stopline
        if not 0 <= pocket <= cells:
            raise ValueError("pocket must be between 0 and the approach length")
        self.shared = [deque() for _ in range(cells - pocket)]
        self.tot = [0.0] * (cells - pocket)
        self.pocket = {S: Link(LinkSpec(pocket)), T: Link(LinkSpec(pocket))} if pocket else None
        self.outside = deque()

    def arrive(self, k, x=1.0):
        push(self.outside, [(x, k)])

    def amount(self):
        return sum(self.tot) + total(self.outside) + (sum(p.occupancy() for p in self.pocket.values())
                                                      if self.pocket else 0.0)

    def order(self):
        """Parcels from the stopline backwards: pocket lanes, shared cells, outside queue."""
        if self.pocket:
            for k, lane in self.pocket.items():
                for x in reversed(lane.n):
                    if x > EPS:
                        yield x, k
        for dq in reversed(self.shared):
            yield from dq
        yield from self.outside

    def fronts(self):
        """Destinations of the vehicles at the head of each lane."""
        if self.pocket:
            heads = [k for k, lane in self.pocket.items() if lane.occupancy() > EPS]
            if heads:
                return heads
        for x, k in self.order():
            if x > EPS:
                return [k]
        return []

    def stopline_demand(self):
        """Per lane at the stopline: (lane key, sending)."""
        if self.pocket:
            return [(k, sending(lane.n[-1])) for k, lane in self.pocket.items()]
        if not self.shared:
            return [("shared", min(Q, total(self.outside)))]
        return [("shared", sending(self.tot[-1]))]

    def step(self, green, rooms):
        """One synchronous step. rooms: {k: receiving room of link k} (consumed).
        Returns (moved {k: amount}, blocked = 1 if lanes had demand and nothing crossed, lanes with demand)."""
        moved = {S: 0.0, T: 0.0}
        blocked, demand = 0, 0
        m = len(self.shared)
        rec = [receiving(x) for x in self.tot]
        # stopline
        if self.pocket:
            prec = {k: lane.room() for k, lane in self.pocket.items()}
            ys = {}
            for k, lane in self.pocket.items():
                d = sending(lane.n[-1])
                ys[k] = min(d, rooms[k]) if green else 0.0
                demand += int(green and d > EPS)
            if self.shared_stopline and sum(ys.values()) > Q:
                scale = Q / sum(ys.values())
                ys = {k: y * scale for k, y in ys.items()}
            if demand and sum(ys.values()) <= EPS:
                blocked = 1
            for k, lane in self.pocket.items():
                y = ys[k]
                rooms[k] -= y
                moved[k] += y
                lane.step(0, exit_open=False)  # internal moves only
                lane.n[-1] -= y
                lane.left += y
            # diverge at the pocket entrance, FIFO
            if m:
                out = take_fifo(self.shared[-1], sending(self.tot[-1]), prec)
            else:
                out = take_fifo(self.outside, Q, prec)
            for x, k in out:
                self.pocket[k].add(x)
            if m:
                self.tot[-1] -= sum(x for x, _ in out)
        elif m:
            d = sending(self.tot[-1])
            out = take_fifo(self.shared[-1], d, rooms) if green else []
            y = sum(x for x, _ in out)
            if green and d > EPS:
                demand += 1
                if y <= EPS:
                    blocked += 1
            for x, k in out:
                moved[k] += x
            self.tot[-1] -= y
        # shared internal moves, downstream first so nothing moves twice
        for i in range(m - 2, -1, -1):
            out = take_fifo(self.shared[i], min(sending(self.tot[i]), rec[i + 1]))
            y = sum(x for x, _ in out)
            self.tot[i] -= y
            self.tot[i + 1] += y
            push(self.shared[i + 1], out)
        if m:
            out = take_fifo(self.outside, rec[0])
            self.tot[0] += sum(x for x, _ in out)
            push(self.shared[0], out)
        return moved, blocked, demand


class SimpleApproach:
    """Approach B: one commodity, cells and outside queue."""

    def __init__(self, cells, k=B):
        self.link = Link(LinkSpec(cells))
        self.outside = 0.0
        self.k = k

    def arrive(self, x=1.0):
        self.outside += x

    def amount(self):
        return self.link.occupancy() + self.outside

    def order(self):
        for x in reversed(self.link.n):
            if x > EPS:
                yield x, self.k
        if self.outside > EPS:
            yield self.outside, self.k

    def fronts(self):
        return [self.k] if self.amount() > EPS else []

    def stopline_demand(self):
        return [("lane", sending(self.link.n[-1]))]

    def step(self, green, rooms):
        n = self.link.n
        d = sending(n[-1])
        y = min(d, rooms[self.k]) if green else 0.0
        blocked = int(green and d > EPS and y <= EPS)
        rooms[self.k] -= y
        r0 = self.link.room()
        self.link.step(0, exit_open=False)
        n[-1] -= y
        self.link.left += y
        x = min(self.outside, r0)
        self.outside -= x
        self.link.add(x)
        return {self.k: y}, blocked, int(green and d > EPS)


# ---------------------------------------------------------------- controller (rules of ../shared_lane)
CU = 20
RULES = ("linear", "queue_only", "g0", "g0.5", "g1", "g1.5")


def counts(approach):
    """Amount bound for each link among the first CU vehicles of the approach."""
    c, left = {}, float(CU)
    for x, k in approach.order():
        x = min(x, left)
        c[k] = c.get(k, 0.0) + x
        left -= x
        if left <= EPS:
            break
    return c


def weight(rule, approach, links):
    if approach.amount() <= EPS:
        return 0.0
    if rule == "queue_only":
        return min(approach.amount(), CU)
    g = 0.0 if rule == "linear" else float(rule[1:])
    w = 0.0
    for k, q in counts(approach).items():
        w += max(q - (CU / links[k].spec.cells) ** g * links[k].occupancy(), 0.0)
    return w


def can_send(approach, links, test):
    """'not_full': a lane head's link is not full (the test of all earlier T2 runs).
    'entry': a lane head's link has receiving room in its first cell now."""
    for k in approach.fronts():
        ok = not links[k].full() if test == "not_full" else links[k].room() > EPS
        if ok:
            return True
    return False


def choose(rule, approaches, links, current, test):
    def key(a):
        return (round(weight(rule, approaches[a], links), 9), can_send(approaches[a], links, test), a == current)

    pick = max((0, 1), key=key)
    if rule != "linear" and not can_send(approaches[pick], links, test) and can_send(approaches[1 - pick], links, test):
        return 1 - pick
    return pick


# ---------------------------------------------------------------- simulation
@dataclass(frozen=True)
class Junction:
    s_link: LinkSpec
    t_link: LinkSpec = LinkSpec(20)
    b_link: LinkSpec = LinkSpec(20)
    approach_cells: int = CU
    pocket: int = 0
    shared_stopline: bool = False  # pocket lanes share one stopline capacity Q


def scenario(name, short, approach_cells=CU, pocket=0, shared_stopline=False):
    """Same downstream links as ../blocked_green/ablation.links_for."""
    b = LinkSpec(short, 20, 30) if name == "two_block" else LinkSpec(20)
    return Junction(LinkSpec(short, 20, 0), LinkSpec(20), b, approach_cells, pocket, shared_stopline)


def free_flow_profile(j, k, horizon=200):
    """Vehicle-seconds profile of one vehicle bound for k in an empty junction with every signal green."""
    prof = rne_kernels.ctm_free_flow_profile(j, k, horizon)
    if prof is not None:
        return prof
    links = {S: Link(j.s_link), T: Link(j.t_link), B: Link(j.b_link)}
    a = SharedApproach(j.approach_cells, j.pocket, j.shared_stopline) if k != B else SimpleApproach(j.approach_cells)
    a.arrive(k) if k != B else a.arrive()
    prof = []
    for t in range(horizon):
        rooms = {kk: L.room() for kk, L in links.items()}
        for L in links.values():
            L.step(t, exit_open=True)
        moved, _, _ = a.step(True, rooms)
        for kk, x in moved.items():
            links[kk].add(x)
        prof.append(a.amount() + sum(L.occupancy() for L in links.values()))
    return prof


def oracle_pick(app, links, phase, t, slot, ready_at, lost_for, rooms, test="entry"):
    """One-slot oracle of 20261225/timing/SLOT_PLAN.md. At a decision point at second t (links already
    stepped for t, arrivals of t added, `rooms` = start-of-step rooms of t), copy the state and run the
    slot [t, t + slot) forward once with each pick, with no new arrivals: keeping the current phase keeps
    any lost time still running (ready_at), a switch charges lost_for(pick). Signals follow their schedule.
    The pick whose stopline crossings over the slot are larger wins; ties go to the current phase. Then the
    same skip as `choose`: if the pick cannot send now and the other can, take the other. The live state
    is not touched. Returns (pick, crossings by pick)."""
    got = {}
    for a in (0, 1):
        ap, lk = copy.deepcopy(app), copy.deepcopy(links)
        ready = ready_at if a == phase else t + lost_for(a)
        crossed = 0.0
        for s in range(t, t + slot):
            if s > t:
                rooms_s = {k: L.room() for k, L in lk.items()}
                for L in lk.values():
                    L.step(s)
            else:
                rooms_s = dict(rooms)  # approach steps use up rooms in place; the live run keeps its own
            green = s >= ready
            for a_i, x in enumerate(ap):
                moved, _, _ = x.step(green and a_i == a, rooms_s)
                for k, y in moved.items():
                    lk[k].add(y)
                crossed += sum(moved.values())
        got[a] = crossed
    other = 1 - phase
    pick = other if got[other] > got[phase] + EPS else phase
    if not can_send(app[pick], links, test) and can_send(app[1 - pick], links, test):
        pick = 1 - pick
    return pick, got


def count_pick(app, links, phase, t, slot, ready_at, lost_for, test="entry", plan=True):
    """Count look-ahead gd (plan=True) or gd0 (plan=False) of 20261226/lookahead/PLAN.md. Estimates each
    pick's crossings over [t, t + slot) from counts, without a copy of the model: usable green u (switch:
    slot - lost; keep: what is left after lost time still running), room on each link k = free cells +
    Q * green seconds of k's exit in the slot (gd: from the signal plan; gd0: slot if green now, else 0),
    then the pick's vehicles in queue order within budget Q * u, stopping at the first that does not fit
    (FIFO). Travel time and arrivals are ignored. Larger estimate wins, ties keep the phase, then the skip of
    `choose`. Returns (pick, estimates)."""
    est = {}
    for a in (0, 1):
        start = max(ready_at, t) if a == phase else t + lost_for(a)
        budget = Q * max(0, t + slot - start)
        room = {}
        for k, L in links.items():
            if plan:
                g = sum(1 for s in range(t, t + slot) if L.spec.is_green(s))
            else:
                g = slot if L.spec.is_green(t) else 0
            room[k] = L.spec.cells * N - L.occupancy() + Q * g
        taken = 0.0
        for x, k in app[a].order():
            if budget <= EPS:
                break
            y = max(0.0, min(x, budget, room[k]))
            taken += y
            budget -= y
            room[k] -= y
            if y < x - EPS:
                break
        est[a] = taken
    other = 1 - phase
    pick = other if est[other] > est[phase] + EPS else phase
    if not can_send(app[pick], links, test) and can_send(app[1 - pick], links, test):
        pick = 1 - pick
    return pick, est


_ORIGINAL_COUNT_PICK = count_pick


def simulate(policy, param, j, arrivals, dests, lost=0, test="entry", horizon=1800, trace=None, lost_mode="both",
             grid_phase=0, shadow=None, hold=False, oracle=False):
    """policy in RULES with param = slot seconds, or 'fixed' with param = (green_A, green_B).

    test: the "can send" test used by the skip and the tie-break. Fixed default from 2026-12-24 on:
    'entry' (the head vehicle's link has receiving room R > 0 in its first cell now). 'not_full' is
    the test of the earlier T2 runs and is kept only for comparison.
    lost_mode: 'both' (lost time on every switch), 'into_A' or 'into_B' (only on switches into that
    approach), 'none' (no lost time). Used by MECH_PLAN.md; 'both' is the earlier behaviour.
    grid_phase: rule decisions at every t > 0 with (t - grid_phase) divisible by the slot; 0 is the earlier
    behaviour. Used by 20261225/timing/PLAN.md.
    shadow: another rule evaluated at every decision point on the same state without acting on it;
    out["disagree"] counts decision points where it would choose differently, out["decisions"] all
    decision points (both 0 when shadow is None). out["s_full_s"] counts seconds the S link is full at
    the end of the step. Used by 20261225/timing/REDMECH_PLAN.md; neither changes the run.
    hold: refuse a switch from B into A at a decision point while the S link's downstream signal is red
    and approach B has vehicles (out["held"] counts refusals). out["switchins_A_Sred_Bq"] counts switch-ins
    to A made while S is red and B has vehicles. Used by 20261225/timing/HOLD_PLAN.md; False is the
    earlier behaviour.
    oracle: evaluate the one-slot oracle (`oracle_pick`) at every decision point without acting on it.
    out["sred_decisions"] counts decision points while S is red, out["sred_oracle_mismatch"] those where
    the rule's pick differs from the oracle's; out["dis_shadow_oracle"] counts decision points where the
    shadow rule disagrees with the rule and agrees with the oracle. policy "oracle" (g-star of SLOT_PLAN.md)
    acts on the oracle's pick. Both used by 20261225/timing/SLOT_PLAN.md; False is the earlier behaviour.
    policy "gd" / "gd0" act on `count_pick` with or without the signal plan (20261226/lookahead/PLAN.md).

    arrivals[t] = (bool A, bool B); dests[i] = destination link (S or T) of the i-th A arrival.
    """
    _variant = 0 if count_pick is _ORIGINAL_COUNT_PICK else getattr(count_pick, "rne_kernel_variant", -1)
    _kout = rne_kernels.ctm_simulate(j, policy, param, arrivals, dests, lost=lost, test=test,
                                     horizon=horizon, trace=trace, lost_mode=lost_mode,
                                     grid_phase=grid_phase, shadow=shadow, hold=hold,
                                     oracle=oracle, variant=_variant)
    if _kout is not None:
        return _kout
    links = {S: Link(j.s_link), T: Link(j.t_link), B: Link(j.b_link)}
    app = [SharedApproach(j.approach_cells, j.pocket, j.shared_stopline), SimpleApproach(j.approach_cells)]
    out = dict.fromkeys(("wait", "upstream", "blocked_s", "behind_s", "lost_green", "green_s", "switches",
                         "green_A", "green_B", "switchins_A", "futile_A", "switchins_A_Sred",
                         "disagree", "decisions", "s_full_s", "held", "switchins_A_Sred_Bq",
                         "sred_decisions", "sred_oracle_mismatch", "dis_shadow_oracle"), 0.0)
    pending, crossed_a = False, 0.0

    def lost_for(new):
        if lost_mode == "both":
            return lost
        if lost_mode == "none":
            return 0
        return lost if (new == 0) == (lost_mode == "into_A") else 0

    def decision_point():
        nonlocal pending
        if pending:
            out["futile_A"] += int(crossed_a <= EPS)
            pending = False

    def switched(new, t):
        nonlocal pending, crossed_a
        out["switches"] += 1
        if new == 0:
            out["switchins_A"] += 1
            out["switchins_A_Sred"] += int(not j.s_link.is_green(t))
            pending, crossed_a = True, 0.0
    arrived, n_a = [0, 0], 0
    phase, ready_at, switch_at = 0, 0, 0
    for t in range(horizon):
        rooms = {k: L.room() for k, L in links.items()}  # start-of-step state (synchronous update)
        start_rooms = dict(rooms)
        for L in links.values():
            L.step(t)
        if arrivals[t][0]:
            app[0].arrive(dests[n_a])
            n_a += 1
            arrived[0] += 1
        if arrivals[t][1]:
            app[1].arrive()
            arrived[1] += 1
        if policy == "fixed":
            if t == 0:
                switch_at = param[0]
            elif t == switch_at:
                decision_point()
                phase = 1 - phase
                ready_at = t + lost_for(phase)
                switch_at = t + param[phase]
                switched(phase, t)
        elif t and (t - grid_phase) % param == 0:
            decision_point()
            orc = None
            if oracle or policy == "oracle":
                orc, _ = oracle_pick(app, links, phase, t, param, ready_at, lost_for, rooms, test)
            if policy in ("gd", "gd0"):
                new, _ = count_pick(app, links, phase, t, param, ready_at, lost_for, test, plan=policy == "gd")
            else:
                new = orc if policy == "oracle" else choose(policy, app, links, phase, test)
            if shadow is not None:
                out["decisions"] += 1
                sh = choose(shadow, app, links, phase, test)
                out["disagree"] += int(sh != new)
                if orc is not None:
                    out["dis_shadow_oracle"] += int(sh != new and sh == orc)
            if orc is not None and not j.s_link.is_green(t):
                out["sred_decisions"] += 1
                out["sred_oracle_mismatch"] += int(new != orc)
            b_waiting = app[1].amount() > EPS
            if hold and new == 0 and phase == 1 and not j.s_link.is_green(t) and b_waiting:
                new = 1
                out["held"] += 1
            if new == 0 and phase == 1 and not j.s_link.is_green(t) and b_waiting:
                out["switchins_A_Sred_Bq"] += 1
            if new != phase:
                phase, ready_at = new, t + lost_for(new)
                switched(new, t)
        green = t >= ready_at
        cap_before = [sum(d for _, d in a.stopline_demand()) for a in app]
        for a_i, a in enumerate(app):
            g = green and a_i == phase
            moved, blocked, demand = a.step(g, rooms)
            for k, x in moved.items():
                links[k].add(x)
            if g:
                out["green_s"] += 1
                out["green_A" if a_i == 0 else "green_B"] += 1
                if a_i == 0:
                    crossed_a += sum(moved.values())
                if blocked:
                    out["blocked_s"] += 1
                    if a_i == 0 and not j.pocket:
                        heads = a.fronts()
                        if any(start_rooms[k] > EPS for k in counts(a) if k not in heads):
                            out["behind_s"] += 1
                if cap_before[a_i] > EPS:
                    out["lost_green"] += (cap_before[a_i] - sum(moved.values())) / Q
        up = app[0].amount() + app[1].amount()
        out["upstream"] += up
        out["wait"] += up + sum(L.occupancy() for L in links.values())
        out["s_full_s"] += int(links[S].full())
        if trace is not None:
            trace.append((t, phase, green, tuple(round(L.occupancy(), 6) for L in links.values()),
                          round(app[0].amount(), 6), round(app[1].amount(), 6)))
    decision_point()
    # conservation per approach and link
    a_in = arrived[0] - app[0].amount()
    assert abs(a_in - links[S].entered - links[T].entered) < 1e-6, "approach A conservation"
    assert abs(arrived[1] - app[1].amount() - links[B].entered) < 1e-6, "approach B conservation"
    for L in links.values():
        assert abs(L.entered - L.occupancy() - L.left) < 1e-6, "link conservation"
        assert all(-1e-9 <= x <= N + 1e-9 for x in L.n), "density bound"
    out["left"] = sum(L.left for L in links.values())
    out["crossed"] = sum(L.entered for L in links.values())
    return out


def delay(wait, j, arrivals, dests, horizon=1800, profiles=None):
    """Total wait minus the free-flow vehicle-seconds of the same arrivals (truncated at the horizon)."""
    profiles = profiles or {k: free_flow_profile(j, k) for k in (S, T, B)}
    cum = {k: [0.0] for k in profiles}
    for k, prof in profiles.items():
        for x in prof:
            cum[k].append(cum[k][-1] + x)
    ff, n_a = 0.0, 0
    for t, (a, b) in enumerate(arrivals):
        if a:
            c = cum[dests[n_a]]
            ff += c[min(horizon - t, len(c) - 1)]
            n_a += 1
        if b:
            ff += cum[B][min(horizon - t, len(cum[B]) - 1)]
    return wait - ff


def grid():
    return list(product((1.0, 0.75, 0.5), ("one_block", "two_block"), (5, 10), (400, 500, 600, 700), (0, 4)))
