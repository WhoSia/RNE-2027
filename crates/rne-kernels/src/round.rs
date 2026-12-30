//! Python-compatible `round(x, 9)` for the CTM controller's weight tie key.

/// `round(x, 9)` as CPython computes it for a finite float: the exact binary value is
/// rounded to nine decimal places (ties to even) and converted back to the nearest f64.
/// Rust's `{:.9}` formatting performs that correctly rounded decimal conversion and
/// `str::parse::<f64>()` rounds the decimal back to the nearest double, which matches
/// CPython's `_Py_dg_dtoa` + `strtod` round trip for the values the simulator produces.
#[inline]
pub fn round9(x: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return x;
    }
    match format!("{:.9}", x).parse::<f64>() {
        Ok(v) => v,
        Err(_) => x,
    }
}

#[cfg(test)]
mod tests {
    use super::round9;

    #[test]
    fn round9_matches_python_rounding() {
        // round(x, 9) from CPython 3.12, as f64 bit patterns.
        let cases: [(u64, u64); 15] = [
            (0x0, 0x0),
            (0x3ff0000000000000, 0x3ff0000000000000),
            (0x3fbf9add395f24dc, 0x3fbf9add3739635f),
            (0x3ff0000000225c18, 0x3ff000000044b830),
            (0x3fe000000044b82f, 0x3fe0000000000000),
            (0x40fe2401f9add395, 0x40fe2401f9add374),
            (0x40fe2401f9add397, 0x40fe2401f9add3b8),
            (0x4008000000112e0c, 0x4008000000225c18),
            (0x4010000000089706, 0x4010000000112e0c),
            (0x4000000000112e0c, 0x4000000000225c18),
            (0x3e012e0be826d695, 0x3e112e0be826d695),
            (0x3e19c511dc3a41df, 0x3e112e0be826d695),
            (0x3ddb7cdfd9d7bdbb, 0x0),
            (0x3e112e0be826d695, 0x3e112e0be826d695),
            (0x40934a4584fd109e, 0x40934a4584fd1935),
        ];
        for (x, want) in cases {
            let got = round9(f64::from_bits(x));
            assert_eq!(got.to_bits(), want, "round9({})", f64::from_bits(x));
        }
    }
}
