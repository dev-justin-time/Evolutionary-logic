//! Hardware abstraction layer: runtime selection of CPU/GPU/TPU/FPGA.

use crate::traits::BlockError;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum HardwareTarget {
    Cpu,
    Gpu,
    Tpu,
    Fpga,
}

/// Runtime profiler input used to select a target.
#[derive(Debug, Clone)]
pub struct Workload {
    pub data_size: usize,
    pub is_ml: bool,
    pub gpu_available: bool,
    pub tpu_available: bool,
}

impl Workload {
    pub fn select_target(&self) -> HardwareTarget {
        if self.is_ml && self.tpu_available {
            return HardwareTarget::Tpu;
        }
        if self.data_size > 10_000 && self.gpu_available {
            return HardwareTarget::Gpu;
        }
        HardwareTarget::Cpu
    }
}

/// Accelerator manager with fallback chain.
pub struct Accelerator {
    pub gpu_available: bool,
    pub tpu_available: bool,
}

impl Accelerator {
    pub fn new(gpu_available: bool, tpu_available: bool) -> Self {
        Self {
            gpu_available,
            tpu_available,
        }
    }

    pub fn select(&self, data_size: usize, is_ml: bool) -> HardwareTarget {
        let w = Workload {
            data_size,
            is_ml,
            gpu_available: self.gpu_available,
            tpu_available: self.tpu_available,
        };
        w.select_target()
    }

    /// Execute with fallback: try preferred, fall back to CPU on error.
    pub fn execute_with_fallback<F, G>(
        &self,
        preferred: HardwareTarget,
        primary: F,
        fallback: G,
    ) -> Result<String, BlockError>
    where
        F: FnOnce() -> Result<String, BlockError>,
        G: FnOnce() -> Result<String, BlockError>,
    {
        match preferred {
            HardwareTarget::Cpu => fallback(),
            _ => primary().or_else(|_| fallback()),
        }
    }
}
