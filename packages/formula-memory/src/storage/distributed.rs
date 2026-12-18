//! Multi-node synchronization (placeholder).

use crate::graph::FormulaGraph;

pub struct DistributedStore {
    pub nodes: Vec<String>,
}

impl DistributedStore {
    pub fn new(nodes: Vec<String>) -> Self {
        Self { nodes }
    }

    pub fn sync(&self, _graph: &FormulaGraph) -> Result<(), String> {
        Ok(())
    }
}
