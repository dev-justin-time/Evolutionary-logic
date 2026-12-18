//! Atomic formula definitions.

use crate::graph::{FormulaId, FormulaNode};

#[derive(Debug, Clone)]
pub struct AtomicFormula {
    pub id: FormulaId,
    pub name: String,
    pub description: String,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
    pub expression: String,
}

impl AtomicFormula {
    pub fn new(name: &str, description: &str, inputs: Vec<String>, outputs: Vec<String>, expression: &str) -> Self {
        Self {
            id: FormulaId(format!("atomic:{}", name)),
            name: name.to_string(),
            description: description.to_string(),
            inputs,
            outputs,
            expression: expression.to_string(),
        }
    }

    pub fn to_node(&self) -> FormulaNode {
        FormulaNode {
            id: self.id.clone(),
            name: self.name.clone(),
            description: self.description.clone(),
            inputs: self.inputs.clone(),
            outputs: self.outputs.clone(),
            usage_count: 0,
            perf_ms: 0.0,
        }
    }

    /// Evaluate a simple numeric expression of form "a + b" etc. (placeholder).
    pub fn evaluate(&self, args: &[f64]) -> Option<f64> {
        // Support basic binary ops in expression string.
        let expr = self.expression.trim();
        if expr.contains('+') {
            let parts: Vec<&str> = expr.split('+').collect();
            if parts.len() == 2 {
                // try parse constants; if args provided use first two
                if args.len() >= 2 {
                    return Some(args[0] + args[1]);
                }
            }
        }
        if expr.contains('*') {
            if args.len() >= 2 {
                return Some(args[0] * args[1]);
            }
        }
        None
    }
}

/// Pre-built atomic formulas.
pub fn builtin_atomics() -> Vec<AtomicFormula> {
    vec![
        AtomicFormula::new("shoelace_area", "Signed area via shoelace", vec!["polygon".into()], vec!["area".into()], "sum(x_i*y_{i+1} - x_{i+1}*y_i)/2"),
        AtomicFormula::new("abs_value", "Absolute value", vec!["value".into()], vec!["abs".into()], "abs(value)"),
        AtomicFormula::new("perimeter", "Polygon perimeter", vec!["polygon".into()], vec!["perimeter".into()], "sum(edge_lengths)"),
        AtomicFormula::new("wall_area", "Wall area = perimeter*height - openings", vec!["perimeter".into(), "height".into(), "openings".into()], vec!["area".into()], "perimeter*height-openings"),
    ]
}
