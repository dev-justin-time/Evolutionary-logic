//! Formula composition engine.

use crate::atomic::AtomicFormula;
use crate::graph::{FormulaGraph, FormulaId, FormulaNode};
use std::collections::HashSet;

/// Compose a new formula from atomic formulas based on required outputs.
pub struct FormulaComposer {
    pub graph: FormulaGraph,
}

impl FormulaComposer {
    pub fn new(graph: FormulaGraph) -> Self {
        Self { graph }
    }

    /// Check input/output compatibility between two formulas.
    pub fn compatible(&self, a: &FormulaNode, b: &FormulaNode) -> bool {
        // b can follow a if a.outputs intersect b.inputs
        a.outputs.iter().any(|o| b.inputs.contains(o))
    }

    /// Find a composition path (list of formula ids) from inputs to desired output.
    pub fn compose_path(&self, start: &FormulaId, goal_output: &str) -> Option<Vec<FormulaId>> {
        // BFS over graph, tracking last output; stop when a node outputs goal.
        let mut visited = HashSet::new();
        let mut q = std::collections::VecDeque::new();
        q.push_back((start.clone(), vec![start.clone()]));
        visited.insert(start.clone());
        while let Some((cur, path)) = q.pop_front() {
            if let Some(node) = self.graph.node(&cur) {
                if node.outputs.iter().any(|o| o == goal_output) {
                    return Some(path);
                }
            }
            for dep in self.graph.neighbors(&cur) {
                if visited.insert(dep.clone()) {
                    let mut np = path.clone();
                    np.push(dep.clone());
                    q.push_back((dep.clone(), np));
                }
            }
        }
        None
    }

    /// Register a composite formula into the graph.
    pub fn register_composite(
        &mut self,
        name: &str,
        parts: &[FormulaId],
        inputs: Vec<String>,
        outputs: Vec<String>,
    ) -> FormulaId {
        let id = FormulaId(format!("composite:{}", name));
        let node = FormulaNode {
            id: id.clone(),
            name: name.to_string(),
            description: format!("Composed from {:?}", parts),
            inputs,
            outputs,
            usage_count: 0,
            perf_ms: 0.0,
            meta: crate::graph::FormulaMeta::default(),
        };
        self.graph.add_node(node);
        for p in parts {
            let _ = self.graph.add_edge(id.clone(), p.clone());
        }
        id
    }
}

/// Convenience: build graph from atomics.
pub fn graph_from_atomics(atomics: &[AtomicFormula]) -> FormulaGraph {
    let mut g = FormulaGraph::new();
    for a in atomics {
        g.add_node(a.to_node());
    }
    g
}
