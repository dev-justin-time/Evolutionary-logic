//! Ability stacking and compatibility checking.

use crate::ability::{Ability, AbilityHandle, ResourceReq};
use std::collections::BTreeMap;

#[derive(Debug, Clone)]
pub struct Stack {
    pub abilities: Vec<String>,
    pub total_resources: ResourceReq,
}

pub struct Composer;

impl Composer {
    pub fn new() -> Self { Self }

    pub fn compatible(a: &dyn Ability, b: &dyn Ability) -> bool {
        // b can follow a if a.outputs intersect b.inputs
        a.outputs().iter().any(|o| b.inputs().contains(o))
            || a.outputs().is_empty()
            || b.inputs().is_empty()
    }

    pub fn detect_conflicts(abilities: &[Box<dyn Ability>]) -> Vec<String> {
        let mut conflicts = Vec::new();
        for i in 0..abilities.len() {
            for j in (i + 1)..abilities.len() {
                let ra = abilities[i].resource_requirements();
                let rb = abilities[j].resource_requirements();
                if ra.gpu > 0.0 && rb.gpu > 0.0 {
                    conflicts.push(format!("GPU conflict between {} and {}", abilities[i].meta().name, abilities[j].meta().name));
                }
            }
        }
        conflicts
    }

    pub fn allocate(abilities: &[Box<dyn Ability>]) -> ResourceReq {
        let mut total = ResourceReq::default();
        total.cpu = 0.0;
        total.gpu = 0.0;
        total.memory_mb = 0.0;
        for a in abilities {
            let r = a.resource_requirements();
            total.cpu += r.cpu;
            total.gpu += r.gpu;
            total.memory_mb += r.memory_mb;
        }
        total
    }

    pub fn stack(&self, abilities: Vec<AbilityHandle>) -> Result<Stack, String> {
        // validate compatibility chain
        for i in 1..abilities.len() {
            if !Self::compatible(abilities[i - 1].as_ref(), abilities[i].as_ref()) {
                return Err(format!("incompatible abilities {} -> {}", abilities[i-1].meta().name, abilities[i].meta().name));
            }
        }
        let names: Vec<String> = abilities.iter().map(|a| a.meta().name.clone()).collect();
        let res = Self::allocate(&abilities.iter().map(|a| a.as_ref() as Box<dyn Ability>).collect::<Vec<_>>());
        // can't move; recompute via refs
        let _ = res;
        let total = ResourceReq {
            cpu: abilities.iter().map(|a| a.resource_requirements().cpu).sum(),
            gpu: abilities.iter().map(|a| a.resource_requirements().gpu).sum(),
            memory_mb: abilities.iter().map(|a| a.resource_requirements().memory_mb).sum(),
        };
        Ok(Stack { abilities: names, total_resources: total })
    }

    pub fn execute_stack(&self, abilities: &[AbilityHandle], inputs: &BTreeMap<String, String>) -> BTreeMap<String, String> {
        let mut cur = inputs.clone();
        for a in abilities {
            cur = a.execute(&cur);
        }
        cur
    }
}
