//! Kernel fusion optimizer.

#[derive(Debug, Clone)]
pub struct BlockOp {
    pub name: String,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
}

pub struct FusionOptimizer;

impl FusionOptimizer {
    pub fn new() -> Self { Self }

    /// Find adjacent ops where output of first feeds input of second.
    pub fn find_fusions(&self, ops: &[BlockOp]) -> Vec<(usize, usize)> {
        let mut out = Vec::new();
        for i in 0..ops.len().saturating_sub(1) {
            let a = &ops[i];
            let b = &ops[i + 1];
            if a.outputs.iter().any(|o| b.inputs.contains(o)) {
                out.push((i, i + 1));
            }
        }
        out
    }

    /// Generate a fused kernel name.
    pub fn fuse_name(&self, a: &str, b: &str) -> String {
        format!("{}_{}", a, b)
    }
}

impl Default for FusionOptimizer {
    fn default() -> Self { Self::new() }
}
