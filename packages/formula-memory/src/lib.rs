//! formula-memory crate.
//!

pub mod atomic;
pub mod composite;
pub mod consolidation;
pub mod graph;
pub mod nlp_interface;
pub mod optimizer;
pub mod provenance;
pub mod storage;

#[cfg(test)]
mod tests {
    use crate::graph::{FormulaGraph, FormulaNode, FormulaId};
    use crate::storage::sqlite::SqliteStore;
    use std::fs;

    #[test]
    fn sqlite_roundtrip() {
        let path = "fm_test.db";
        let _ = fs::remove_file(path);
        let mut g = FormulaGraph::new();
        g.add_node(FormulaNode {
            id: FormulaId("a".into()),
            name: "A".into(),
            description: "d".into(),
            inputs: vec!["x".into()],
            outputs: vec!["y".into()],
            usage_count: 3,
            perf_ms: 1.5,
        });
        let store = SqliteStore::new(path);
        store.save(&g).unwrap();
        let loaded = store.load().unwrap();
        assert_eq!(loaded.node_count(), 1);
        let _ = fs::remove_file(path);
    }
}
