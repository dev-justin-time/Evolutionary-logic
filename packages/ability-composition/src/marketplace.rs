//! Ability marketplace.

use std::collections::{BTreeMap, HashMap};

pub struct AbilityMarketplace {
    pub listings: HashMap<String, BTreeMap<String, String>>,
    pub subscriptions: HashMap<String, Vec<String>>,
}

impl AbilityMarketplace {
    pub fn new() -> Self { Self { listings: HashMap::new(), subscriptions: HashMap::new() } }

    pub fn publish(&mut self, name: &str, meta: BTreeMap<String, String>) {
        self.listings.insert(name.to_string(), meta);
    }

    pub fn subscribe(&mut self, firm: &str, ability: &str) {
        self.subscriptions.entry(firm.to_string()).or_default().push(ability.to_string());
    }

    pub fn list(&self) -> Vec<String> {
        let mut v: Vec<String> = self.listings.keys().cloned().collect();
        v.sort();
        v
    }

    pub fn subscribers(&self, ability: &str) -> Vec<String> {
        self.subscriptions.iter().filter(|(_, v)| v.contains(&ability.to_string())).map(|(k, _)| k.clone()).collect()
    }
}

impl Default for AbilityMarketplace {
    fn default() -> Self { Self::new() }
}
