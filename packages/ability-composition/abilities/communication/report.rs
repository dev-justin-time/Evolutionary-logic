use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct ReportAbility;
impl Ability for ReportAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "ReportAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Communication, description: "Report generation".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["quantities".into()] }
    fn outputs(&self) -> Vec<String> { vec!["report".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("report".into(), "generated".into());
        out
    }
}
