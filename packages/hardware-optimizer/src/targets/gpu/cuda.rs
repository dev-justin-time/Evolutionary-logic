//! NVIDIA CUDA target (placeholder).

pub struct CudaTarget;
impl CudaTarget {
    pub fn new() -> Self { Self }
}
impl Default for CudaTarget { fn default() -> Self { Self::new() } }
