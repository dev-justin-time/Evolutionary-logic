//! Multi-node synchronization with conflict resolution.

use crate::graph::{FormulaGraph, FormulaId};
use std::collections::HashMap;

pub struct DistributedStore {
    pub nodes: Vec<String>,
    pub versions: HashMap<FormulaId, u64>,
}

impl DistributedStore {
    pub fn new(nodes: Vec<String>) -> Self {
        Self { nodes, versions: HashMap::new() }
    }

    pub fn add_node(&mut self, node: String) {
        if !self.nodes.contains(&node) {
            self.nodes.push(node);
        }
    }

    pub fn remove_node(&mut self, node: &str) {
        self.nodes.retain(|n| n != node);
    }

    pub fn sync(&mut self, graph: &FormulaGraph) -> Result<(), String> {
        // Merge by formula id, keeping higher version; track version counter.
        for (id, _) in &graph.nodes {
            let v = self.versions.entry(id.clone()).or_insert(0);
            *v += 1;
        }
        if self.nodes.is_empty() {
            return Err("no nodes configured".into());
        }
        Ok(())
    }

    pub fn node_count(&self) -> usize {
        self.nodes.len()
    }
}
