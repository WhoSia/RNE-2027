//! Kernel for the dual-lane cellular engine (`research/t2/dual_lane_v11.py` with its
//! downstream receivers `receiving_cells_v15.ReceivingCells` / `split_receiver_v1`).
//!
//! Covers the untraced, non-checkpointed run (no `trace`, `checkpoint_at`, `resume_from`,
//! `phase_overrides`): plain fifo receiver, cellular receiver, split receivers and
//! lane-change windows.  The vehicle order, tick update sequence, `Counter` arithmetic and
//! the `random.Random(seed + 193)` lane draw (`rho`-compatible MT19937) are reproduced
//! exactly so every returned field is identical to the pure-Python run.

use std::collections::VecDeque;

use crate::mt::PyRandom;

#[derive(Clone, Copy)]
struct Veh {
    id: i32,
    route: u8, // 0 = "S" (through), 1 = "L" (left)
    t: i32,
}

#[derive(Default)]
struct Counts {
    admitted: i64,
    exit_s: i64,
    exit_l: i64,
    network_out_s: i64,
    network_out_l: i64,
    max_receiver: i64,
    receiver_full_denied_s: i64,
    receiver_denied_seconds: i64,
    outside_vehicle_seconds: i64,
    upstream_vehicle_seconds: i64,
    receiver_vehicle_seconds: i64,
    pocket_block_seconds: i64,
    changes_a_to_b: i64,
    lane_change_target_gap_denials: i64,
    lane_change_gap_confirmation_wait_s: i64,
    common_exit_denied_s: i64,
    time_s_s: i64,
    time_l_s: i64,
}

struct Recv {
    cells: usize,
    cycle: i32,
    green: i32,
    offset: i32,
    headway: i32,
    closures: Vec<(i32, i32)>,
    occ: Vec<Option<Veh>>,
    snap: Vec<bool>,
    last_exit: i32,
    max_occ: i64,
}

impl Recv {
    fn new(cells: usize, cycle: i32, green: i32, offset: i32, headway: i32, closures: &[(i32, i32)]) -> Self {
        Recv {
            cells,
            cycle,
            green,
            offset,
            headway,
            closures: closures.to_vec(),
            occ: vec![None; cells],
            snap: vec![false; cells],
            last_exit: -1_000_000_000,
            max_occ: 0,
        }
    }
    fn is_green(&self, t: i32) -> bool {
        for &(a, b) in &self.closures {
            if a <= t && t < b {
                return false;
            }
        }
        (t + self.offset) % self.cycle < self.green
    }
    fn audit(&mut self) {
        let mut c = 0i64;
        for &o in &self.occ {
            if o.is_some() {
                c += 1;
            }
        }
        if c > self.max_occ {
            self.max_occ = c;
        }
    }
    fn tick(&mut self, t: i32) -> Option<Veh> {
        let last = self.cells - 1;
        let mut finished = None;
        if self.is_green(t) && self.occ[last].is_some() && t - self.last_exit >= self.headway {
            finished = self.occ[last].take();
            self.last_exit = t;
        }
        for i in 0..self.cells {
            self.snap[i] = self.occ[i].is_some();
        }
        for i in (0..last).rev() {
            if self.snap[i] && !self.snap[i + 1] {
                self.occ[i + 1] = self.occ[i].take();
            }
        }
        self.audit();
        finished
    }
    fn accept(&mut self, v: Veh) -> bool {
        if self.occ[0].is_some() {
            return false;
        }
        self.occ[0] = Some(v);
        self.audit();
        true
    }
    fn len(&self) -> usize {
        let mut c = 0;
        for &o in &self.occ {
            if o.is_some() {
                c += 1;
            }
        }
        c
    }
}

struct Receiver {
    mode: i32, // 0 fifo, 1 cells
    split: bool,
    headway: i32,
    fifo: VecDeque<Veh>,
    s: Recv, // shared or through
    l: Recv, // left (split only)
    last_service: i32,
}

impl Receiver {
    fn part(&self, mv: u8) -> &Recv {
        if self.split && mv == 1 {
            &self.l
        } else {
            &self.s
        }
    }
    fn part_mut(&mut self, mv: u8) -> &mut Recv {
        if self.split && mv == 1 {
            &mut self.l
        } else {
            &mut self.s
        }
    }
    fn len(&self) -> usize {
        if self.mode == 1 {
            if self.split {
                self.s.len() + self.l.len()
            } else {
                self.s.len()
            }
        } else {
            self.fifo.len()
        }
    }
    fn rx_len(&self, mv: u8) -> usize {
        if self.mode == 1 {
            self.part(mv).len()
        } else {
            self.fifo.len()
        }
    }
    fn cell0_busy(&self, mv: u8) -> bool {
        self.part(mv).occ[0].is_some()
    }
}

#[repr(C)]
pub struct DualParams {
    pub duration_s: i32,
    pub cycle_s: i32,
    pub left_green_s: i32,
    pub through_green_s: i32,
    pub clearance_s: i32,
    pub phase_order: i32, // 0 leading, 1 lagging
    pub approach_length_m: f64,
    pub pocket_length_m: f64,
    pub cell_m: f64,
    pub departure_headway_s: i32,
    pub signal_offset_s: i32,
    pub entry_headway_s: i32,
    pub seed: i64,
    pub through_b_share: f64,
    pub allow_lane_changes: i32,
    pub change_zone_m: f64,
    pub downstream_conflict_gap_s: i32,
    pub receiver_slots: i32,
    pub receiver_headway_s: i32,
    pub receiver_mode: i32,
    pub downstream_cycle_s: i32,
    pub downstream_green_s: i32,
    pub downstream_offset_s: i32,
    pub lane_change_target_gap_cells: i32,
    pub lane_change_gap_confirmation_s: i32,
    pub receiver_split: i32,
    pub receiver_split_left_free: i32,
}

#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct DualOut {
    pub admitted: i64,
    pub exit_s: i64,
    pub exit_l: i64,
    pub network_out_s: i64,
    pub network_out_l: i64,
    pub receiver_final: i64,
    pub max_receiver: i64,
    pub receiver_full_denied_s: i64,
    pub receiver_denied_seconds: i64,
    pub outside_vehicle_seconds: i64,
    pub upstream_vehicle_seconds: i64,
    pub receiver_vehicle_seconds: i64,
    pub outside_final: i64,
    pub pocket_final: i64,
    pub lane_final_a: i64,
    pub lane_final_b: i64,
    pub pocket_block_seconds: i64,
    pub changes_a_to_b: i64,
    pub lane_change_target_gap_denials: i64,
    pub lane_change_gap_confirmation_wait_s: i64,
    pub common_exit_denied_s: i64,
    pub time_s_s: i64,
    pub time_l_s: i64,
    pub n_cycles: i32,
}

#[inline]
fn phase_of(p: &DualParams, t: i32) -> u8 {
    // 0 = "-", 1 = "S", 2 = "L"
    let x = (t + p.signal_offset_s) % p.cycle_s;
    let leading = p.phase_order == 0;
    let first: u8 = if leading { 2 } else { 1 };
    let second: u8 = if first == 2 { 1 } else { 2 };
    let width = if first == 2 { p.left_green_s } else { p.through_green_s };
    if x < width {
        return first;
    }
    if x < width + p.clearance_s {
        return 0;
    }
    let x2 = x - width - p.clearance_s;
    let second_width = if second == 1 { p.through_green_s } else { p.left_green_s };
    if x2 < second_width {
        second
    } else {
        0
    }
}

/// Returns 0 on success; 1 invalid argument; 2 invariant failure; 3 cycles buffer too small.
#[allow(clippy::too_many_arguments)]
pub fn run(
    p: &DualParams,
    ev_t: &[i32],
    ev_route: &[u8],
    windows: &[(i32, i32)],
    closures: &[(i32, i32)],
    out: &mut DualOut,
    cycles: &mut [i64],
    cycles_cap: usize,
) -> i32 {
    let dur = p.duration_s;
    if dur <= 0 || p.cycle_s <= 0 || p.cell_m <= 0.0 {
        return 1;
    }
    let n_f = (p.approach_length_m / p.cell_m + 1e-9).floor();
    let k_f = (p.pocket_length_m / p.cell_m + 1e-9).floor();
    if !n_f.is_finite() || !k_f.is_finite() || n_f < 1.0 || k_f < 0.0 || k_f >= n_f {
        return 1;
    }
    let n = n_f as usize;
    let k = k_f as usize;
    let n_events = ev_t.len();
    if ev_route.len() != n_events {
        return 1;
    }
    let mut lane_a: Vec<Option<Veh>> = vec![None; n];
    let mut lane_b: Vec<Option<Veh>> = vec![None; n];
    let mut pocket: Vec<Option<Veh>> = vec![None; k];
    let mut out_a: VecDeque<Veh> = VecDeque::new();
    let mut out_b: VecDeque<Veh> = VecDeque::new();
    let mut index: usize = 0;
    let mut count = Counts::default();
    let mut last_a: i32 = -999_999;
    let mut last_b: i32 = -999_999;
    let mut last_l: i32 = -999_999;
    let mut admission_a: i32 = -999_999;
    let mut admission_b: i32 = -999_999;
    let mut last_common_exit: i32 = -999_999;
    let mut rng = PyRandom::new(p.seed + 193);
    let mut marks: Vec<i32> = vec![-1; n_events];
    let mut seen: Vec<i32> = vec![-1; n_events];
    let mut gap_cur: Vec<i32> = vec![0; n_events];
    let mut gap_next: Vec<i32> = vec![0; n_events];
    let mut cur_touched: Vec<usize> = Vec::new();
    let mut next_touched: Vec<usize> = Vec::new();
    let mut n_cycles: usize = 0;

    let slots = p.receiver_slots.max(0) as usize;
    let mode = p.receiver_mode;
    let split = p.receiver_split != 0;
    let mut receiver = if mode == 1 {
        let through = Recv::new(
            slots,
            p.downstream_cycle_s,
            p.downstream_green_s,
            p.downstream_offset_s,
            p.receiver_headway_s,
            closures,
        );
        let left = if split {
            if p.receiver_split_left_free != 0 {
                Recv::new(slots, p.downstream_cycle_s, p.downstream_cycle_s, 0, p.receiver_headway_s, &[])
            } else {
                Recv::new(
                    slots,
                    p.downstream_cycle_s,
                    p.downstream_green_s,
                    p.downstream_offset_s,
                    p.receiver_headway_s,
                    closures,
                )
            }
        } else {
            Recv::new(1, 1, 1, 0, 1, &[])
        };
        Receiver {
            mode,
            split,
            headway: p.receiver_headway_s,
            fifo: VecDeque::new(),
            s: through,
            l: left,
            last_service: -999_999,
        }
    } else {
        Receiver {
            mode,
            split: false,
            headway: p.receiver_headway_s,
            fifo: VecDeque::new(),
            s: Recv::new(1, 1, 1, 0, 1, &[]),
            l: Recv::new(1, 1, 1, 0, 1, &[]),
            last_service: -999_999,
        }
    };
    let conflict_gap = p.downstream_conflict_gap_s;
    let departure_headway = p.departure_headway_s;
    let entry_headway = p.entry_headway_s;
    let lane_change_gap = p.lane_change_target_gap_cells;

    for t in 0..dur {
        // arrivals
        while index < n_events && ev_t[index] == t {
            let route = ev_route[index];
            if route > 1 {
                return 1;
            }
            let to_a = if route == 1 { true } else { rng.random() >= p.through_b_share };
            let v = Veh { id: index as i32, route, t };
            if to_a {
                out_a.push_back(v);
            } else {
                out_b.push_back(v);
            }
            index += 1;
        }
        // receiver tick
        if split {
            for mv in 0..2u8 {
                if let Some(v) = receiver.part_mut(mv).tick(t) {
                    if v.route == 0 {
                        count.network_out_s += 1;
                    } else {
                        count.network_out_l += 1;
                    }
                }
            }
        } else if mode == 1 {
            if let Some(v) = receiver.s.tick(t) {
                if v.route == 0 {
                    count.network_out_s += 1;
                } else {
                    count.network_out_l += 1;
                }
            }
        } else if !receiver.fifo.is_empty() && t - receiver.last_service >= receiver.headway {
            if let Some(v) = receiver.fifo.pop_front() {
                if v.route == 0 {
                    count.network_out_s += 1;
                } else {
                    count.network_out_l += 1;
                }
                receiver.last_service = t;
            }
        }
        let light = phase_of(p, t);
        let mut denial = false;
        if light == 1 {
            // light == "S": lanes A then B
            for lane in 0..2 {
                let (lastv, occ) = if lane == 0 {
                    (last_a, &mut lane_a)
                } else {
                    (last_b, &mut lane_b)
                };
                let ok = match occ[n - 1] {
                    Some(v) => v.route == 0 && t - lastv >= departure_headway,
                    None => false,
                };
                if !ok {
                    continue;
                }
                if conflict_gap != 0 && t - last_common_exit < conflict_gap {
                    count.common_exit_denied_s += 1;
                } else if slots > 0
                    && (receiver.rx_len(0) >= slots || (mode == 1 && receiver.cell0_busy(0)))
                {
                    count.receiver_full_denied_s += 1;
                    denial = true;
                } else {
                    let v = occ[n - 1].take().unwrap();
                    count.exit_s += 1;
                    if slots > 0 {
                        if mode == 1 {
                            if !receiver.part_mut(0).accept(v) {
                                return 2;
                            }
                        } else {
                            receiver.fifo.push_back(v);
                        }
                    } else {
                        count.network_out_s += 1;
                    }
                    count.time_s_s += (t - v.t) as i64;
                    if lane == 0 {
                        last_a = t;
                    } else {
                        last_b = t;
                    }
                    last_common_exit = t;
                }
            }
        } else if light == 2 && k > 0 && pocket[k - 1].is_some() && t - last_l >= departure_headway {
            {
                if conflict_gap != 0 && t - last_common_exit < conflict_gap {
                    count.common_exit_denied_s += 1;
                } else if slots > 0
                    && (receiver.rx_len(1) >= slots || (mode == 1 && receiver.cell0_busy(1)))
                {
                    count.receiver_full_denied_s += 1;
                    denial = true;
                } else {
                    let v = pocket[k - 1].take().unwrap();
                    count.exit_l += 1;
                    if slots > 0 {
                        if mode == 1 {
                            if !receiver.part_mut(1).accept(v) {
                                return 2;
                            }
                        } else {
                            receiver.fifo.push_back(v);
                        }
                    } else {
                        count.network_out_l += 1;
                    }
                    count.time_l_s += (t - v.t) as i64;
                    last_l = t;
                    last_common_exit = t;
                }
            }
        }
        if denial {
            count.receiver_denied_seconds += 1;
        }
        // pocket internal moves (front to back): x from -1 down to -k, x < -1 only
        if k > 1 {
            for pi in (0..k - 1).rev() {
                if pocket[pi].is_some() && pocket[pi + 1].is_none() {
                    let v = pocket[pi].take().unwrap();
                    marks[v.id as usize] = t;
                    pocket[pi + 1] = Some(v);
                }
            }
        }
        // lane A then B moves
        for lane in 0..2 {
            for i in (0..n).rev() {
                let x = i as i32 - n as i32;
                let v = match if lane == 0 { lane_a[i] } else { lane_b[i] } {
                    Some(v) => v,
                    None => continue,
                };
                let is_a_left = lane == 0 && v.route == 1;
                if is_a_left && k > 0 && x == -(k as i32) - 1 {
                    if pocket[0].is_none() {
                        marks[v.id as usize] = t;
                        let vv = if lane == 0 { lane_a[i].take().unwrap() } else { lane_b[i].take().unwrap() };
                        pocket[0] = Some(vv);
                    } else {
                        count.pocket_block_seconds += 1;
                    }
                } else if is_a_left && k == 0 && x == -1 {
                    count.pocket_block_seconds += 1;
                } else if x < -1
                    && (if lane == 0 { lane_a[i + 1].is_none() } else { lane_b[i + 1].is_none() })
                    && !(is_a_left && x >= -(k as i32) - 1)
                {
                    marks[v.id as usize] = t;
                    if lane == 0 {
                        let vv = lane_a[i].take().unwrap();
                        lane_a[i + 1] = Some(vv);
                    } else {
                        let vv = lane_b[i].take().unwrap();
                        lane_b[i + 1] = Some(vv);
                    }
                }
            }
        }
        // lane changes A -> B
        if p.allow_lane_changes != 0
            && (windows.is_empty() || windows.iter().any(|&(a, b)| a <= t && t < b))
        {
            let zone = (p.change_zone_m / p.cell_m + 1e-9).floor() as i32;
            for i in (0..n).rev() {
                let x = i as i32 - n as i32;
                let v = match lane_a[i] {
                    Some(v) => v,
                    None => continue,
                };
                if v.route != 0 {
                    continue;
                }
                if marks[v.id as usize] == t {
                    continue;
                }
                if x >= -(k as i32) {
                    continue;
                }
                if x < -zone {
                    continue;
                }
                let ok_front = if i + 1 < n {
                    match lane_a[i + 1] {
                        Some(front) => front.route == 1 || (i + 2 < n && lane_a[i + 2].is_some()),
                        None => false,
                    }
                } else {
                    false
                };
                if !ok_front {
                    continue;
                }
                let mut clear = true;
                for off in -lane_change_gap..=lane_change_gap {
                    let xx = x + off;
                    if (-(n as i32)..=-1).contains(&xx) && lane_b[(xx + n as i32) as usize].is_some() {
                        clear = false;
                        break;
                    }
                }
                if !clear {
                    count.lane_change_target_gap_denials += 1;
                    continue;
                }
                let vid = v.id as usize;
                let eligible = gap_cur[vid] + 1;
                if eligible >= p.lane_change_gap_confirmation_s {
                    let vv = lane_a[i].take().unwrap();
                    lane_b[i] = Some(vv);
                    count.changes_a_to_b += 1;
                } else {
                    if gap_next[vid] == 0 {
                        next_touched.push(vid);
                    }
                    gap_next[vid] = eligible;
                    count.lane_change_gap_confirmation_wait_s += 1;
                }
            }
        }
        // gap_confirmation = next_gap_confirmation (every tick)
        for &vid in &cur_touched {
            gap_cur[vid] = 0;
        }
        std::mem::swap(&mut gap_cur, &mut gap_next);
        cur_touched.clear();
        std::mem::swap(&mut cur_touched, &mut next_touched);
        // admission
        for lane in 0..2 {
            let (occ, outside, adm) = if lane == 0 {
                (&mut lane_a, &mut out_a, &mut admission_a)
            } else {
                (&mut lane_b, &mut out_b, &mut admission_b)
            };
            if !outside.is_empty() && occ[0].is_none() && t - *adm >= entry_headway {
                let v = outside.pop_front().unwrap();
                occ[0] = Some(v);
                count.admitted += 1;
                *adm = t;
            }
        }
        // stats
        let outside_total = (out_a.len() + out_b.len()) as i64;
        count.outside_vehicle_seconds += outside_total;
        let mut occ_a = 0i64;
        for o in &lane_a {
            if o.is_some() {
                occ_a += 1;
            }
        }
        let mut occ_b = 0i64;
        for o in &lane_b {
            if o.is_some() {
                occ_b += 1;
            }
        }
        let mut occ_p = 0i64;
        for o in &pocket {
            if o.is_some() {
                occ_p += 1;
            }
        }
        count.upstream_vehicle_seconds += occ_a + occ_b + occ_p;
        let rlen = receiver.len() as i64;
        count.receiver_vehicle_seconds += rlen;
        if rlen > count.max_receiver {
            count.max_receiver = rlen;
        }
        if (index as i64) != count.network_out_s + count.network_out_l + outside_total + occ_a + occ_b + occ_p + rlen {
            return 2;
        }
        if slots > 0 && mode == 1 {
            if split {
                if receiver.s.len() > slots || receiver.l.len() > slots {
                    return 2;
                }
            } else if receiver.s.len() > slots {
                return 2;
            }
        }
        // duplicate vehicle id audit (marks stamp = t)
        for v in lane_a.iter().chain(lane_b.iter()).chain(pocket.iter()).flatten() {
            let id = v.id as usize;
            if seen[id] == t {
                return 2;
            }
            seen[id] = t;
        }
        if mode == 1 {
            for v in receiver.s.occ.iter().flatten() {
                let id = v.id as usize;
                if seen[id] == t {
                    return 2;
                }
                seen[id] = t;
            }
            if split {
                for v in receiver.l.occ.iter().flatten() {
                    let id = v.id as usize;
                    if seen[id] == t {
                        return 2;
                    }
                    seen[id] = t;
                }
            }
        } else {
            for v in receiver.fifo.iter() {
                let id = v.id as usize;
                if seen[id] == t {
                    return 2;
                }
                seen[id] = t;
            }
        }
        // cycle rows
        if (t + 1) % p.cycle_s == 0 || t == dur - 1 {
            if n_cycles >= cycles_cap || (n_cycles + 1) * 10 > cycles.len() {
                return 3;
            }
            let b = n_cycles * 10;
            cycles[b] = (t + 1) as i64;
            cycles[b + 1] = count.exit_s;
            cycles[b + 2] = count.exit_l;
            cycles[b + 3] = occ_a;
            cycles[b + 4] = occ_b;
            cycles[b + 5] = occ_p;
            cycles[b + 6] = outside_total;
            cycles[b + 7] = rlen;
            cycles[b + 8] = count.network_out_s;
            cycles[b + 9] = count.network_out_l;
            n_cycles += 1;
        }
    }
    let outside_total = (out_a.len() + out_b.len()) as i64;
    let mut occ_a = 0i64;
    for o in &lane_a {
        if o.is_some() {
            occ_a += 1;
        }
    }
    let mut occ_b = 0i64;
    for o in &lane_b {
        if o.is_some() {
            occ_b += 1;
        }
    }
    let mut occ_p = 0i64;
    for o in &pocket {
        if o.is_some() {
            occ_p += 1;
        }
    }
    out.admitted = count.admitted;
    out.exit_s = count.exit_s;
    out.exit_l = count.exit_l;
    out.network_out_s = count.network_out_s;
    out.network_out_l = count.network_out_l;
    out.receiver_final = receiver.len() as i64;
    out.max_receiver = count.max_receiver;
    out.receiver_full_denied_s = count.receiver_full_denied_s;
    out.receiver_denied_seconds = count.receiver_denied_seconds;
    out.outside_vehicle_seconds = count.outside_vehicle_seconds;
    out.upstream_vehicle_seconds = count.upstream_vehicle_seconds;
    out.receiver_vehicle_seconds = count.receiver_vehicle_seconds;
    out.outside_final = outside_total;
    out.pocket_final = occ_p;
    out.lane_final_a = occ_a;
    out.lane_final_b = occ_b;
    out.pocket_block_seconds = count.pocket_block_seconds;
    out.changes_a_to_b = count.changes_a_to_b;
    out.lane_change_target_gap_denials = count.lane_change_target_gap_denials;
    out.lane_change_gap_confirmation_wait_s = count.lane_change_gap_confirmation_wait_s;
    out.common_exit_denied_s = count.common_exit_denied_s;
    out.time_s_s = count.time_s_s;
    out.time_l_s = count.time_l_s;
    out.n_cycles = n_cycles as i32;
    0
}
