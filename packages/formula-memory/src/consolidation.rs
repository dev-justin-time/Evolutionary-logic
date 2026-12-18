//! Memory consolidation: merge, prune, compress.

use crate::graph::{FormulaGraph, FormulaId};

pub struct Consolidator;

impl Consolidator {
    pub fn new() -> Self {
        Self
    }

    /// Prune nodes with usage_count below min_usage (removes them from graph).
    pub fn prune(&self, graph: &mut FormulaGraph, min_usage: u64) {
        let _ = graph.prune_unused(min_usage);
    }

    /// Merge duplicate formulas by name: keep first, mark others deprecated.
    pub fn merge_duplicates(&self, graph: &mut FormulaGraph) -> Vec<(FormulaId, FormulaId)> {
        let mut seen: std::collections::HashMap<String, FormulaId> = std::collections::HashMap::new();
        let mut merges = Vec::new();
        if let Some(order) = graph.topological_order() {
            for id in order {
                if let Some(node) = graph.node(&id) {
                    let name = node.name.clone();
                    if let Some(existing) = seen.get(&name) {
                        merges.push((id.clone(), existing.clone()));
                    } else {
                        seen.insert(name, id.clone());
                    }
                }
            }
        }
        merges
    }

    /// Decay usage: reduce perf weighting for stale formulas (placeholder).
    pub fn decay(&self, graph: &mut FormulaGraph, factor: f64) {
        if let Some(order) = graph.topological_order() {
            for id in order {
                if let Some(node) = graph.node_mut(&id) {
                    node.perf_ms *= factor;
                }
            }
        }
    }
}

impl Default for Consolidator {
    fn default() -> Self {
        Self::new()
    }
}
