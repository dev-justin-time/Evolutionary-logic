//! Documentation generator.

pub struct DocGenerator;

impl DocGenerator {
    pub fn new() -> Self { Self }

    pub fn generate(&self, name: &str, description: &str, inputs: &[String], outputs: &[String]) -> String {
        let mut out = format!("# {}\n\n{}\n\n", name, description);
        out.push_str("## Inputs\n");
        for i in inputs { out.push_str(&format!("- {}\n", i)); }
        out.push_str("\n## Outputs\n");
        for o in outputs { out.push_str(&format!("- {}\n", o)); }
        out
    }
}

impl Default for DocGenerator {
    fn default() -> Self { Self::new() }
}
