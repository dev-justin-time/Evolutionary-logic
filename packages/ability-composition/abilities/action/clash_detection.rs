use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct ClashDetectionAbility;
impl Ability for ClashDetectionAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "ClashDetectionAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Action, description: "Clash detection".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["features".into(), "spatial_result".into()] }
    fn outputs(&self) -> Vec<String> { vec!["clashes".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq { cpu: 1.0, gpu: 1.0, memory_mb: 40.0 } }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("clashes".into(), "none".into());
        out
    }
}
