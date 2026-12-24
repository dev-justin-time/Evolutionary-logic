//! NVIDIA CUDA target with basic compute helpers.

pub struct CudaTarget {
    pub name: String,
}

impl CudaTarget {
    pub fn new() -> Self {
        Self { name: "cuda".into() }
    }
    pub fn dot(&self, a: &[f64], b: &[f64]) -> f64 {
        a.iter().zip(b).map(|(x, y)| x * y).sum()
    }
    pub fn sum(&self, a: &[f64]) -> f64 {
        a.iter().copied().sum()
    }
}

impl Default for CudaTarget {
    fn default() -> Self {
        Self::new()
    }
}