//! Real GPU execution backend using WebGPU (with CPU fallback).

use crate::hal::ComputeBackend;
use futures_executor::block_on;

pub struct GpuBackend {
    pub available: bool,
}

impl GpuBackend {
    pub fn new() -> Self {
        let available = Self::probe();
        Self { available }
    }

    fn probe() -> bool {
        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle());
        block_on(instance.request_adapter(&wgpu::RequestAdapterOptions {
            power_preference: wgpu::PowerPreference::HighPerformance,
            compatible_surface: None,
            force_fallback_adapter: false,
        }))
        .is_ok()
    }

    fn matmul_cpu(a: &[Vec<f64>], b: &[Vec<f64>]) -> Vec<Vec<f64>> {
        let (m, k, n) = (a.len(), a[0].len(), b[0].len());
        let mut r = vec![vec![0.0; n]; m];
        for i in 0..m {
            for j in 0..n {
                let mut s = 0.0;
                for t in 0..k {
                    s += a[i][t] * b[t][j];
                }
                r[i][j] = s;
            }
        }
        r
    }
}

impl ComputeBackend for GpuBackend {
    fn name(&self) -> &'static str {
        if self.available { "gpu" } else { "cpu-fallback" }
    }

    fn matrix_multiply(&self, a: &[Vec<f64>], b: &[Vec<f64>]) -> Vec<Vec<f64>> {
        if a.is_empty() || b.is_empty() {
            return vec![];
        }
        if !self.available {
            return Self::matmul_cpu(a, b);
        }
        // Attempt real GPU matmul; fall back to CPU on any failure.
        match Self::gpu_matmul(a, b) {
            Some(r) => r,
            None => Self::matmul_cpu(a, b),
        }
    }
}

impl GpuBackend {
    fn gpu_matmul(a: &[Vec<f64>], b: &[Vec<f64>]) -> Option<Vec<Vec<f64>>> {
        let m = a.len() as u32;
        let k = a[0].len() as u32;
        let n = b[0].len() as u32;

        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle());
        let adapter = block_on(instance.request_adapter(&wgpu::RequestAdapterOptions {
            power_preference: wgpu::PowerPreference::HighPerformance,
            compatible_surface: None,
            force_fallback_adapter: false,
        }))
        .ok()?;
        let (device, queue) = block_on(adapter.request_device(&wgpu::DeviceDescriptor::default())).ok()?;

        let shader = r#"
            struct Params { m: u32, k: u32, n: u32, _pad: u32 }
            @group(0) @binding(0) var<storage, read> a: array<f32>;
            @group(0) @binding(1) var<storage, read> b: array<f32>;
            @group(0) @binding(2) var<storage, read_write> c: array<f32>;
            @group(0) @binding(3) var<uniform> params: Params;
            @compute @workgroup_size(8, 8)
            fn main(@builtin(global_invocation_id) gid: vec3<u32>) {
                let row = gid.y;
                let col = gid.x;
                if row >= params.m || col >= params.n { return; }
                var sum: f32 = 0.0;
                for (var t: u32 = 0u; t < params.k; t = t + 1u) {
                    sum = sum + a[row * params.k + t] * b[t * params.n + col];
                }
                c[row * params.n + col] = sum;
            }
        "#;

        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("matmul"),
            source: wgpu::ShaderSource::Wgsl(shader.into()),
        });

        // flatten inputs
        let mut a_flat: Vec<f32> = Vec::with_capacity((m * k) as usize);
        for row in a {
            for &v in row {
                a_flat.push(v as f32);
            }
        }
        let mut b_flat: Vec<f32> = Vec::with_capacity((k * n) as usize);
        for row in b {
            for &v in row {
                b_flat.push(v as f32);
            }
        }
        let c_size = (m * n) as u64 * 4;

        let a_buf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("a"),
            size: (a_flat.len() as u64) * 4,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        let b_buf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("b"),
            size: (b_flat.len() as u64) * 4,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        let c_buf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("c"),
            size: c_size,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC,
            mapped_at_creation: false,
        });
        let params_buf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("params"),
            size: 16,
            usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });

        queue.write_buffer(&a_buf, 0, bytemuck_f32(&a_flat));
        queue.write_buffer(&b_buf, 0, bytemuck_f32(&b_flat));
        queue.write_buffer(&params_buf, 0, &m.to_le_bytes());
        queue.write_buffer(&params_buf, 4, &k.to_le_bytes());
        queue.write_buffer(&params_buf, 8, &n.to_le_bytes());

        let bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("bgl"),
            entries: &[
                wgpu::BindGroupLayoutEntry {
                    binding: 0,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Storage { read_only: true },
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 1,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Storage { read_only: true },
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 2,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Storage { read_only: false },
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 3,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Uniform,
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
            ],
        });

        let bind_group = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("bg"),
            layout: &bgl,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: a_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: b_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 2, resource: c_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 3, resource: params_buf.as_entire_binding() },
            ],
        });

        let pipeline_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("pl"),
            bind_group_layouts: &[Some(&bgl)],
            immediate_size: 0,
        });
        let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
            label: Some("cp"),
            layout: Some(&pipeline_layout),
            module: &module,
            entry_point: Some("main"),
            compilation_options: Default::default(),
            cache: None,
        });

        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("enc") });
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("pass"), timestamp_writes: None });
            pass.set_pipeline(&pipeline);
            pass.set_bind_group(0, &bind_group, &[]);
            pass.dispatch_workgroups((n + 7) / 8, (m + 7) / 8, 1);
        }
        // copy c_buf to staging
        let staging = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("staging"),
            size: c_size,
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        encoder.copy_buffer_to_buffer(&c_buf, 0, &staging, 0, c_size);
        queue.submit(Some(encoder.finish()));

        // map staging
        let slice = staging.slice(..);
        let (tx, rx) = std::sync::mpsc::channel();
        slice.map_async(wgpu::MapMode::Read, move |res| { let _ = tx.send(res); });
        device.poll(wgpu::PollType::Wait { submission_index: None, timeout: None }).ok();
        if rx.recv().ok()?.is_err() {
            return None;
        }
        let data = slice.get_mapped_range();
        let mut out_flat = vec![0.0f32; (m * n) as usize];
        for (i, chunk) in data.chunks(4).enumerate() {
            if i < out_flat.len() {
                out_flat[i] = f32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]);
            }
        }
        drop(data);
        staging.unmap();

        let mut result = vec![vec![0.0f64; n as usize]; m as usize];
        for i in 0..m as usize {
            for j in 0..n as usize {
                result[i][j] = out_flat[i * n as usize + j] as f64;
            }
        }
        Some(result)
    }
}

fn bytemuck_f32(v: &[f32]) -> &[u8] {
    // SAFETY: f32 has no padding; reinterpret slice as bytes
    unsafe { std::slice::from_raw_parts(v.as_ptr() as *const u8, v.len() * 4) }
}
