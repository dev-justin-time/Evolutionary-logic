//! Composition visualizer (graph export).

pub struct Visualizer;

impl Visualizer {
    pub fn new() -> Self { Self }

    pub fn to_dot(&self, abilities: &[String], edges: &[(String, String)]) -> String {
        let mut out = String::from("digraph Abilities {\n");
        for a in abilities {
            out.push_str(&format!("  \"{}\";\n", a));
        }
        for (a, b) in edges {
            out.push_str(&format!("  \"{}\" -> \"{}\";\n", a, b));
        }
        out.push_str("}\n");
        out
    }
}

impl Default for Visualizer {
    fn default() -> Self { Self::new() }
}
