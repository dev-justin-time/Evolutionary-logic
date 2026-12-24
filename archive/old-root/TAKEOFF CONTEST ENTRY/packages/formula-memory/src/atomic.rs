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
            meta: crate::graph::FormulaMeta {
                taxonomy: vec!["Atomic".into()],
                computational_role: "atomic formula".into(),
                ..crate::graph::FormulaMeta::default()
            },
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
        if expr.contains('/') {
            if args.len() >= 2 && args[1] != 0.0 {
                return Some(args[0] / args[1]);
            }
        }
        if expr.contains('-') {
            if args.len() >= 2 {
                return Some(args[0] - args[1]);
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
        // High-value algorithms (security + pattern recognition + analytics)
        AtomicFormula::new("zscore_anomaly", "Z-score anomaly detection for security metrics", vec!["value".into(), "mean".into(), "stddev".into()], vec!["zscore".into()], "(value-mean)/stddev"),
        AtomicFormula::new("cosine_similarity", "Cosine similarity for pattern recognition", vec!["a".into(), "b".into()], vec!["similarity".into()], "dot(a,b)/(norm(a)*norm(b))"),
        AtomicFormula::new("shannon_entropy", "Shannon entropy for information content", vec!["probabilities".into()], vec!["entropy".into()], "-sum(p*log2(p))"),
        AtomicFormula::new("hmac_sha256", "HMAC-SHA256 message authentication", vec!["key".into(), "message".into()], vec!["mac".into()], "hmac_sha256(key,message)"),
        AtomicFormula::new("exponential_moving_avg", "Exponential moving average for trend detection", vec!["value".into(), "prev_ema".into(), "alpha".into()], vec!["ema".into()], "alpha*value+(1-alpha)*prev_ema"),
        AtomicFormula::new("jaccard_similarity", "Jaccard similarity for set comparison", vec!["set_a".into(), "set_b".into()], vec!["jaccard".into()], "intersection/union"),
        AtomicFormula::new("topological_void_count", "Count topological voids (Betti-2 proxy)", vec!["simplicial_complex".into()], vec!["voids".into()], "betti_2"),
        AtomicFormula::new("reaction_diffusion_step", "Gray-Scott reaction-diffusion update", vec!["u".into(), "v".into(), "du".into(), "dv".into(), "f".into(), "k".into()], vec!["u_next".into(), "v_next".into()], "u+du*laplacian(u)-u*v*v+f*(1-u); v+dv*laplacian(v)+u*v*v-(f+k)*v"),
    ]
}

/// High-value algorithm catalog (security + pattern recognition + analytics).
pub fn high_value_atomics() -> Vec<AtomicFormula> {
    builtin_atomics()
        .into_iter()
        .filter(|a| matches!(a.name.as_str(), "zscore_anomaly" | "cosine_similarity" | "shannon_entropy" | "hmac_sha256" | "exponential_moving_avg" | "jaccard_similarity" | "topological_void_count" | "reaction_diffusion_step"))
        .collect()
}
