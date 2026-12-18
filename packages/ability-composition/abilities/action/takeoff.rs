use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct TakeoffAbility;
impl Ability for TakeoffAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "TakeoffAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Action, description: "Takeoff".into() }
    }
    fn inputs(&self) -> Vec<String> { vec!["features".into(), "spatial_result".into()] }
    fn outputs(&self) -> Vec<String> { vec!["quantities".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq { cpu: 1.0, gpu: 0.0, memory_mb: 20.0 } }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("quantities".into(), "computed".into());
        out
    }
}

pub struct QuantificationAbility;
impl Ability for QuantificationAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "QuantificationAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Action, description: "Quantification".into() }
    }
    fn inputs(&self) -> Vec<String> { vec!["polygons".into()] }
    fn outputs(&self) -> Vec<String> { vec!["quantities".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("quantities".into(), "computed".into());
        out
    }
}
