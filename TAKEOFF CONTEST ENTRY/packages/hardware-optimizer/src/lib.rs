//! hardware-optimizer crate.
//!

pub mod compiler;
pub mod fusion;
pub mod gpu_backend;
pub mod hal;
pub mod memory;
pub mod profiler;
pub mod recommendation;
pub mod targets;
pub mod tiling;

#[cfg(test)]
mod tests {
    use crate::hal::{Hal, HardwareTarget};
    use crate::targets::cpu::CpuTarget;

    #[test]
    fn hal_selects_cpu_small() {
        let hal = Hal::new(false);
        assert_eq!(hal.select_target(10, false), HardwareTarget::Cpu);
    }

    #[test]
    fn cpu_dot() {
        let c = CpuTarget::new();
        assert!((c.dot(&[1.0, 2.0], &[3.0, 4.0]) - 11.0).abs() < 1e-9);
    }
}
