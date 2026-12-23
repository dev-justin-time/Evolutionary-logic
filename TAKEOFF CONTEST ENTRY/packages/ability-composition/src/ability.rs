//! Ability trait and base implementations.

use std::collections::BTreeMap;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AbilityCategory {
    Perception,
    Reasoning,
    Action,
    Communication,
    Memory,
}

#[derive(Debug, Clone)]
pub struct ResourceReq {
    pub cpu: f64,
    pub gpu: f64,
    pub memory_mb: f64,
}

impl Default for ResourceReq {
    fn default() -> Self { Self { cpu: 1.0, gpu: 0.0, memory_mb: 10.0 } }
}

#[derive(Debug, Clone)]
pub struct AbilityMeta {
    pub name: String,
    pub version: String,
    pub category: AbilityCategory,
    pub description: String,
    // cross-references to other system components
    pub related_formulas: Vec<String>,
    pub related_blocks: Vec<String>,
    pub related_artifacts: Vec<String>,
}

impl Default for AbilityMeta {
    fn default() -> Self {
        Self { name: String::new(), version: String::new(), category: AbilityCategory::Action, description: String::new(), related_formulas: Vec::new(), related_blocks: Vec::new(), related_artifacts: Vec::new() }
    }
}

pub trait Ability: Send + Sync {
    fn meta(&self) -> AbilityMeta;
    fn inputs(&self) -> Vec<String>;
    fn outputs(&self) -> Vec<String>;
    fn resource_requirements(&self) -> ResourceReq;
    fn dependencies(&self) -> Vec<String> { Vec::new() }
    fn execute(&self, inputs: &BTreeMap<String, String>) -> BTreeMap<String, String>;
}

/// Type-erased handle.
pub type AbilityHandle = Box<dyn Ability>;

/// Concrete ability wrapper storing name.
pub struct SimpleAbility {
    pub meta: AbilityMeta,
    pub ins: Vec<String>,
    pub outs: Vec<String>,
    pub req: ResourceReq,
}

impl Ability for SimpleAbility {
    fn meta(&self) -> AbilityMeta { self.meta.clone() }
    fn inputs(&self) -> Vec<String> { self.ins.clone() }
    fn outputs(&self) -> Vec<String> { self.outs.clone() }
    fn resource_requirements(&self) -> ResourceReq { self.req.clone() }
    fn execute(&self, inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut out = BTreeMap::new();
        for o in &self.outs {
            out.insert(o.clone(), format!("result_{}", o));
        }
        let _ = inputs;
        out
    }
}
