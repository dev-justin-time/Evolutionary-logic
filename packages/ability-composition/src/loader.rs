//! Dynamic ability loading and versioning.

use std::collections::HashMap;

pub struct AbilityLoader {
    pub loaded: HashMap<String, String>, // name -> version
    pub versions: HashMap<String, Vec<String>>,
}

impl AbilityLoader {
    pub fn new() -> Self { Self { loaded: HashMap::new(), versions: HashMap::new() } }

    pub fn load(&mut self, name: &str, version: &str) -> bool {
        self.loaded.insert(name.to_string(), version.to_string());
        self.versions.entry(name.to_string()).or_default().push(version.to_string());
        true
    }

    pub fn unload(&mut self, name: &str) {
        self.loaded.remove(name);
    }

    pub fn hot_swap(&mut self, name: &str, new_version: &str) -> bool {
        if self.loaded.contains_key(name) {
            self.loaded.insert(name.to_string(), new_version.to_string());
            self.versions.entry(name.to_string()).or_default().push(new_version.to_string());
            return true;
        }
        false
    }

    pub fn rollback(&mut self, name: &str) -> bool {
        if let Some(versions) = self.versions.get(name) {
            if versions.len() >= 2 {
                let prev = versions[versions.len() - 2].clone();
                self.loaded.insert(name.to_string(), prev);
                return true;
            }
        }
        false
    }

    pub fn pinned_version(&self, name: &str) -> Option<String> {
        self.loaded.get(name).cloned()
    }
}

impl Default for AbilityLoader {
    fn default() -> Self { Self::new() }
}
