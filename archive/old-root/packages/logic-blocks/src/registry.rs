//! Block marketplace, versioning and dependency resolution.

use crate::traits::{BlockCategory, BlockHandle, LogicBlock, Metadata, Version};
use std::collections::{BTreeMap, HashMap};

/// A published block record.
#[derive(Debug, Clone)]
pub struct BlockRecord {
    pub metadata: Metadata,
    pub description: String,
    pub benchmarks: BTreeMap<String, f64>,
    pub use_cases: Vec<String>,
    pub rating: f64,
    pub downloads: u64,
}

/// Registry storing all available blocks keyed by block id.
#[derive(Default)]
pub struct BlockRegistry {
    blocks: HashMap<String, BlockHandle>,
    records: HashMap<String, BlockRecord>,
    /// version history: name -> list of versions
    versions: HashMap<String, Vec<Version>>,
}

impl BlockRegistry {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn register<B: LogicBlock + 'static>(&mut self, block: B) {
        let meta = block.metadata();
        let id = format!("{}@{}", meta.name, meta.version);
        self.versions
            .entry(meta.name.clone())
            .or_default()
            .push(meta.version.clone());
        self.records.insert(
            id.clone(),
            BlockRecord {
                metadata: meta.clone(),
                description: meta.description.clone(),
                benchmarks: BTreeMap::new(),
                use_cases: Vec::new(),
                rating: 0.0,
                downloads: 0,
            },
        );
        self.blocks.insert(id, Box::new(block));
    }

    pub fn get(&self, id: &str) -> Option<&dyn LogicBlock> {
        self.blocks.get(id).map(|b| b.as_ref())
    }

    pub fn contains(&self, id: &str) -> bool {
        self.blocks.contains_key(id)
    }

    pub fn list(&self) -> Vec<String> {
        let mut ids: Vec<String> = self.blocks.keys().cloned().collect();
        ids.sort();
        ids
    }

    pub fn list_by_category(&self, category: BlockCategory) -> Vec<String> {
        self.records
            .iter()
            .filter(|(_, r)| r.metadata.category == category)
            .map(|(id, _)| id.clone())
            .collect()
    }

    pub fn record(&self, id: &str) -> Option<&BlockRecord> {
        self.records.get(id)
    }

    pub fn record_mut(&mut self, id: &str) -> Option<&mut BlockRecord> {
        self.records.get_mut(id)
    }

    pub fn versions_of(&self, name: &str) -> Vec<Version> {
        self.versions.get(name).cloned().unwrap_or_default()
    }

    /// Dependency resolution: given a list of block ids, return sorted unique ids.
    pub fn resolve_dependencies(&self, ids: &[String]) -> Vec<String> {
        let mut out: Vec<String> = ids.to_vec();
        out.sort();
        out.dedup();
        out
    }

    pub fn rate(&mut self, id: &str, rating: f64) {
        if let Some(r) = self.records.get_mut(id) {
            r.rating = (r.rating + rating) / 2.0;
        }
    }
}
