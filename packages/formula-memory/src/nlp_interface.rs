//! Natural language formula interface (simple keyword matching).

pub struct NlpInterface;

impl NlpInterface {
    pub fn new() -> Self {
        Self
    }

    /// Parse a natural language description into a candidate formula name.
    pub fn parse(&self, description: &str) -> Option<String> {
        let d = description.to_lowercase();
        if d.contains("area") && d.contains("polygon") {
            return Some("shoelace_area".to_string());
        }
        if d.contains("wall") && d.contains("area") {
            return Some("wall_area".to_string());
        }
        if d.contains("perimeter") {
            return Some("perimeter".to_string());
        }
        if d.contains("abs") {
            return Some("abs_value".to_string());
        }
        if d.contains("anomaly") || d.contains("z-score") || d.contains("zscore") {
            return Some("zscore_anomaly".to_string());
        }
        if d.contains("cosine") || d.contains("similarity") {
            return Some("cosine_similarity".to_string());
        }
        if d.contains("entropy") {
            return Some("shannon_entropy".to_string());
        }
        if d.contains("hmac") || d.contains("authentication") || d.contains("mac") {
            return Some("hmac_sha256".to_string());
        }
        if d.contains("trend") || d.contains("moving average") || d.contains("ema") {
            return Some("exponential_moving_avg".to_string());
        }
        if d.contains("jaccard") || d.contains("set similarity") {
            return Some("jaccard_similarity".to_string());
        }
        if d.contains("void") || d.contains("topology") || d.contains("betti") {
            return Some("topological_void_count".to_string());
        }
        if d.contains("reaction") || d.contains("diffusion") || d.contains("pattern") {
            return Some("reaction_diffusion_step".to_string());
        }
        None
    }
}

impl Default for NlpInterface {
    fn default() -> Self {
        Self::new()
    }
}
