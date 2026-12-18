//! Hardware-aware memory management.

pub struct GpuMemoryPool {
    pub capacity: usize,
    pub used: usize,
    buffers: Vec<usize>,
}

impl GpuMemoryPool {
    pub fn new(capacity: usize) -> Self {
        Self { capacity, used: 0, buffers: Vec::new() }
    }

    pub fn allocate(&mut self, size: usize) -> Result<usize, String> {
        if self.used + size > self.capacity {
            return Err("out of GPU memory".into());
        }
        let id = self.buffers.len();
        self.buffers.push(size);
        self.used += size;
        Ok(id)
    }

    pub fn free(&mut self, id: usize) {
        if let Some(size) = self.buffers.get(id).copied() {
            self.used = self.used.saturating_sub(size);
            self.buffers[id] = 0;
        }
    }

    pub fn available(&self) -> usize {
        self.capacity.saturating_sub(self.used)
    }
}
