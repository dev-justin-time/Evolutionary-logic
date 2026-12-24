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
        self.register_composite_with_refs(name, parts, inputs, outputs, Vec::new(), Vec::new(), Vec::new())
    }

    /// Register a composite formula with cross-references to abilities/blocks/artifacts.
    pub fn register_composite_with_refs(
        &mut self,
        name: &str,
        parts: &[FormulaId],
        inputs: Vec<String>,
        outputs: Vec<String>,
        related_abilities: Vec<String>,
        related_blocks: Vec<String>,
        related_artifacts: Vec<String>,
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
            meta: crate::graph::FormulaMeta {
                related_abilities,
                related_blocks,
                related_artifacts,
                ..crate::graph::FormulaMeta::default()
            },
        };
        self.graph.add_node(node);
        for p in parts {
            let _ = self.graph.add_edge(id.clone(), p.clone());
        }
        id
    }

    /// Generate a mutation composition config (YAML) for a composite formula (config-level evolution).
    pub fn mutation_config(name: &str, parts: &[FormulaId], inputs: &[String], outputs: &[String]) -> String {
        let mut s = String::new();
        s.push_str(&format!("# Generated mutation composition config\nname: \"{}\"\n", name));
        s.push_str("atomic_formulas:\n");
        for p in parts {
            s.push_str(&format!("  - id: \"{}\"\n", p.0));
        }
        s.push_str("inputs:\n");
        for i in inputs {
            s.push_str(&format!("  - {}\n", i));
        }
        s.push_str("outputs:\n");
        for o in outputs {
            s.push_str(&format!("  - {}\n", o));
        }
        s.push_str("execution_flow:\n  - step: 1\n    action: compose\n");
        s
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
