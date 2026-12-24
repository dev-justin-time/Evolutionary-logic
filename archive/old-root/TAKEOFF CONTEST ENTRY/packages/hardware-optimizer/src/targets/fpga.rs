//! FPGA target with basic compute helpers.

pub struct FpgaTarget {
    pub name: String,
}

impl FpgaTarget {
    pub fn new() -> Self {
        Self { name: "fpga".into() }
    }
    pub fn dot(&self, a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x * y).sum()
    }
    pub fn sum(&self, a: &[f64]) -> f64 {
        a.iter().copied().sum()
    }
}

impl Default for FpgaTarget {
    fn default() -> Self {
        Self::new()
    }
}