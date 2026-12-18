//! WebGPU/WGSL target.

pub struct WebGpuTarget {
    pub shader: String,
}

impl WebGpuTarget {
    pub fn new() -> Self {
        Self { shader: String::from("// webgpu placeholder") }
    }
    pub fn load_shader(&mut self, wgsl: &str) {
        self.shader = wgsl.to_string();
    }
}

impl Default for WebGpuTarget { fn default() -> Self { Self::new() } }
