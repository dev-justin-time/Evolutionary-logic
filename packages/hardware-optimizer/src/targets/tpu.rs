//! TensorFlow Lite TPU target with basic compute helpers.

pub struct TpuTarget {
    pub name: String,
}

impl TpuTarget {
    pub fn new() -> Self {
        Self { name: "tpu".into() }
    }
    pub fn dot(&self, a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x * y).sum()
    }
    pub fn sum(&self, a: &[f64]) -> f64 {
        a.iter().copied().sum()
    }
}

impl Default for TpuTarget {
    fn default() -> Self {
        Self::new()
    }
}