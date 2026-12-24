//! Ability evolution through composition.

use std::collections::HashMap;

#[derive(Debug, Clone)]
pub struct CompositionRecord {
    pub parts: Vec<String>,
    pub result: String,
    pub success: bool,
    pub attempts: u64,
}

pub struct AbilityEvolution {
    pub records: HashMap<String, CompositionRecord>,
}

impl AbilityEvolution {
    pub fn new() -> Self { Self { records: HashMap::new() } }

    pub fn record_composition(&mut self, parts: Vec<String>, result: String, success: bool) {
        let key = parts.join("+");
        let entry = self.records.entry(key.clone()).or_insert(CompositionRecord {
            parts: parts.clone(),
            result: result.clone(),
            success,
            attempts: 0,
        });
        entry.attempts += 1;
        entry.success = success;
        entry.result = result;
    }

    pub fn suggest(&self, available: &[String]) -> Vec<Vec<String>> {
        // Suggest pairs not yet tried
        let mut out = Vec::new();
        for i in 0..available.len() {
            for j in (i + 1)..available.len() {
                let key = format!("{}+{}", available[i], available[j]);
                if !self.records.contains_key(&key) {
                    out.push(vec![available[i].clone(), available[j].clone()]);
                }
            }
        }
        out
    }

    pub fn success_rate(&self, parts: &[String]) -> f64 {
        let key = parts.join("+");
        self.records.get(&key).map(|r| if r.attempts == 0 { 0.0 } else { if r.success { 1.0 } else { 0.0 } }).unwrap_or(0.0)
    }
}

impl Default for AbilityEvolution {
    fn default() -> Self { Self::new() }
}
