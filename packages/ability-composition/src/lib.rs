//! ability-composition crate.
//!

pub mod ability;
pub mod composition;
pub mod docs;
pub mod evolution;
pub mod loader;
pub mod marketplace;
pub mod profiler;
pub mod recommendation;
pub mod testing;
pub mod visualizer;

#[path = "../abilities/mod.rs"]
pub mod abilities;

#[cfg(test)]
mod tests {
    use crate::abilities::memory::storage::CachingAbility;
    use crate::ability::Ability;
    use std::collections::BTreeMap;

    #[test]
    fn caching_ability_runs() {
        let a = CachingAbility;
        let mut inp = BTreeMap::new();
        inp.insert("task".into(), "x".into());
        let out = a.execute(&inp);
        assert!(!out.is_empty());
    }
}
