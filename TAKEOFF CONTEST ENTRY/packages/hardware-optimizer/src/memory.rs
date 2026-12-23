//! Hardware-aware memory management.

pub struct KernelCache {
    pub entries: std::collections::HashMap<String, String>,
}

impl KernelCache {
    pub fn new() -> Self {
        Self { entries: std::collections::HashMap::new() }
    }
    pub fn get(&self, key: &str) -> Option<&String> {
        self.entries.get(key)
    }
    pub fn put(&mut self, key: String, value: String) {
        self.entries.insert(key, value);
    }
}

impl Default for KernelCache {
    fn default() -> Self {
        Self::new()
    }
}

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
