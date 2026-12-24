//! Genetic recombination and cell-division decomposition.

use crate::traits::BlockError;
use std::collections::HashMap;

/// A decomposition plan: complex block -> list of simpler block ids.
#[derive(Debug, Clone)]
pub struct Decomposition {
    pub source: String,
    pub parts: Vec<String>,
    pub estimated_speedup: f64,
}

/// Decomposition rules for known complex blocks.
pub fn decompose(block_name: &str) -> Option<Decomposition> {
    match block_name {
        "PolygonAreaBlock" => Some(Decomposition {
            source: block_name.to_string(),
            parts: vec![
                "VertexSortBlock".to_string(),
                "ShoelaceBlock".to_string(),
                "AbsBlock".to_string(),
            ],
            estimated_speedup: 1.2,
        }),
        "MatrixMultiplyBlock" => Some(Decomposition {
            source: block_name.to_string(),
            parts: vec!["TileBlock".to_string(), "DotProductBlock".to_string(), "AccumulateBlock".to_string()],
            estimated_speedup: 2.0,
        }),
        _ => None,
    }
}

/// Find the most efficient decomposition by comparing estimated speedups.
pub fn best_decomposition(block_name: &str, candidates: &[Decomposition]) -> Option<Decomposition> {
    candidates
        .iter()
        .filter(|d| d.source == block_name)
        .max_by(|a, b| a.estimated_speedup.partial_cmp(&b.estimated_speedup).unwrap())
        .cloned()
}

/// Genetic recombination: track tested combinations and performance.
#[derive(Default)]
pub struct RecombinationTracker {
    /// combination signature -> (success count, total count, avg perf)
    stats: HashMap<String, (u64, u64, f64)>,
}

impl RecombinationTracker {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn record(&mut self, combo: &[String], success: bool, perf: f64) {
        let key = combo.join("+");
        let entry = self.stats.entry(key).or_insert((0, 0, 0.0));
        entry.1 += 1;
        if success {
            entry.0 += 1;
        }
        entry.2 = (entry.2 * (entry.1 - 1) as f64 + perf) / entry.1 as f64;
    }

    pub fn success_rate(&self, combo: &[String]) -> f64 {
        let key = combo.join("+");
        self.stats
            .get(&key)
            .map(|(s, t, _)| if *t == 0 { 0.0 } else { *s as f64 / *t as f64 })
            .unwrap_or(0.0)
    }

    pub fn suggest(&self, available: &[String], top_n: usize) -> Vec<Vec<String>> {
        // Suggest pairs of available blocks not yet tested with high success.
        let mut suggestions = Vec::new();
        for i in 0..available.len() {
            for j in (i + 1)..available.len() {
                let combo = vec![available[i].clone(), available[j].clone()];
                if !self.stats.contains_key(&combo.join("+")) {
                    suggestions.push(combo);
                    if suggestions.len() >= top_n {
                        return suggestions;
                    }
                }
            }
        }
        suggestions
    }

    pub fn report(&self) -> std::collections::HashMap<String, (u64, u64, f64)> {
        self.stats.clone()
    }
}

/// Automatic optimization: pick decomposition if it improves estimated speedup.
pub fn optimize_block(block_name: &str) -> Result<Decomposition, BlockError> {
    decompose(block_name).ok_or_else(|| BlockError::NotFound(block_name.to_string()))
}
