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
        None
    }
}

impl Default for NlpInterface {
    fn default() -> Self {
        Self::new()
    }
}
