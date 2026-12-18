//! Performance profiler.

use std::time::{Duration, Instant};

#[derive(Debug, Clone)]
pub struct Profile {
    pub name: String,
    pub elapsed: Duration,
    pub memory_bytes: usize,
}

pub struct Profiler {
    start: Option<Instant>,
    pub profiles: Vec<Profile>,
}

impl Profiler {
    pub fn new() -> Self { Self { start: None, profiles: Vec::new() } }

    pub fn start(&mut self) { self.start = Some(Instant::now()); }

    pub fn stop(&mut self, name: &str, memory_bytes: usize) {
        if let Some(s) = self.start.take() {
            self.profiles.push(Profile {
                name: name.to_string(),
                elapsed: s.elapsed(),
                memory_bytes,
            });
        }
    }

    pub fn report(&self) -> String {
        let mut out = String::new();
        for p in &self.profiles {
            out.push_str(&format!("{}: {:?} ({} bytes)\n", p.name, p.elapsed, p.memory_bytes));
        }
        out
    }

    pub fn bottleneck(&self) -> Option<&Profile> {
        self.profiles.iter().max_by_key(|p| p.elapsed)
    }
}

impl Default for Profiler {
    fn default() -> Self { Self::new() }
}
