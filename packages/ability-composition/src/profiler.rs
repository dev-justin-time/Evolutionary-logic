//! Ability profiling.

use std::collections::BTreeMap;
use std::time::{Duration, Instant};

#[derive(Debug, Clone)]
pub struct AbilityProfile {
    pub name: String,
    pub calls: u64,
    pub total_ms: f64,
    pub max_ms: f64,
}

pub struct AbilityProfiler {
    pub profiles: BTreeMap<String, AbilityProfile>,
    starts: BTreeMap<String, Instant>,
}

impl AbilityProfiler {
    pub fn new() -> Self { Self { profiles: BTreeMap::new(), starts: BTreeMap::new() } }

    pub fn start(&mut self, name: &str) {
        self.starts.insert(name.to_string(), Instant::now());
    }

    pub fn stop(&mut self, name: &str) {
        if let Some(s) = self.starts.remove(name) {
            let ms = s.elapsed().as_secs_f64() * 1000.0;
            let entry = self.profiles.entry(name.to_string()).or_insert(AbilityProfile {
                name: name.to_string(),
                calls: 0,
                total_ms: 0.0,
                max_ms: 0.0,
            });
            entry.calls += 1;
            entry.total_ms += ms;
            if ms > entry.max_ms { entry.max_ms = ms; }
        }
    }

    pub fn bottleneck(&self) -> Option<&AbilityProfile> {
        self.profiles.values().max_by(|a, b| a.total_ms.partial_cmp(&b.total_ms).unwrap())
    }

    pub fn report(&self) -> String {
        let mut out = String::new();
        for p in self.profiles.values() {
            out.push_str(&format!("{}: calls={} avg={:.2}ms max={:.2}ms\n", p.name, p.calls, p.total_ms / p.calls.max(1) as f64, p.max_ms));
        }
        out
    }
}

impl Default for AbilityProfiler {
    fn default() -> Self { Self::new() }
}
