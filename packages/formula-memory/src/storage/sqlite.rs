//! Local persistent storage (placeholder, no actual SQLite dependency).

use crate::graph::FormulaGraph;

pub struct SqliteStore {
    pub path: String,
}

impl SqliteStore {
    pub fn new(path: &str) -> Self {
        Self { path: path.to_string() }
    }

    pub fn save(&self, _graph: &FormulaGraph) -> Result<(), String> {
        // Placeholder: serialize would go here.
        Ok(())
    }

    pub fn load(&self) -> Result<FormulaGraph, String> {
        Ok(FormulaGraph::new())
    }
}
