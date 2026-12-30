//! std-only Rust hot-path kernels for RNE-2027 (T2 spatial traffic dynamics).
//!
//! Built as a `cdylib` and loaded from Python through `research/t2/rne_kernels.py`
//! (ctypes); `RNE_KERNELS=0` keeps the pure-Python paths.  No external crates.
//!
//! Exports:
//! * `rne_ctm_simulate` / `rne_ctm_free_flow_profile` — the shared-lane CTM junction
//!   (`research/t2/analysis/20261224/ctm/ctm.py`).
//! * `rne_dual_lane_run` — the dual-lane cellular engine (`research/t2/dual_lane_v11.py`).
//! * `rne_round9` — parity helper exposing the kernel's `round(x, 9)`.

mod ctm;
mod dual;
mod mt;
mod round;

use std::panic::{catch_unwind, AssertUnwindSafe};

pub use dual::{DualOut, DualParams};

#[repr(C)]
#[derive(Clone, Copy)]
pub struct CLinkSpec {
    pub cells: i32,
    pub green: i32,
    pub offset: i32,
    pub cycle: i32,
}

#[repr(C)]
#[derive(Clone, Copy)]
pub struct CJunction {
    pub s: CLinkSpec,
    pub t: CLinkSpec,
    pub b: CLinkSpec,
    pub approach_cells: i32,
    pub pocket: i32,
    pub shared_stopline: i32,
}

#[repr(C)]
#[derive(Clone, Copy)]
pub struct CSimParams {
    pub policy: i32,
    pub param: i32,
    pub lost: i32,
    pub test: i32,
    pub lost_mode: i32,
    pub horizon: i32,
    pub grid_phase: i32,
    pub variant: i32,
    pub dests_len: i32,
}

fn make_junction(j: &CJunction) -> Option<ctm::JunctionSpec> {
    if j.approach_cells < 1 || j.pocket < 0 || j.pocket > j.approach_cells {
        return None;
    }
    let mk = |c: &CLinkSpec| -> Option<ctm::LinkSpec> {
        if c.cells < 1 || c.cycle < 1 {
            return None;
        }
        Some(ctm::LinkSpec {
            cells: c.cells as usize,
            green: c.green,
            offset: c.offset,
            cycle: c.cycle,
        })
    };
    Some(ctm::JunctionSpec {
        s: mk(&j.s)?,
        t: mk(&j.t)?,
        b: mk(&j.b)?,
        approach_cells: j.approach_cells as usize,
        pocket: j.pocket as usize,
        shared_stopline: j.shared_stopline != 0,
    })
}

/// Shared-lane CTM junction simulation. `out` receives 22 doubles:
/// wait, upstream, blocked_s, behind_s, lost_green, green_s, switches, green_A, green_B,
/// switchins_A, futile_A, switchins_A_Sred, disagree, decisions, s_full_s, held,
/// switchins_A_Sred_Bq, sred_decisions, sred_oracle_mismatch, dis_shadow_oracle, left,
/// crossed.  Returns 0 on success, non-zero to request the Python fallback.
///
/// # Safety
/// All pointers must be valid for the lengths described by the parameters.
#[no_mangle]
pub unsafe extern "C" fn rne_ctm_simulate(
    j: *const CJunction,
    p: *const CSimParams,
    arrivals_a: *const u8,
    arrivals_b: *const u8,
    dests: *const u8,
    out: *mut f64,
) -> i32 {
    if j.is_null() || p.is_null() || out.is_null() {
        return 1;
    }
    let jr = &*j;
    let pr = &*p;
    let horizon = pr.horizon;
    if horizon < 0 || pr.param <= 0 || pr.policy < 0 || pr.policy > 7 {
        return 1;
    }
    if pr.variant != 0 && pr.policy != 6 && pr.policy != 7 {
        return 1;
    }
    let junc = match make_junction(jr) {
        Some(x) => x,
        None => return 1,
    };
    let h = horizon as usize;
    if h > 0 && (arrivals_a.is_null() || arrivals_b.is_null()) {
        return 1;
    }
    let aa: &[u8] = if h == 0 { &[] } else { std::slice::from_raw_parts(arrivals_a, h) };
    let bb: &[u8] = if h == 0 { &[] } else { std::slice::from_raw_parts(arrivals_b, h) };
    let dlen = pr.dests_len.max(0) as usize;
    if dlen > 0 && dests.is_null() {
        return 1;
    }
    let dd: &[u8] = if dlen == 0 { &[] } else { std::slice::from_raw_parts(dests, dlen) };
    let params = ctm::SimParams {
        policy: pr.policy,
        param: pr.param,
        lost: pr.lost,
        test: pr.test,
        lost_mode: pr.lost_mode,
        horizon,
        grid_phase: pr.grid_phase,
        variant: pr.variant,
    };
    let mut o = [0.0f64; 22];
    let res = catch_unwind(AssertUnwindSafe(|| ctm::simulate(&junc, &params, aa, bb, dd, &mut o)));
    match res {
        Ok(0) => {
            std::ptr::copy_nonoverlapping(o.as_ptr(), out, 22);
            0
        }
        Ok(code) => code,
        Err(_) => 3,
    }
}

/// `free_flow_profile(j, k, horizon)` — writes `horizon` doubles.
///
/// # Safety
/// `j`, `out` must be valid; `out` must hold `horizon` doubles.
#[no_mangle]
pub unsafe extern "C" fn rne_ctm_free_flow_profile(
    j: *const CJunction,
    k: i32,
    horizon: i32,
    out: *mut f64,
) -> i32 {
    if j.is_null() || out.is_null() || horizon < 0 {
        return 1;
    }
    let junc = match make_junction(&*j) {
        Some(x) => x,
        None => return 1,
    };
    let mut buf = vec![0.0f64; horizon as usize];
    let res = catch_unwind(AssertUnwindSafe(|| ctm::free_flow_profile(&junc, k, horizon, &mut buf)));
    match res {
        Ok(0) => {
            std::ptr::copy_nonoverlapping(buf.as_ptr(), out, buf.len());
            0
        }
        Ok(code) => code,
        Err(_) => 3,
    }
}

/// CTM controller `round(x, 9)` parity helper.
#[no_mangle]
pub extern "C" fn rne_round9(x: f64) -> f64 {
    round::round9(x)
}

/// Writes the ABI sizes of the ctypes structs: [CJunction, CSimParams, DualParams, DualOut].
///
/// # Safety
/// `out` must hold four i32 values.
#[no_mangle]
pub unsafe extern "C" fn rne_struct_sizes(out: *mut i32) -> i32 {
    if out.is_null() {
        return 1;
    }
    let v = [
        std::mem::size_of::<CJunction>() as i32,
        std::mem::size_of::<CSimParams>() as i32,
        std::mem::size_of::<DualParams>() as i32,
        std::mem::size_of::<DualOut>() as i32,
    ];
    std::ptr::copy_nonoverlapping(v.as_ptr(), out, 4);
    0
}

/// Dual-lane cellular engine run.  `windows` / `closures` point to `n_* * 2` interleaved
/// i32 `(a, b)` pairs.  `cycles` receives `n_cycles * 10` i64 columns
/// (end_s, exit_S, exit_L, A, B, pocket, outside, receiver, network_out_S, network_out_L)
/// and must hold `cycles_cap * 10` i64s.  Returns 0 on success, non-zero to fall back.
///
/// # Safety
/// All pointers must be valid for the lengths described by the parameters.
#[no_mangle]
pub unsafe extern "C" fn rne_dual_lane_run(
    p: *const DualParams,
    ev_t: *const i32,
    ev_route: *const u8,
    n_events: i32,
    windows: *const i32,
    n_windows: i32,
    closures: *const i32,
    n_closures: i32,
    out: *mut DualOut,
    cycles: *mut i64,
    cycles_cap: i32,
) -> i32 {
    if p.is_null() || out.is_null() || n_events < 0 || n_windows < 0 || n_closures < 0 || cycles_cap < 0 {
        return 1;
    }
    let pr = &*p;
    let ne = n_events as usize;
    if ne > 0 && (ev_t.is_null() || ev_route.is_null()) {
        return 1;
    }
    let ts: &[i32] = if ne == 0 { &[] } else { std::slice::from_raw_parts(ev_t, ne) };
    let routes: &[u8] = if ne == 0 { &[] } else { std::slice::from_raw_parts(ev_route, ne) };
    let nw = n_windows as usize;
    let nc = n_closures as usize;
    if nw > 0 && windows.is_null() {
        return 1;
    }
    if nc > 0 && closures.is_null() {
        return 1;
    }
    let mut wv: Vec<(i32, i32)> = Vec::with_capacity(nw);
    if nw > 0 {
        let raw = std::slice::from_raw_parts(windows, nw * 2);
        for i in 0..nw {
            wv.push((raw[2 * i], raw[2 * i + 1]));
        }
    }
    let mut cv: Vec<(i32, i32)> = Vec::with_capacity(nc);
    if nc > 0 {
        let raw = std::slice::from_raw_parts(closures, nc * 2);
        for i in 0..nc {
            cv.push((raw[2 * i], raw[2 * i + 1]));
        }
    }
    let cap = cycles_cap as usize;
    if cap > 0 && cycles.is_null() {
        return 1;
    }
    let cyc: &mut [i64] = if cap == 0 { &mut [] } else { std::slice::from_raw_parts_mut(cycles, cap * 10) };
    let mut o = DualOut::default();
    let res = catch_unwind(AssertUnwindSafe(|| {
        dual::run(pr, ts, routes, &wv, &cv, &mut o, cyc, cap)
    }));
    match res {
        Ok(0) => {
            std::ptr::write(out, o);
            0
        }
        Ok(code) => code,
        Err(_) => 3,
    }
}
