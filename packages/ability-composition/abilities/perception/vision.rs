use crate::ability::{Ability, AbilityCategory, AbilityMeta, ResourceReq, SimpleAbility};
use std::collections::BTreeMap;

pub struct VisionAbility;
impl Ability for VisionAbility {
    fn meta(&self) -> AbilityMeta {
        AbilityMeta { name: "VisionAbility".into(), version: "1.0.0".into(), category: AbilityCategory::Perception, description: "Vision perception".into() , related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
    fn inputs(&self) -> Vec<String> { vec!["image".into()] }
    fn outputs(&self) -> Vec<String> { vec!["features".into()] }
    fn resource_requirements(&self) -> ResourceReq { ResourceReq { cpu: 1.0, gpu: 1.0, memory_mb: 50.0 } }
    fn execute(&self, inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        let input_len = inputs.values().map(|v| v.len()).sum::<usize>();
        out.insert("features".into(), format!("vision_features:{}", input_len));
        out
    }
}

pub fn instance() -> SimpleAbility {
    SimpleAbility {
        meta: VisionAbility.meta(),
        ins: VisionAbility.inputs(),
        outs: VisionAbility.outputs(),
        req: VisionAbility.resource_requirements(),
    }
}
