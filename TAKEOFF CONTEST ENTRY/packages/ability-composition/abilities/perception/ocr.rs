use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct OcrAbility;
impl Ability for OcrAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "OcrAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Perception, description: "OCR".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["image".into()] }
    fn outputs(&self) -> Vec<String> { vec!["text".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq { cpu: 1.0, gpu: 0.5, memory_mb: 30.0 } }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("text".into(), "extracted_text".into());
        out
    }
}
