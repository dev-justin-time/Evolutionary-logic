//! Ability recommendation engine.

pub struct AbilityRecommender;

impl AbilityRecommender {
    pub fn new() -> Self { Self }

    pub fn recommend(&self, task: &str, available: &[String]) -> Vec<String> {
        let t = task.to_lowercase();
        let mut out = Vec::new();
        if t.contains("takeoff") {
            for a in ["VisionAbility", "SpatialReasoningAbility", "QuantificationAbility"] {
                if available.contains(&a.to_string()) { out.push(a.to_string()); }
            }
        }
        if t.contains("clash") {
            for a in ["VisionAbility", "SpatialReasoningAbility"] {
                if available.contains(&a.to_string()) && !out.contains(&a.to_string()) { out.push(a.to_string()); }
            }
        }
        if out.is_empty() {
            out = available.to_vec();
        }
        out
    }
}

impl Default for AbilityRecommender {
    fn default() -> Self { Self::new() }
}
