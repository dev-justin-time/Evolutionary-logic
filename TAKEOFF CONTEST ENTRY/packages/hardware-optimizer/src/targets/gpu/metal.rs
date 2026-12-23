//! Apple Metal target with basic compute helpers.

pub struct MetalTarget {
    pub name: String,
}

impl MetalTarget {
    pub fn new() -> Self {
        Self { name: "metal".into() }
    }
    pub fn dot(&self, a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x * y).sum()
    }
    pub fn sum(&self, a: &[f64]) -> f64 {
        a.iter().copied().sum()
    }
}

impl Default for MetalTarget {
    fn default() -> Self {
        Self::new()
    }
}