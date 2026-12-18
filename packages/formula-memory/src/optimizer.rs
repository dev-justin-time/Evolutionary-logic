//! Formula performance optimization.

use crate::graph::{FormulaGraph, FormulaId};

pub struct FormulaOptimizer;

impl FormulaOptimizer {
    pub fn new() -> Self {
        Self
    }

    /// Identify nodes with perf_ms above threshold as bottlenecks.
    pub fn bottlenecks(&self, graph: &FormulaGraph, threshold_ms: f64) -> Vec<FormulaId> {
        let mut out = Vec::new();
        if let Some(order) = graph.topological_order() {
            for id in order {
                if let Some(n) = graph.node(&id) {
                    if n.perf_ms > threshold_ms {
                        out.push(id.clone());
                    }
                }
            }
        }
        out
    }

    /// Suggest replacing O(n^2) with O(n log n) if a faster alternative exists (placeholder).
    pub fn suggest_refactor(&self, _graph: &FormulaGraph, id: &FormulaId) -> Option<String> {
        Some(format!("Consider refactoring {} for better performance", id.0))
    }

    /// Increment usage count.
    pub fn record_usage(&self, graph: &mut FormulaGraph, id: &FormulaId) {
        if let Some(n) = graph.node_mut(id) {
            n.usage_count += 1;
        }
    }
}

impl Default for FormulaOptimizer {
    fn default() -> Self {
        Self::new()
    }
}
