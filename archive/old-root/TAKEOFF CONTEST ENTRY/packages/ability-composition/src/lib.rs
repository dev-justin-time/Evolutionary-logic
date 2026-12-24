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

// ---- C ABI bridge (for Python ctypes) ----
use std::ffi::{CStr, CString};
use std::os::raw::c_char;

#[no_mangle]
pub extern "C" fn ac_version() -> *mut c_char {
    let v = env!("CARGO_PKG_VERSION");
    CString::new(v).unwrap().into_raw()
}

#[no_mangle]
pub extern "C" fn ac_ability_names() -> *mut c_char {
    let names = system_ability_names();
    let json = serde_json::to_string(&names).unwrap_or_else(|_| "[]".to_string());
    CString::new(json).unwrap().into_raw()
}

#[no_mangle]
pub extern "C" fn ac_free_string(ptr: *mut c_char) {
    if ptr.is_null() { return; }
    unsafe { let _ = CString::from_raw(ptr); }
}

/// Execute a named ability with a JSON object input; returns JSON object output.
#[no_mangle]
pub extern "C" fn ac_execute_ability(name: *const c_char, input_json: *const c_char) -> *mut c_char {
    use std::collections::BTreeMap;
    let name = if name.is_null() { String::new() } else {
        unsafe { CStr::from_ptr(name) }.to_string_lossy().into_owned()
    };
    let input_json = if input_json.is_null() { "{}".to_string() } else {
        unsafe { CStr::from_ptr(input_json) }.to_string_lossy().into_owned()
    };
    let inputs: BTreeMap<String, String> = serde_json::from_str(&input_json).unwrap_or_default();
    let abilities = system_abilities();
    let found = abilities.into_iter().find(|a| a.meta().name == name);
    let result = match found {
        Some(a) => {
            let out = a.execute(&inputs);
            serde_json::to_string(&out).unwrap_or_else(|_| "{}".to_string())
        }
        None => "{\"error\":\"ability not found\"}".to_string(),
    };
    let _ = inputs;
    CString::new(result).unwrap().into_raw()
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
