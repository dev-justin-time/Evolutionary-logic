//! WebGPU/WGSL target.

pub struct WebGpuTarget {
    pub shader: String,
}

impl WebGpuTarget {
    pub fn new() -> Self {
        Self {
            shader: String::from(
                "@group(0) @binding(0) var<storage, read> a: array<f32>;\n\
                 @group(0) @binding(1) var<storage, read> b: array<f32>;\n\
                 @group(0) @binding(2) var<storage, read_write> c: array<f32>;\n\
                 struct Dims { m: u32, n: u32, k: u32, };\n\
                 @group(0) @binding(3) var<uniform> dims: Dims;\n\
                 @compute @workgroup_size(8, 8)\n\
                 fn main(@builtin(global_invocation_id) gid: vec3<u32>) {\n\
                   let row = gid.y;\n\
                   let col = gid.x;\n\
                   if (row >= dims.m || col >= dims.n) { return; }\n\
                   var sum: f32 = 0.0;\n\
                   for (var i: u32 = 0u; i < dims.k; i = i + 1u) {\n\
                     sum = sum + a[row * dims.k + i] * b[i * dims.n + col];\n\
                   }\n\
                   c[row * dims.n + col] = sum;\n\
                 }\n",
            ),
        }
    }

    pub fn load_shader(&mut self, wgsl: &str) {
        self.shader = wgsl.to_string();
    }

    /// Attempt to compile the loaded WGSL shader on an available GPU device.
    /// Returns Ok(()) when the runtime can create an instance, adapter, device
    /// and shader module; otherwise returns an error describing the failure.
    pub fn compile(&self) -> Result<(), String> {
        use futures_executor::block_on;
        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle());
        let adapter = block_on(instance.request_adapter(&wgpu::RequestAdapterOptions {
            power_preference: wgpu::PowerPreference::HighPerformance,
            compatible_surface: None,
            force_fallback_adapter: false,
        }))
        .map_err(|e| format!("no suitable GPU adapter found: {}", e))?;
        let (device, _queue) = block_on(adapter.request_device(&wgpu::DeviceDescriptor::default()))
            .map_err(|e| e.to_string())?;
        let _module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("opentakeoff"),
            source: wgpu::ShaderSource::Wgsl(self.shader.clone().into()),
        });
        Ok(())
    }
}

impl Default for WebGpuTarget {
    fn default() -> Self {
        Self::new()
    }
}
