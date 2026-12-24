use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct LogicalAbility;
impl Ability for LogicalAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "LogicalAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Reasoning, description: "Logical reasoning".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["facts".into()] }
    fn outputs(&self) -> Vec<String> { vec!["conclusion".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("conclusion".into(), "true".into());
        out
    }
}

pub struct ConfidenceAbility;
impl Ability for ConfidenceAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "ConfidenceAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Reasoning, description: "Attach confidence score to results".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["result".into()] }
    fn outputs(&self) -> Vec<String> { vec!["confidence".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        let base = if inputs.contains_key("result") { 0.9 } else { 0.5 };
        out.insert("confidence".into(), format!("{}", base));
        out
    }
}
