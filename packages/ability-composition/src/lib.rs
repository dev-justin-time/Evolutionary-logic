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

use crate::ability::Ability;

/// All available system abilities (cross-referenced catalog).
pub fn system_abilities() -> Vec<Box<dyn Ability>> {
    vec![
        Box::new(abilities::perception::vision::VisionAbility),
        Box::new(abilities::perception::ocr::OcrAbility),
        Box::new(abilities::perception::point_cloud::PointCloudAbility),
        Box::new(abilities::reasoning::spatial::SpatialReasoningAbility),
        Box::new(abilities::reasoning::mathematical::MathematicalAbility),
        Box::new(abilities::reasoning::logical::LogicalAbility),
        Box::new(abilities::reasoning::logical::ConfidenceAbility),
        Box::new(abilities::action::takeoff::TakeoffAbility),
        Box::new(abilities::action::takeoff::FallbackAbility),
        Box::new(abilities::action::takeoff::QuantificationAbility),
        Box::new(abilities::action::estimate::EstimateAbility),
        Box::new(abilities::action::clash_detection::ClashDetectionAbility),
        Box::new(abilities::communication::rfi::RfiAbility),
        Box::new(abilities::communication::report::ReportAbility),
        Box::new(abilities::communication::permit::PermitAbility),
        Box::new(abilities::memory::storage::StorageAbility),
        Box::new(abilities::memory::storage::CachingAbility),
        Box::new(abilities::memory::retrieval::RetrievalAbility),
        Box::new(abilities::memory::consolidation::ConsolidationAbility),
    ]
}

/// Names of available system abilities.
pub fn system_ability_names() -> Vec<String> {
    system_abilities().iter().map(|a| a.meta().name).collect()
}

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

    #[test]
    fn system_abilities_available() {
        let abilities = crate::system_abilities();
        assert!(abilities.len() >= 18);
        let names = crate::system_ability_names();
        assert!(names.contains(&"CachingAbility".to_string()));
    }
}
