//! Local persistent storage backed by SQLite (rusqlite).

use crate::graph::{FormulaGraph, FormulaId, FormulaNode};
use rusqlite::{params, Connection};

const SEP: char = '\u{001f}';

fn join_vec(v: &[String]) -> String {
    v.join(&SEP.to_string())
}

fn split_vec(s: &str) -> Vec<String> {
    if s.is_empty() {
        Vec::new()
    } else {
        s.split(SEP).map(|x| x.to_string()).collect()
    }
}

pub struct SqliteStore {
    pub path: String,
}

impl SqliteStore {
    pub fn new(path: &str) -> Self {
        Self {
            path: path.to_string(),
        }
    }

    fn connect(&self) -> Result<Connection, String> {
        let conn = Connection::open(&self.path).map_err(|e| e.to_string())?;
        conn.execute_batch(
            "CREATE TABLE IF NOT EXISTS formulas (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                inputs TEXT NOT NULL,
                outputs TEXT NOT NULL,
                usage_count INTEGER NOT NULL,
                perf_ms REAL NOT NULL,
                metadata TEXT NOT NULL DEFAULT '{}'
            );
            CREATE TABLE IF NOT EXISTS edges (
                from_id TEXT NOT NULL,
                to_id TEXT NOT NULL,
                PRIMARY KEY (from_id, to_id)
            );",
        )
        .map_err(|e| e.to_string())?;
        Ok(conn)
    }

    pub fn save(&self, graph: &FormulaGraph) -> Result<(), String> {
        let conn = self.connect()?;
        let tx = conn.unchecked_transaction().map_err(|e| e.to_string())?;
        tx.execute("DELETE FROM edges", []).map_err(|e| e.to_string())?;
        tx.execute("DELETE FROM formulas", []).map_err(|e| e.to_string())?;
        for node in graph.nodes.values() {
            let meta_json = serde_json::to_string(&node.meta).map_err(|e| e.to_string())?;
            tx.execute(
                "INSERT INTO formulas (id, name, description, inputs, outputs, usage_count, perf_ms, metadata) VALUES (?1,?2,?3,?4,?5,?6,?7,?8)",
                params![
                    node.id.0,
                    node.name,
                    node.description,
                    join_vec(&node.inputs),
                    join_vec(&node.outputs),
                    node.usage_count as i64,
                    node.perf_ms,
                    meta_json,
                ],
            )
            .map_err(|e| e.to_string())?;
        }
        for (from, deps) in &graph.edges {
            for to in deps {
                tx.execute(
                    "INSERT OR IGNORE INTO edges (from_id, to_id) VALUES (?1,?2)",
                    params![from.0, to.0],
                )
                .map_err(|e| e.to_string())?;
            }
        }
        tx.commit().map_err(|e| e.to_string())?;
        Ok(())
    }

    pub fn load(&self) -> Result<FormulaGraph, String> {
        let conn = self.connect()?;
        let mut graph = FormulaGraph::new();
        {
            let mut stmt = conn
                .prepare("SELECT id, name, description, inputs, outputs, usage_count, perf_ms, metadata FROM formulas")
                .map_err(|e| e.to_string())?;
            let rows = stmt
                .query_map([], |row| {
                    let meta_str: String = row.get(7)?;
                    let meta: crate::graph::FormulaMeta =
                        serde_json::from_str(&meta_str).unwrap_or_default();
                    Ok(FormulaNode {
                        id: FormulaId(row.get(0)?),
                        name: row.get(1)?,
                        description: row.get(2)?,
                        inputs: split_vec(&row.get::<_, String>(3)?),
                        outputs: split_vec(&row.get::<_, String>(4)?),
                        usage_count: row.get::<_, i64>(5)? as u64,
                        perf_ms: row.get(6)?,
                        meta,
                    })
                })
                .map_err(|e| e.to_string())?;
            for r in rows {
                graph.add_node(r.map_err(|e| e.to_string())?);
            }
        }
        {
            let mut stmt = conn
                .prepare("SELECT from_id, to_id FROM edges")
                .map_err(|e| e.to_string())?;
            let rows = stmt
                .query_map([], |row| {
                    Ok((FormulaId(row.get(0)?), FormulaId(row.get(1)?)))
                })
                .map_err(|e| e.to_string())?;
            for r in rows {
                let (f, t) = r.map_err(|e| e.to_string())?;
                let _ = graph.add_edge(f, t);
            }
        }
        Ok(graph)
    }
}