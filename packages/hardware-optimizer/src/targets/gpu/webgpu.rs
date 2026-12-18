//! WebGPU/WGSL target.

pub struct WebGpuTarget {
    pub shader: String,
}

impl WebGpuTarget {
    pub fn new() -> Self {
        Self {
            shader: String::from("// webgpu placeholder"),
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
