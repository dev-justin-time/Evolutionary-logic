//! Dynamic JIT compilation cache.

use std::collections::HashMap;

pub struct KernelCache {
    cache: HashMap<String, String>,
}

impl KernelCache {
    pub fn new() -> Self { Self { cache: HashMap::new() } }

    pub fn get(&self, key: &str) -> Option<&String> {
        self.cache.get(key)
    }

    pub fn compile(&mut self, key: &str, source: String) -> String {
        self.cache.insert(key.to_string(), source.clone());
        source
    }

    pub fn has(&self, key: &str) -> bool {
        self.cache.contains_key(key)
    }

    pub fn size(&self) -> usize {
        self.cache.len()
    }
}

impl Default for KernelCache {
    fn default() -> Self { Self::new() }
}
