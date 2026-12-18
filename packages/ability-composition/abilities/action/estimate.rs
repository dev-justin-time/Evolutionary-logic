use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct EstimateAbility;
impl Ability for EstimateAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "EstimateAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Action, description: "Estimate".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["quantities".into()] }
    fn outputs(&self) -> Vec<String> { vec!["estimate".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("estimate".into(), "computed".into());
        out
    }
}
