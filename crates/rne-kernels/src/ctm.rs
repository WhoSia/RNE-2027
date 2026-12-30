//! Kernel for the T2 shared-lane CTM junction simulator
//! (`research/t2/analysis/20261224/ctm/ctm.py`).
//!
//! Every arithmetic step mirrors the Python evaluation order (same operands, same
//! left-to-right accumulation, same `min`/`max` order) so that the returned counters are
//! bit-identical doubles to the pure-Python reference.  Policies covered:
//! linear, queue_only, g0, g0.5, g1, g1.5 (the `choose` controller) and gd / gd0 (the
//! count look-ahead `count_pick`), including the two count-pick wrappers of gd-22:
//! `N` (pre-skip pick at every decision) and `P` (pre-skip pick in the pre-green window).
//! `fixed`, `oracle`, shadow/hold/oracle diagnostics and traced runs stay in Python.

use std::collections::VecDeque;

use crate::round::round9;

const Q: f64 = 0.5;
const N: f64 = 1.0;
const EPS: f64 = 1e-9;
const CU: f64 = 20.0;
const S: usize = 0;
const T: usize = 1;
const B: usize = 2;

#[derive(Clone, Copy)]
pub struct LinkSpec {
    pub cells: usize,
    pub green: i32,
    pub offset: i32,
    pub cycle: i32,
}

impl LinkSpec {
    #[inline]
    fn is_green(&self, t: i32) -> bool {
        (t + self.offset) % self.cycle < self.green
    }
}

#[inline]
fn receiving(n: f64) -> f64 {
    Q.min(N - n).max(0.0)
}

#[inline]
fn sending(n: f64) -> f64 {
    Q.min(n)
}

struct Link {
    spec: LinkSpec,
    n: Vec<f64>,
    left: f64,
    entered: f64,
    scratch: Vec<f64>,
}

impl Link {
    fn new(spec: LinkSpec) -> Self {
        let cells = spec.cells;
        Link {
            spec,
            n: vec![0.0; cells],
            left: 0.0,
            entered: 0.0,
            scratch: vec![0.0; cells.saturating_sub(1)],
        }
    }
    #[inline]
    fn room(&self) -> f64 {
        receiving(self.n[0])
    }
    #[inline]
    fn occupancy(&self) -> f64 {
        let mut s = 0.0;
        for &x in &self.n {
            s += x;
        }
        s
    }
    #[inline]
    fn full(&self) -> bool {
        self.occupancy() >= self.spec.cells as f64 - EPS
    }
    fn step(&mut self, t: i32, exit_open: Option<bool>) -> f64 {
        let last = self.n.len() - 1;
        let green = match exit_open {
            Some(b) => b,
            None => self.spec.is_green(t),
        };
        let out = if green { sending(self.n[last]) } else { 0.0 };
        for i in 0..last {
            self.scratch[i] = sending(self.n[i]).min(receiving(self.n[i + 1]));
        }
        self.n[last] -= out;
        for i in 0..last {
            let y = self.scratch[i];
            self.n[i] -= y;
            self.n[i + 1] += y;
        }
        self.left += out;
        out
    }
    #[inline]
    fn add(&mut self, x: f64) {
        self.n[0] += x;
        self.entered += x;
    }
}

fn take_fifo(
    dq: &mut VecDeque<(f64, u8)>,
    mut budget: f64,
    mut rooms: Option<&mut [f64]>,
    out: &mut Vec<(f64, u8)>,
) {
    out.clear();
    while budget > EPS && !dq.is_empty() {
        let (amt, k) = dq[0];
        let mut x = amt.min(budget);
        if let Some(r) = rooms.as_deref() {
            x = x.min(r[k as usize]);
        }
        if x <= EPS {
            break;
        }
        if amt - x <= EPS {
            x = amt;
            dq.pop_front();
        } else {
            dq[0] = (amt - x, k);
        }
        budget -= x;
        if let Some(r) = rooms.as_deref_mut() {
            r[k as usize] -= x;
        }
        if let Some(last) = out.last_mut() {
            if last.1 == k {
                last.0 += x;
            } else {
                out.push((x, k));
            }
        } else {
            out.push((x, k));
        }
        if !dq.is_empty() && x < amt {
            break;
        }
    }
}

fn push(dq: &mut VecDeque<(f64, u8)>, parcels: &[(f64, u8)]) {
    for &(x, k) in parcels {
        if let Some(last) = dq.back_mut() {
            if last.1 == k {
                last.0 += x;
                continue;
            }
        }
        dq.push_back((x, k));
    }
}

struct SharedApproach {
    shared_stopline: bool,
    m: usize,
    shared: Vec<VecDeque<(f64, u8)>>,
    tot: Vec<f64>,
    rec: Vec<f64>,
    pocket: bool,
    pocket_s: Link,
    pocket_t: Link,
    outside: VecDeque<(f64, u8)>,
}

impl SharedApproach {
    fn new(cells: usize, pocket: usize, shared_stopline: bool) -> Self {
        let m = cells - pocket;
        let dummy = || Link::new(LinkSpec { cells: 1, green: 60, offset: 0, cycle: 60 });
        let pocket_spec = LinkSpec { cells: pocket.max(1), green: 60, offset: 0, cycle: 60 };
        let (ps, pt) = if pocket > 0 {
            (Link::new(pocket_spec), Link::new(pocket_spec))
        } else {
            (dummy(), dummy())
        };
        SharedApproach {
            shared_stopline,
            m,
            shared: (0..m).map(|_| VecDeque::new()).collect(),
            tot: vec![0.0; m],
            rec: vec![0.0; m],
            pocket: pocket > 0,
            pocket_s: ps,
            pocket_t: pt,
            outside: VecDeque::new(),
        }
    }
    fn arrive(&mut self, k: u8, x: f64) {
        if let Some(last) = self.outside.back_mut() {
            if last.1 == k {
                last.0 += x;
                return;
            }
        }
        self.outside.push_back((x, k));
    }
    fn amount(&self) -> f64 {
        let mut s = 0.0;
        for &x in &self.tot {
            s += x;
        }
        let mut out_sum = 0.0;
        for &(x, _) in &self.outside {
            out_sum += x;
        }
        let pocket_sum = if self.pocket {
            self.pocket_s.occupancy() + self.pocket_t.occupancy()
        } else {
            0.0
        };
        s + out_sum + pocket_sum
    }
    fn order_each<F: FnMut(f64, u8) -> bool>(&self, mut f: F) {
        if self.pocket {
            for (lane, k) in [(&self.pocket_s, S as u8), (&self.pocket_t, T as u8)] {
                for &x in lane.n.iter().rev() {
                    if x > EPS && !f(x, k) {
                        return;
                    }
                }
            }
        }
        for dq in self.shared.iter().rev() {
            for &(x, k) in dq.iter() {
                if !f(x, k) {
                    return;
                }
            }
        }
        for &(x, k) in self.outside.iter() {
            if !f(x, k) {
                return;
            }
        }
    }
    fn fronts(&self) -> ([u8; 2], usize) {
        if self.pocket {
            let mut out = [0u8; 2];
            let mut n = 0;
            if self.pocket_s.occupancy() > EPS {
                out[n] = S as u8;
                n += 1;
            }
            if self.pocket_t.occupancy() > EPS {
                out[n] = T as u8;
                n += 1;
            }
            if n > 0 {
                return (out, n);
            }
        }
        let mut first: Option<u8> = None;
        self.order_each(|x, k| {
            if x > EPS {
                first = Some(k);
                return false;
            }
            true
        });
        match first {
            Some(k) => ([k, 0], 1),
            None => ([0, 0], 0),
        }
    }
    fn stopline_demand(&self) -> ([f64; 2], usize) {
        if self.pocket {
            let ds = sending(self.pocket_s.n[self.pocket_s.n.len() - 1]);
            let dt = sending(self.pocket_t.n[self.pocket_t.n.len() - 1]);
            ([ds, dt], 2)
        } else if self.m == 0 {
            let mut tot = 0.0;
            for &(x, _) in &self.outside {
                tot += x;
            }
            ([Q.min(tot), 0.0], 1)
        } else {
            ([sending(self.tot[self.m - 1]), 0.0], 1)
        }
    }
    fn step(&mut self, green: bool, rooms: &mut [f64], buf: &mut Vec<(f64, u8)>) -> ([f64; 3], i32, i32) {
        let mut moved = [0.0f64; 3];
        let mut blocked = 0i32;
        let mut demand = 0i32;
        let m = self.m;
        for i in 0..m {
            self.rec[i] = receiving(self.tot[i]);
        }
        if self.pocket {
            let mut prec = [self.pocket_s.room(), self.pocket_t.room()];
            let d_s = sending(self.pocket_s.n[self.pocket_s.n.len() - 1]);
            let d_t = sending(self.pocket_t.n[self.pocket_t.n.len() - 1]);
            let mut ys = [0.0f64; 2];
            ys[0] = if green { d_s.min(rooms[S]) } else { 0.0 };
            ys[1] = if green { d_t.min(rooms[T]) } else { 0.0 };
            if green && d_s > EPS {
                demand += 1;
            }
            if green && d_t > EPS {
                demand += 1;
            }
            if self.shared_stopline {
                let sum_ys = ys[0] + ys[1];
                if sum_ys > Q {
                    let scale = Q / sum_ys;
                    ys[0] *= scale;
                    ys[1] *= scale;
                }
            }
            let sum_after = ys[0] + ys[1];
            if demand != 0 && sum_after <= EPS {
                blocked = 1;
            }
            {
                let y = ys[0];
                rooms[S] -= y;
                moved[S] += y;
                self.pocket_s.step(0, Some(false));
                let last = self.pocket_s.n.len() - 1;
                self.pocket_s.n[last] -= y;
                self.pocket_s.left += y;
            }
            {
                let y = ys[1];
                rooms[T] -= y;
                moved[T] += y;
                self.pocket_t.step(0, Some(false));
                let last = self.pocket_t.n.len() - 1;
                self.pocket_t.n[last] -= y;
                self.pocket_t.left += y;
            }
            if m > 0 {
                let budget = sending(self.tot[m - 1]);
                take_fifo(&mut self.shared[m - 1], budget, Some(&mut prec[..]), buf);
                let mut so = 0.0;
                for &(x, k) in buf.iter() {
                    so += x;
                    if k == S as u8 {
                        self.pocket_s.add(x);
                    } else {
                        self.pocket_t.add(x);
                    }
                }
                self.tot[m - 1] -= so;
            } else {
                take_fifo(&mut self.outside, Q, Some(&mut prec[..]), buf);
                for &(x, k) in buf.iter() {
                    if k == S as u8 {
                        self.pocket_s.add(x);
                    } else {
                        self.pocket_t.add(x);
                    }
                }
            }
        } else if m > 0 {
            let d = sending(self.tot[m - 1]);
            let mut y = 0.0;
            if green {
                take_fifo(&mut self.shared[m - 1], d, Some(&mut rooms[..]), buf);
                for &(x, _) in buf.iter() {
                    y += x;
                }
            } else {
                buf.clear();
            }
            if green && d > EPS {
                demand += 1;
                if y <= EPS {
                    blocked += 1;
                }
            }
            for &(x, k) in buf.iter() {
                moved[k as usize] += x;
            }
            self.tot[m - 1] -= y;
        }
        for i in (0..m.saturating_sub(1)).rev() {
            let budget = sending(self.tot[i]).min(self.rec[i + 1]);
            take_fifo(&mut self.shared[i], budget, None, buf);
            let mut y = 0.0;
            for &(x, _) in buf.iter() {
                y += x;
            }
            self.tot[i] -= y;
            self.tot[i + 1] += y;
            push(&mut self.shared[i + 1], buf);
        }
        if m > 0 {
            let budget = self.rec[0];
            take_fifo(&mut self.outside, budget, None, buf);
            let mut y = 0.0;
            for &(x, _) in buf.iter() {
                y += x;
            }
            self.tot[0] += y;
            push(&mut self.shared[0], buf);
        }
        (moved, blocked, demand)
    }
}

struct SimpleApproach {
    link: Link,
    outside: f64,
    k: u8,
}

impl SimpleApproach {
    fn new(cells: usize) -> Self {
        SimpleApproach {
            link: Link::new(LinkSpec { cells, green: 60, offset: 0, cycle: 60 }),
            outside: 0.0,
            k: B as u8,
        }
    }
    fn arrive(&mut self, x: f64) {
        self.outside += x;
    }
    fn amount(&self) -> f64 {
        self.link.occupancy() + self.outside
    }
    fn order_each<F: FnMut(f64, u8) -> bool>(&self, mut f: F) {
        for &x in self.link.n.iter().rev() {
            if x > EPS && !f(x, self.k) {
                return;
            }
        }
        if self.outside > EPS {
            f(self.outside, self.k);
        }
    }
    fn fronts(&self) -> ([u8; 2], usize) {
        if self.amount() > EPS {
            ([self.k, 0], 1)
        } else {
            ([0, 0], 0)
        }
    }
    fn stopline_demand(&self) -> ([f64; 2], usize) {
        ([sending(self.link.n[self.link.n.len() - 1]), 0.0], 1)
    }
    fn step(&mut self, green: bool, rooms: &mut [f64]) -> ([f64; 3], i32, i32) {
        let last = self.link.n.len() - 1;
        let d = sending(self.link.n[last]);
        let k = self.k as usize;
        let y = if green { d.min(rooms[k]) } else { 0.0 };
        let blocked = if green && d > EPS && y <= EPS { 1 } else { 0 };
        rooms[k] -= y;
        let r0 = self.link.room();
        self.link.step(0, Some(false));
        self.link.n[last] -= y;
        self.link.left += y;
        let x = self.outside.min(r0);
        self.outside -= x;
        self.link.add(x);
        let mut moved = [0.0f64; 3];
        moved[k] = y;
        (moved, blocked, if green && d > EPS { 1 } else { 0 })
    }
}

enum App<'a> {
    Shared(&'a SharedApproach),
    Simple(&'a SimpleApproach),
}

impl<'a> App<'a> {
    fn amount(&self) -> f64 {
        match self {
            App::Shared(s) => s.amount(),
            App::Simple(s) => s.amount(),
        }
    }
    fn order_each<F: FnMut(f64, u8) -> bool>(&self, f: F) {
        match self {
            App::Shared(s) => s.order_each(f),
            App::Simple(s) => s.order_each(f),
        }
    }
    fn fronts(&self) -> ([u8; 2], usize) {
        match self {
            App::Shared(s) => s.fronts(),
            App::Simple(s) => s.fronts(),
        }
    }
}

fn can_send(app: &App, links: &[Link; 3], test: i32) -> bool {
    let (heads, n) = app.fronts();
    for &head in &heads[..n] {
        let k = head as usize;
        let ok = if test == 1 { !links[k].full() } else { links[k].room() > EPS };
        if ok {
            return true;
        }
    }
    false
}

fn counts(app: &App) -> ([u8; 2], [f64; 2], usize) {
    let mut keys = [0u8; 2];
    let mut vals = [0.0f64; 2];
    let mut n = 0usize;
    let mut left = CU;
    app.order_each(|x, k| {
        let xx = x.min(left);
        let mut found = false;
        for (i, key) in keys.iter().take(n).enumerate() {
            if *key == k {
                vals[i] += xx;
                found = true;
                break;
            }
        }
        if !found {
            keys[n] = k;
            vals[n] = xx;
            n += 1;
        }
        left -= xx;
        left > EPS
    });
    (keys, vals, n)
}

fn weight(rule: i32, app: &App, links: &[Link; 3]) -> f64 {
    let amt = app.amount();
    if amt <= EPS {
        return 0.0;
    }
    if rule == 1 {
        return amt.min(CU);
    }
    let g = match rule {
        3 => 0.5,
        4 => 1.0,
        5 => 1.5,
        _ => 0.0,
    };
    let (keys, vals, n) = counts(app);
    let mut w = 0.0;
    for i in 0..n {
        let k = keys[i] as usize;
        let q = vals[i];
        let cells = links[k].spec.cells as f64;
        let term = (CU / cells).powf(g) * links[k].occupancy();
        let d = q - term;
        let d2 = if d > 0.0 { d } else { 0.0 };
        w += d2;
    }
    w
}

fn key_gt(w1: f64, c1: bool, t1: bool, w0: f64, c0: bool, t0: bool) -> bool {
    if w1 != w0 {
        return w1 > w0;
    }
    if c1 != c0 {
        return c1;
    }
    if t1 != t0 {
        return t1;
    }
    false
}

fn choose(rule: i32, a0: &App, a1: &App, links: &[Link; 3], current: i32, test: i32) -> i32 {
    let w0 = round9(weight(rule, a0, links));
    let w1 = round9(weight(rule, a1, links));
    let c0 = can_send(a0, links, test);
    let c1 = can_send(a1, links, test);
    let pick = if key_gt(w1, c1, current == 1, w0, c0, current == 0) { 1 } else { 0 };
    let (ap, ao) = if pick == 0 { (a0, a1) } else { (a1, a0) };
    if rule != 0 && !can_send(ap, links, test) && can_send(ao, links, test) {
        return 1 - pick;
    }
    pick
}

fn in_window(spec: &LinkSpec, t: i32, slot: i32) -> bool {
    if spec.is_green(t) {
        return false;
    }
    for s in t..(t + slot) {
        if spec.is_green(s) {
            return true;
        }
    }
    false
}

#[allow(clippy::too_many_arguments)]
fn count_pick(
    apps: &[&App; 2],
    links: &[Link; 3],
    phase: i32,
    t: i32,
    slot: i32,
    ready_at: i32,
    lost_for: &dyn Fn(i32) -> i32,
    test: i32,
    plan: bool,
    variant: i32,
    variant_window: bool,
) -> i32 {
    let mut est = [0.0f64; 2];
    for a in 0..2 {
        let start = if a as i32 == phase {
            ready_at.max(t)
        } else {
            t + lost_for(a as i32)
        };
        let delta = t + slot - start;
        let delta = if delta > 0 { delta } else { 0 };
        let mut budget = Q * delta as f64;
        let mut room = [0.0f64; 3];
        for (k, link) in links.iter().enumerate() {
            let g: i32 = if plan {
                let mut c = 0;
                for s in t..(t + slot) {
                    if link.spec.is_green(s) {
                        c += 1;
                    }
                }
                c
            } else if link.spec.is_green(t) {
                slot
            } else {
                0
            };
            room[k] = (link.spec.cells as f64 * N - link.occupancy()) + Q * g as f64;
        }
        let mut taken = 0.0f64;
        apps[a].order_each(|x, k| {
            if budget <= EPS {
                return false;
            }
            let y = x.min(budget).min(room[k as usize]).max(0.0);
            taken += y;
            budget -= y;
            room[k as usize] -= y;
            y >= x - EPS
        });
        est[a] = taken;
    }
    let other = 1 - phase;
    let mut pick = if est[other as usize] > est[phase as usize] + EPS { other } else { phase };
    if !can_send(apps[pick as usize], links, test) && can_send(apps[(1 - pick) as usize], links, test) {
        pick = 1 - pick;
    }
    if variant == 1 || (variant == 2 && variant_window) {
        pick = if est[other as usize] > est[phase as usize] + EPS { other } else { phase };
    }
    pick
}

pub struct JunctionSpec {
    pub s: LinkSpec,
    pub t: LinkSpec,
    pub b: LinkSpec,
    pub approach_cells: usize,
    pub pocket: usize,
    pub shared_stopline: bool,
}

pub struct SimParams {
    pub policy: i32,
    pub param: i32,
    pub lost: i32,
    pub test: i32,
    pub lost_mode: i32,
    pub horizon: i32,
    pub grid_phase: i32,
    pub variant: i32,
}

/// `simulate()` of ctm.py. Returns 0 on success, non-zero when an input or an
/// invariant (conservation / density bound) fails so the caller can fall back.
pub fn simulate(
    j: &JunctionSpec,
    p: &SimParams,
    arr_a: &[u8],
    arr_b: &[u8],
    dests: &[u8],
    out: &mut [f64; 22],
) -> i32 {
    let horizon = p.horizon;
    if horizon < 0 || (horizon as usize) > arr_a.len() || (horizon as usize) > arr_b.len() {
        return 1;
    }
    let lost_for = |new: i32| -> i32 {
        match p.lost_mode {
            0 => p.lost,
            3 => 0,
            1 => {
                if new == 0 {
                    p.lost
                } else {
                    0
                }
            }
            2 => {
                if new == 1 {
                    p.lost
                } else {
                    0
                }
            }
            _ => p.lost,
        }
    };
    let mut links = [Link::new(j.s), Link::new(j.t), Link::new(j.b)];
    let mut app0 = SharedApproach::new(j.approach_cells, j.pocket, j.shared_stopline);
    let mut app1 = SimpleApproach::new(j.approach_cells);
    let mut outv = [0.0f64; 22];
    let mut arrived = [0i64; 2];
    let mut n_a: usize = 0;
    let mut phase: i32 = 0;
    let mut ready_at: i32 = 0;
    let mut pending = false;
    let mut crossed_a = 0.0f64;
    let mut buf: Vec<(f64, u8)> = Vec::new();
    for t in 0..horizon {
        let mut rooms = [links[0].room(), links[1].room(), links[2].room()];
        let start_rooms = rooms;
        for link in links.iter_mut() {
            link.step(t, None);
        }
        if arr_a[t as usize] != 0 {
            let d = if n_a < dests.len() { dests[n_a] } else { 255 };
            if d > 1 {
                return 1;
            }
            app0.arrive(d, 1.0);
            n_a += 1;
            arrived[0] += 1;
        }
        if arr_b[t as usize] != 0 {
            app1.arrive(1.0);
            arrived[1] += 1;
        }
        if t > 0 && (t - p.grid_phase) % p.param == 0 {
            if pending {
                outv[10] += if crossed_a <= EPS { 1.0 } else { 0.0 };
                pending = false;
            }
            let a0 = App::Shared(&app0);
            let a1 = App::Simple(&app1);
            let new: i32 = if p.policy == 6 || p.policy == 7 {
                let vwin = if p.variant == 2 { in_window(&j.s, t, p.param) } else { false };
                count_pick(
                    &[&a0, &a1],
                    &links,
                    phase,
                    t,
                    p.param,
                    ready_at,
                    &lost_for,
                    p.test,
                    p.policy == 6,
                    p.variant,
                    vwin,
                )
            } else {
                choose(p.policy, &a0, &a1, &links, phase, p.test)
            };
            let b_waiting = app1.amount() > EPS;
            if new == 0 && phase == 1 && !j.s.is_green(t) && b_waiting {
                outv[16] += 1.0;
            }
            if new != phase {
                phase = new;
                ready_at = t + lost_for(new);
                outv[6] += 1.0;
                if new == 0 {
                    outv[9] += 1.0;
                    outv[11] += if !j.s.is_green(t) { 1.0 } else { 0.0 };
                    pending = true;
                    crossed_a = 0.0;
                }
            }
        }
        let green = t >= ready_at;
        let (d0, n0) = app0.stopline_demand();
        let mut cap0 = 0.0;
        for &x in &d0[..n0] {
            cap0 += x;
        }
        let (d1, n1) = app1.stopline_demand();
        let mut cap1 = 0.0;
        for &x in &d1[..n1] {
            cap1 += x;
        }
        let cap_before = [cap0, cap1];
        for (a_i, &cap_a) in cap_before.iter().enumerate() {
            let g = green && (a_i as i32 == phase);
            let (moved, blocked) = if a_i == 0 {
                let (mv, bl, _dm) = app0.step(g, &mut rooms, &mut buf);
                (mv, bl)
            } else {
                let (mv, bl, _dm) = app1.step(g, &mut rooms);
                (mv, bl)
            };
            if a_i == 0 {
                links[0].add(moved[0]);
                links[1].add(moved[1]);
            } else {
                links[2].add(moved[2]);
            }
            if g {
                outv[5] += 1.0;
                if a_i == 0 {
                    outv[7] += 1.0;
                } else {
                    outv[8] += 1.0;
                }
                let moved_sum = if a_i == 0 { moved[0] + moved[1] } else { moved[2] };
                if a_i == 0 {
                    crossed_a += moved_sum;
                }
                if blocked != 0 {
                    outv[2] += 1.0;
                    if a_i == 0 && j.pocket == 0 {
                        let (heads, hn) = app0.fronts();
                        let app0_ref = App::Shared(&app0);
                        let (c_keys, _c_vals, cn) = counts(&app0_ref);
                        let mut hit = false;
                        for &k in &c_keys[..cn] {
                            let mut in_heads = false;
                            for &h in &heads[..hn] {
                                if h == k {
                                    in_heads = true;
                                }
                            }
                            if !in_heads && start_rooms[k as usize] > EPS {
                                hit = true;
                                break;
                            }
                        }
                        if hit {
                            outv[3] += 1.0;
                        }
                    }
                }
                if cap_a > EPS {
                    outv[4] += (cap_a - moved_sum) / Q;
                }
            }
        }
        let up = app0.amount() + app1.amount();
        outv[1] += up;
        let mut occ_sum = 0.0;
        occ_sum += links[0].occupancy();
        occ_sum += links[1].occupancy();
        occ_sum += links[2].occupancy();
        outv[0] += up + occ_sum;
        outv[14] += if links[0].full() { 1.0 } else { 0.0 };
    }
    if pending {
        outv[10] += if crossed_a <= EPS { 1.0 } else { 0.0 };
    }
    let a_in = arrived[0] as f64 - app0.amount();
    let lhs = a_in - links[S].entered - links[T].entered;
    if lhs.abs() >= 1e-6 || lhs.is_nan() {
        return 2;
    }
    let lhs1 = (arrived[1] as f64 - app1.amount()) - links[B].entered;
    if lhs1.abs() >= 1e-6 || lhs1.is_nan() {
        return 2;
    }
    for link in links.iter() {
        let v = link.entered - link.occupancy() - link.left;
        if v.abs() >= 1e-6 || v.is_nan() {
            return 2;
        }
        if link.n.iter().any(|&x| !(-1e-9..=N + 1e-9).contains(&x)) {
            return 2;
        }
    }
    let mut left_sum = 0.0;
    for link in links.iter() {
        left_sum += link.left;
    }
    let mut crossed_sum = 0.0;
    for link in links.iter() {
        crossed_sum += link.entered;
    }
    outv[20] = left_sum;
    outv[21] = crossed_sum;
    *out = outv;
    0
}

/// `free_flow_profile(j, k, horizon)` of ctm.py. k is a link index (S=0, T=1, B=2).
pub fn free_flow_profile(j: &JunctionSpec, k: i32, horizon: i32, out: &mut [f64]) -> i32 {
    if horizon < 0 || out.len() < horizon as usize || !(0..=2).contains(&k) {
        return 1;
    }
    let mut links = [Link::new(j.s), Link::new(j.t), Link::new(j.b)];
    let mut shared = SharedApproach::new(j.approach_cells, j.pocket, j.shared_stopline);
    let mut simple = SimpleApproach::new(j.approach_cells);
    let mut buf: Vec<(f64, u8)> = Vec::new();
    if k != B as i32 {
        shared.arrive(k as u8, 1.0);
    } else {
        simple.arrive(1.0);
    }
    for t in 0..horizon {
        let mut rooms = [links[0].room(), links[1].room(), links[2].room()];
        for link in links.iter_mut() {
            link.step(t, Some(true));
        }
        if k != B as i32 {
            let (moved, _b, _d) = shared.step(true, &mut rooms, &mut buf);
            links[0].add(moved[0]);
            links[1].add(moved[1]);
        } else {
            let (moved, _b, _d) = simple.step(true, &mut rooms);
            links[2].add(moved[2]);
        }
        let amount = if k != B as i32 { shared.amount() } else { simple.amount() };
        let mut occ_sum = 0.0;
        occ_sum += links[0].occupancy();
        occ_sum += links[1].occupancy();
        occ_sum += links[2].occupancy();
        out[t as usize] = amount + occ_sum;
    }
    0
}
