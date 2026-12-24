use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq};
use std::collections::BTreeMap;

pub struct StorageAbility;
impl Ability for StorageAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "StorageAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Memory, description: "Storage".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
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

pub struct CachingAbility;
impl Ability for CachingAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "CachingAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Memory, description: "Cache wrapper to reduce repeated compute".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["key".into(), "value".into()] }
    fn outputs(&self) -> Vec<String> { vec!["cached".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq { cpu: 0.1, gpu: 0.0, memory_mb: 10.0 } }
    fn execute(&self, inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        let key = inputs.get("key").cloned().unwrap_or_default();
        out.insert("cached".into(), format!("hit:{}", key));
        out
    }
}
