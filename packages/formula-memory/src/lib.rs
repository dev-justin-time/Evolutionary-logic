//! formula-memory crate.
//!

pub mod atomic;
pub mod cache;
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
            meta: crate::graph::FormulaMeta::default(),
        });
        let store = SqliteStore::new(path);
        store.save(&g).unwrap();
        let loaded = store.load().unwrap();
        assert_eq!(loaded.node_count(), 1);
        let _ = fs::remove_file(path);
    }

    #[test]
    fn acg_dir_loads() {
        let g = crate::graph::load_acg_dir("formulas/acg").unwrap();
        assert!(g.node_count() >= 5);
        let sec = g.by_taxonomy("Security");
        assert!(!sec.is_empty());
    }

    #[test]
    fn remove_and_prune() {
        let mut g = FormulaGraph::new();
        g.add_node(FormulaNode {
            id: FormulaId("x".into()),
            name: "X".into(),
            description: "d".into(),
            inputs: vec![],
            outputs: vec![],
            usage_count: 0,
            perf_ms: 0.0,
            meta: crate::graph::FormulaMeta::default(),
        });
        assert!(g.remove_node(&FormulaId("x".into())));
        assert_eq!(g.node_count(), 0);
        // prune on empty graph is no-op
        g.prune_unused(1);
        assert_eq!(g.node_count(), 0);
    }

    #[test]
    fn search_and_route() {
        let g = crate::graph::load_acg_dir("formulas/acg").unwrap();
        let hits = g.search("security");
        assert!(!hits.is_empty());
        let nlp = crate::nlp_interface::NlpInterface::new();
        let routed = nlp.route(&g, "z-score anomaly detection");
        assert!(!routed.is_empty());
    }
}
