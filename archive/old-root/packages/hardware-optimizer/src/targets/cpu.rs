//! Optimized CPU implementations.

pub struct CpuTarget;

impl CpuTarget {
    pub fn new() -> Self { Self }
    pub fn dot(&self, a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x * y).sum()
    }
}

impl Default for CpuTarget { fn default() -> Self { Self::new() } }
