//! std-only Rust hot-path kernels for RNE-2027 (T2 spatial traffic dynamics).
//!
//! Built as a `cdylib` and loaded from Python through `research/t2/rne_kernels.py`
//! (ctypes); `RNE_KERNELS=0` keeps the pure-Python paths.  No external crates.

mod mt;
mod round;

/// CTM controller `round(x, 9)` parity helper.
#[no_mangle]
pub extern "C" fn rne_round9(x: f64) -> f64 {
    round::round9(x)
}
