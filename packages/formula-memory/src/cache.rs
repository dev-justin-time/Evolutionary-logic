//! Shared-memory cache for compiled formulas.

use std::collections::HashMap;

pub struct FormulaCache {
    store: HashMap<String, String>,
}

impl FormulaCache {
    pub fn new() -> Self {
        Self { store: HashMap::new() }
    }

    pub fn get(&self, key: &str) -> Option<&String> {
        self.store.get(key)
    }

    pub fn put(&mut self, key: String, value: String) {
        self.store.insert(key, value);
    }

    pub fn clear(&mut self) {
        self.store.clear();
    }

    pub fn size(&self) -> usize {
        self.store.len()
    }
}

impl Default for FormulaCache {
    fn default() -> Self {
        Self::new()
    }
}
