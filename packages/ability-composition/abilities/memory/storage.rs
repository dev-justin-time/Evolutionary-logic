use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct StorageAbility;
impl Ability for StorageAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "StorageAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Memory, description: "Storage".into() }
    }
    fn inputs(&self) -> Vec<String> { vec!["data".into()] }
    fn outputs(&self) -> Vec<String> { vec!["stored".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq::default() }
    fn execute(&self, _inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        out.insert("stored".into(), "ok".into());
        out
    }
}
