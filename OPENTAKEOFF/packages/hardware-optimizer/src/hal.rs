//! Hardware abstraction layer.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum HardwareTarget {
    Cpu,
    Gpu,
    Tpu,
    Fpga,
}

pub trait ComputeBackend {
    fn name(&self) -> &'static str;
    fn matrix_multiply(&self, a: &[Vec<f64>], b: &[Vec<f64>]) -> Vec<Vec<f64>>;
}

pub struct CpuBackend;
impl ComputeBackend for CpuBackend {
    fn name(&self) -> &'static str { "cpu" }
    fn matrix_multiply(&self, a: &[Vec<f64>], b: &[Vec<f64>]) -> Vec<Vec<f64>> {
        let (m, k, n) = (a.len(), a[0].len(), b[0].len());
        let mut r = vec![vec![0.0; n]; m];
        for i in 0..m {
            for j in 0..n {
                let mut s = 0.0;
                for t in 0..k { s += a[i][t] * b[t][j]; }
                r[i][j] = s;
            }
        }
        r
    }
}

pub struct Hal {
    pub gpu_available: bool,
    pub tpu_available: bool,
}

impl Hal {
    pub fn new(gpu_available: bool) -> Self { Self { gpu_available, tpu_available: false } }
    pub fn new_with(gpu_available: bool, tpu_available: bool) -> Self { Self { gpu_available, tpu_available } }

    pub fn select_target(&self, data_size: usize, is_ml: bool) -> HardwareTarget {
        if is_ml && self.tpu_available { return HardwareTarget::Tpu; }
        if data_size > 10_000 && self.gpu_available { return HardwareTarget::Gpu; }
        HardwareTarget::Cpu
    }

    pub fn backend(&self, target: HardwareTarget) -> Box<dyn ComputeBackend> {
        match target {
            HardwareTarget::Gpu => Box::new(crate::gpu_backend::GpuBackend::new()),
            _ => Box::new(CpuBackend),
        }
    }
}
