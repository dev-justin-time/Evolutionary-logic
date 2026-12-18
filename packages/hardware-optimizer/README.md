# hardware-optimizer

Rust crate. Muscle layer: hardware target selection and acceleration (CPU/GPU/TPU/FPGA).

Bio role: Muscle. See root README.md and MANIFEST.md.

Structure: `src/hal.rs`, `profiler.rs`, `tiling.rs`, `fusion.rs`, `memory.rs`, `compiler.rs`, `recommendation.rs`, `targets/`. Plus `shaders/` and `benchmarks/`. Related algorithms: ALGO-RENDER-003 (RBF splatting), ALGO-RENDER-004 (Hi-Z culling).

Build: `cargo build` then `cargo test` in this folder.