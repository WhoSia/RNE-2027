//! Python-compatible MT19937 for `random.Random(seed)` (CPython `_randommodule.c`).
//!
//! The dual-lane engine draws `rng.random()` from `random.Random(seed + 193)` for every
//! non-left arrival to decide lane A vs B.  To keep the kernel bit-exact with the pure
//! Python run, this is a straight port of CPython's `init_by_array` seeding (integer keys
//! are split into 32-bit little-endian chunks of the absolute value), the standard
//! MT19937 twist, and `genrand_res53` (`random()`).

const N: usize = 624;
const M: usize = 397;
const MATRIX_A: u32 = 0x9908_b0df;
const UPPER_MASK: u32 = 0x8000_0000;
const LOWER_MASK: u32 = 0x7fff_ffff;

pub struct PyRandom {
    mt: [u32; N],
    index: usize,
}

impl PyRandom {
    /// Equivalent of `random.Random(seed)` for an integer seed.
    pub fn new(seed: i64) -> Self {
        let mut r = PyRandom { mt: [0; N], index: N };
        let n: u128 = if seed < 0 { (-(seed as i128)) as u128 } else { seed as u128 };
        let mut key: Vec<u32> = Vec::new();
        if n == 0 {
            key.push(0);
        } else {
            let mut v = n;
            while v > 0 {
                key.push((v & 0xffff_ffff) as u32);
                v >>= 32;
            }
        }
        r.init_by_array(&key);
        r
    }

    fn init_genrand(&mut self, s: u32) {
        self.mt[0] = s;
        for i in 1..N {
            let prev = self.mt[i - 1];
            self.mt[i] = 1_812_433_253u32
                .wrapping_mul(prev ^ (prev >> 30))
                .wrapping_add(i as u32);
        }
        self.index = N;
    }

    fn init_by_array(&mut self, key: &[u32]) {
        self.init_genrand(19650218);
        let mut i: usize = 1;
        let mut j: usize = 0;
        let mut k = if N > key.len() { N } else { key.len() };
        while k > 0 {
            let prev = self.mt[i - 1];
            let x = (self.mt[i] ^ (prev ^ (prev >> 30)).wrapping_mul(1_664_525))
                .wrapping_add(key[j])
                .wrapping_add(j as u32);
            self.mt[i] = x;
            i += 1;
            j += 1;
            if i >= N {
                self.mt[0] = self.mt[N - 1];
                i = 1;
            }
            if j >= key.len() {
                j = 0;
            }
            k -= 1;
        }
        let mut k2 = N - 1;
        while k2 > 0 {
            let prev = self.mt[i - 1];
            let x = (self.mt[i] ^ (prev ^ (prev >> 30)).wrapping_mul(1_566_083_941))
                .wrapping_sub(i as u32);
            self.mt[i] = x;
            i += 1;
            if i >= N {
                self.mt[0] = self.mt[N - 1];
                i = 1;
            }
            k2 -= 1;
        }
        self.mt[0] = 0x8000_0000;
    }

    fn twist(&mut self) {
        for i in 0..N {
            let y = (self.mt[i] & UPPER_MASK) | (self.mt[(i + 1) % N] & LOWER_MASK);
            let mag = if y & 1 != 0 { MATRIX_A } else { 0 };
            self.mt[i] = self.mt[(i + M) % N] ^ (y >> 1) ^ mag;
        }
        self.index = 0;
    }

    fn next_u32(&mut self) -> u32 {
        if self.index >= N {
            self.twist();
        }
        let mut y = self.mt[self.index];
        self.index += 1;
        y ^= y >> 11;
        y ^= (y << 7) & 0x9d2c_5680;
        y ^= (y << 15) & 0xefc6_0000;
        y ^= y >> 18;
        y
    }

    /// `random.Random.random()`: 53-bit float from two 32-bit draws.
    pub fn random(&mut self) -> f64 {
        let a = (self.next_u32() >> 5) as f64;
        let b = (self.next_u32() >> 6) as f64;
        (a * 67108864.0 + b) * (1.0 / 9007199254740992.0)
    }
}

#[cfg(test)]
mod tests {
    use super::PyRandom;

    fn bits(x: f64) -> u64 {
        x.to_bits()
    }

    #[test]
    fn python_random_matches_cpython_streams() {
        // random.Random(seed).random() from CPython 3.12, as f64 bit patterns.
        let cases: [(i64, [u64; 3]); 7] = [
            (0, [0x3feb0580f98a7dbe, 0x3fe84129978f9c1a, 0x3fdaeaa51052e978]),
            (1, [0x3fc132d8f91b7584, 0x3feb1e2d5b3584f8, 0x3fe870d778409f13]),
            (193, [0x3fe1fa34cdd8e873, 0x3fec5b7687b9d4f6, 0x3fe86e2e04b156ad]),
            (196, [0x3fe4c7e15a07a594, 0x3fe6c11816983cff, 0x3fe6d0d4581dced6]),
            (3493, [0x3f900fa1de848d20, 0x3fd98fb94bfe3930, 0x3fcc76868da45a2c]),
            (4294967301, [0x3fc4218067c49768, 0x3fd21442cf1e9172, 0x3fe357affb575f81]),
            (1099511640121, [0x3fd3dcf982cb56aa, 0x3fbd69a2201fed28, 0x3fe1133e688e691c]),
        ];
        for (seed, want) in cases {
            let mut r = PyRandom::new(seed);
            for &w in &want {
                assert_eq!(bits(r.random()), w, "seed {seed}");
            }
        }
    }

    #[test]
    fn long_stream_stays_in_range_across_twists() {
        let mut r = PyRandom::new(2027);
        let mut last = 0.0;
        for i in 0..2000 {
            let x = r.random();
            assert!((0.0..1.0).contains(&x), "draw {i} out of range: {x}");
            assert_ne!(bits(x), bits(last));
            last = x;
        }
    }
}
