//! TensorFlow Lite TPU target (placeholder).

pub struct TpuTarget;
impl TpuTarget {
    pub fn new() -> Self { Self }
}
impl Default for TpuTarget { fn default() -> Self { Self::new() } }
