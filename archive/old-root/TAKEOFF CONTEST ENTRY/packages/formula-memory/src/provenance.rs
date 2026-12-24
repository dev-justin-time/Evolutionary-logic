//! Provenance tracking and versioning.

use crate::graph::FormulaId;
use std::collections::VecDeque;

#[derive(Debug, Clone)]
pub struct ProvenanceRecord {
    pub formula_id: FormulaId,
    pub creator: String,
    pub created_at: u64,
    pub task_context: String,
    pub parent: Option<FormulaId>,
    pub version: u32,
}

pub struct ProvenanceTracker {
    records: VecDeque<ProvenanceRecord>,
}

impl ProvenanceTracker {
    pub fn new() -> Self {
        Self { records: VecDeque::new() }
    }

    pub fn record_creation(&mut self, formula_id: FormulaId, creator: &str, task: &str, parent: Option<FormulaId>) {
        let version = self
            .records
            .iter()
            .filter(|r| r.formula_id == formula_id)
            .count() as u32
            + 1;
        self.records.push_back(ProvenanceRecord {
            formula_id,
            creator: creator.to_string(),
            created_at: 0,
            task_context: task.to_string(),
            parent,
            version,
        });
    }

    pub fn history(&self, id: &FormulaId) -> Vec<ProvenanceRecord> {
        self.records.iter().filter(|r| &r.formula_id == id).cloned().collect()
    }

    pub fn latest_version(&self, id: &FormulaId) -> u32 {
        self.history(id).iter().map(|r| r.version).max().unwrap_or(0)
    }
}

impl Default for ProvenanceTracker {
    fn default() -> Self {
        Self::new()
    }
}
