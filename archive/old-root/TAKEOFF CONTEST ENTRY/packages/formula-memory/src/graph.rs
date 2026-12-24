//! Formula graph data structure with cycle detection and NAKC (Algorithmic Cognitive Graph) support.

use std::collections::{HashMap, HashSet, VecDeque};
use std::fs;

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct FormulaId(pub String);

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize, Default)]
pub struct MutationInstruction {
    #[serde(default)]
    pub trigger: String,
    #[serde(default)]
    pub action: String,
    #[serde(default)]
    pub math_shift: String,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize, Default)]
pub struct FormulaMeta {
    #[serde(default)]
    pub taxonomy: Vec<String>,
    #[serde(default)]
    pub computational_role: String,
    #[serde(default)]
    pub math_foundation: String,
    #[serde(default)]
    pub core_equation: String,
    #[serde(default)]
    pub conflicts: Vec<String>,
    #[serde(default)]
    pub limitations: String,
    #[serde(default)]
    pub overlooked_use_cases: Vec<String>,
    #[serde(default)]
    pub mutation_hooks: Vec<MutationInstruction>,
    #[serde(default)]
    pub learning_vector_space: String,
    #[serde(default)]
    pub paper_lineage: Vec<String>,
    // cross-references to other system components
    #[serde(default)]
    pub related_abilities: Vec<String>,
    #[serde(default)]
    pub related_blocks: Vec<String>,
    #[serde(default)]
    pub related_artifacts: Vec<String>,
    #[serde(default)]
    pub location: String,
    #[serde(default)]
    pub state: String,
    #[serde(default)]
    pub jurisdiction: String,
}

#[derive(Debug, Clone)]
pub struct FormulaNode {
    pub id: FormulaId,
    pub name: String,
    pub description: String,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
    pub usage_count: u64,
    pub perf_ms: f64,
    pub meta: FormulaMeta,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize, Default)]
pub struct AcgEdge {
    #[serde(default)]
    pub from: String,
    #[serde(default)]
    pub to: String,
    #[serde(default)]
    pub transform: String,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize, Default)]
pub struct AcgGraph {
    #[serde(default)]
    pub nodes: Vec<String>,
    #[serde(default)]
    pub edges: Vec<AcgEdge>,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize, Default)]
pub struct AcgDocument {
    #[serde(default = "default_acg_version")]
    pub acg_version: String,
    #[serde(default)]
    pub id: String,
    #[serde(default)]
    pub context_compression_prompt: String,
    #[serde(default)]
    pub mathematical_graph: AcgGraph,
    #[serde(default)]
    pub mutation_instructions: Vec<MutationInstruction>,
    #[serde(default)]
    pub tensor_bindings: serde_json::Value,
    // NAKC schema fields
    #[serde(default)]
    pub taxonomy: Vec<String>,
    #[serde(default)]
    pub computational_role: String,
    #[serde(default)]
    pub math_foundation: String,
    #[serde(default)]
    pub core_equation: String,
    #[serde(default)]
    pub conflicts: Vec<String>,
    #[serde(default)]
    pub limitations: String,
    #[serde(default)]
    pub overlooked_use_cases: Vec<String>,
    #[serde(default)]
    pub learning_vector_space: String,
    #[serde(default)]
    pub paper_lineage: Vec<String>,
    #[serde(default)]
    pub related_abilities: Vec<String>,
    #[serde(default)]
    pub related_blocks: Vec<String>,
    #[serde(default)]
    pub related_artifacts: Vec<String>,
    #[serde(default)]
    pub location: String,
    #[serde(default)]
    pub state: String,
    #[serde(default)]
    pub jurisdiction: String,
}

fn default_acg_version() -> String {
    "1.0".to_string()
}

impl AcgDocument {
    pub fn to_node(&self) -> FormulaNode {
        FormulaNode {
            id: FormulaId(self.id.clone()),
            name: self.id.clone(),
            description: self.context_compression_prompt.clone(),
            inputs: vec![],
            outputs: vec![],
            usage_count: 0,
            perf_ms: 0.0,
            meta: FormulaMeta {
                taxonomy: self.taxonomy.clone(),
                computational_role: self.computational_role.clone(),
                math_foundation: self.math_foundation.clone(),
                core_equation: self.core_equation.clone(),
                conflicts: self.conflicts.clone(),
                limitations: self.limitations.clone(),
                overlooked_use_cases: self.overlooked_use_cases.clone(),
                mutation_hooks: self.mutation_instructions.clone(),
                learning_vector_space: self.learning_vector_space.clone(),
                paper_lineage: self.paper_lineage.clone(),
                related_abilities: self.related_abilities.clone(),
                related_blocks: self.related_blocks.clone(),
                related_artifacts: self.related_artifacts.clone(),
                location: self.location.clone(),
                state: self.state.clone(),
                jurisdiction: self.jurisdiction.clone(),
            },
        }
    }

    pub fn to_meta(&self) -> FormulaMeta {
        self.to_node().meta
    }
}

pub fn parse_acg(json: &str) -> Result<AcgDocument, String> {
    serde_json::from_str::<AcgDocument>(json).map_err(|e| e.to_string())
}

pub fn load_acg_file(path: &str) -> Result<AcgDocument, String> {
    let content = fs::read_to_string(path).map_err(|e| e.to_string())?;
    parse_acg(&content)
}

/// Load all `.acg.json` files in a directory (recursive) into a new graph.
pub fn load_acg_dir(path: &str) -> Result<FormulaGraph, String> {
    let mut graph = FormulaGraph::new();
    load_acg_dir_into(path, &mut graph)?;
    Ok(graph)
}

fn load_acg_dir_into(path: &str, graph: &mut FormulaGraph) -> Result<(), String> {
    let entries = fs::read_dir(path).map_err(|e| e.to_string())?;
    for entry in entries {
        let entry = entry.map_err(|e| e.to_string())?;
        let p = entry.path();
        if p.is_dir() {
            load_acg_dir_into(p.to_str().ok_or("bad path")?, graph)?;
        } else if let Some(name) = p.file_name().and_then(|s| s.to_str()) {
            if name.ends_with(".acg.json") {
                let doc = load_acg_file(p.to_str().ok_or("bad path")?)?;
                graph.add_acg(&doc);
            }
        }
    }
    Ok(())
}

#[derive(Debug, Clone)]
pub struct FormulaGraph {
    pub(crate) nodes: HashMap<FormulaId, FormulaNode>,
    /// adjacency: node -> dependencies (edges node -> dep)
    pub(crate) edges: HashMap<FormulaId, Vec<FormulaId>>,
    pub(crate) reverse: HashMap<FormulaId, Vec<FormulaId>>,
}

impl FormulaGraph {
    pub fn new() -> Self {
        Self {
            nodes: HashMap::new(),
            edges: HashMap::new(),
            reverse: HashMap::new(),
        }
    }

    pub fn add_node(&mut self, node: FormulaNode) {
        let id = node.id.clone();
        self.nodes.insert(id.clone(), node);
        self.edges.entry(id.clone()).or_default();
        self.reverse.entry(id).or_default();
    }

    pub fn add_acg(&mut self, doc: &AcgDocument) -> FormulaId {
        let node = doc.to_node();
        let id = node.id.clone();
        self.add_node(node);
        id
    }

    pub fn add_edge(&mut self, from: FormulaId, to: FormulaId) -> Result<(), String> {
        if !self.nodes.contains_key(&from) || !self.nodes.contains_key(&to) {
            return Err("unknown node".into());
        }
        if self.would_create_cycle(&from, &to) {
            return Err("cycle detected".into());
        }
        self.edges.entry(from.clone()).or_default().push(to.clone());
        self.reverse.entry(to).or_default().push(from);
        Ok(())
    }

    /// Remove a node and all edges referencing it (overlooked logic: consolidation prune).
    pub fn remove_node(&mut self, id: &FormulaId) -> bool {
        if !self.nodes.contains_key(id) {
            return false;
        }
        self.nodes.remove(id);
        // remove outgoing edges
        self.edges.remove(id);
        // remove incoming references from other nodes' edges and reverse maps
        for edges in self.edges.values_mut() {
            edges.retain(|d| d != id);
        }
        self.reverse.remove(id);
        for rev in self.reverse.values_mut() {
            rev.retain(|d| d != id);
        }
        true
    }

    /// Prune nodes whose usage_count is below min_usage, returning removed ids.
    pub fn prune_unused(&mut self, min_usage: u64) -> Vec<FormulaId> {
        let to_remove: Vec<FormulaId> = self
            .nodes
            .iter()
            .filter(|(_, n)| n.usage_count < min_usage)
            .map(|(id, _)| id.clone())
            .collect();
        for id in &to_remove {
            self.remove_node(id);
        }
        to_remove
    }

    fn would_create_cycle(&self, from: &FormulaId, to: &FormulaId) -> bool {
        self.reachable(to, from)
    }

    fn reachable(&self, start: &FormulaId, target: &FormulaId) -> bool {
        let mut visited = HashSet::new();
        let mut q = VecDeque::new();
        q.push_back(start.clone());
        while let Some(cur) = q.pop_front() {
            if cur == *target {
                return true;
            }
            if !visited.insert(cur.clone()) {
                continue;
            }
            if let Some(deps) = self.edges.get(&cur) {
                for d in deps {
                    q.push_back(d.clone());
                }
            }
        }
        false
    }

    pub fn node(&self, id: &FormulaId) -> Option<&FormulaNode> {
        self.nodes.get(id)
    }

    pub fn node_mut(&mut self, id: &FormulaId) -> Option<&mut FormulaNode> {
        self.nodes.get_mut(id)
    }

    pub fn neighbors(&self, id: &FormulaId) -> &[FormulaId] {
        self.edges.get(id).map(|v| v.as_slice()).unwrap_or(&[])
    }

    pub fn dependents(&self, id: &FormulaId) -> &[FormulaId] {
        self.reverse.get(id).map(|v| v.as_slice()).unwrap_or(&[])
    }

    pub fn node_count(&self) -> usize {
        self.nodes.len()
    }

    /// Topological order (Kahn). Returns None if cycle.
    pub fn topological_order(&self) -> Option<Vec<FormulaId>> {
        let mut in_deg: HashMap<FormulaId, usize> = self.nodes.keys().map(|k| (k.clone(), 0)).collect();
        for deps in self.edges.values() {
            for d in deps {
                *in_deg.get_mut(d).unwrap() += 1;
            }
        }
        let mut q: VecDeque<FormulaId> = in_deg.iter().filter(|(_, &v)| v == 0).map(|(k, _)| k.clone()).collect();
        let mut order = Vec::new();
        while let Some(n) = q.pop_front() {
            order.push(n.clone());
            for dep in self.neighbors(&n) {
                let deg = in_deg.get_mut(dep).unwrap();
                *deg -= 1;
                if *deg == 0 {
                    q.push_back(dep.clone());
                }
            }
        }
        if order.len() == self.nodes.len() {
            Some(order)
        } else {
            None
        }
    }

    /// Find a path (BFS) from src to dst following edges.
    pub fn find_path(&self, src: &FormulaId, dst: &FormulaId) -> Option<Vec<FormulaId>> {
        let mut visited = HashSet::new();
        let mut parent: HashMap<FormulaId, FormulaId> = HashMap::new();
        let mut q = VecDeque::new();
        q.push_back(src.clone());
        visited.insert(src.clone());
        while let Some(cur) = q.pop_front() {
            if cur == *dst {
                let mut path = vec![cur.clone()];
                let mut c = cur;
                while c != *src {
                    let p = parent.get(&c).cloned().unwrap();
                    path.push(p.clone());
                    c = p;
                }
                path.reverse();
                return Some(path);
            }
            for dep in self.neighbors(&cur) {
                if visited.insert(dep.clone()) {
                    parent.insert(dep.clone(), cur.clone());
                    q.push_back(dep.clone());
                }
            }
        }
        None
    }

    /// Search nodes by taxonomy tag.
    pub fn by_taxonomy(&self, tag: &str) -> Vec<FormulaId> {
        self.nodes
            .iter()
            .filter(|(_, n)| n.meta.taxonomy.iter().any(|t| t == tag))
            .map(|(id, _)| id.clone())
            .collect()
    }

    /// Search nodes by learning vector space cluster.
    pub fn by_vector_space(&self, space: &str) -> Vec<FormulaId> {
        self.nodes
            .iter()
            .filter(|(_, n)| n.meta.learning_vector_space == space)
            .map(|(id, _)| id.clone())
            .collect()
    }

    /// Filter nodes by state code.
    pub fn by_state(&self, state: &str) -> Vec<FormulaId> {
        let s = state.to_uppercase();
        self.nodes
            .iter()
            .filter(|(_, n)| n.meta.state.to_uppercase() == s || n.meta.location.to_uppercase().contains(&s))
            .map(|(id, _)| id.clone())
            .collect()
    }

    /// Sort node ids by location relevance to a query state (exact state first, then matching jurisdiction).
    pub fn location_relevance(&self, state: &str) -> Vec<FormulaId> {
        let s = state.to_uppercase();
        let mut scored: Vec<(FormulaId, i32)> = self.nodes.iter().map(|(id, n)| {
            let mut score = 0;
            if n.meta.state.to_uppercase() == s { score += 10; }
            if n.meta.jurisdiction.to_uppercase().contains(&s) { score += 5; }
            if n.meta.location.to_uppercase().contains(&s) { score += 3; }
            (id.clone(), score)
        }).collect();
        scored.sort_by(|a, b| b.1.cmp(&a.1));
        scored.into_iter().map(|(id, _)| id).collect()
    }

    /// Semantic search: rank nodes by token overlap (TF-IDF-ish) instead of hard-coded keywords.
    pub fn semantic_search(&self, query: &str) -> Vec<FormulaId> {
        let qwords: Vec<String> = query
            .to_lowercase()
            .split(|c: char| !c.is_alphanumeric())
            .filter(|w| w.len() >= 2)
            .map(|w| w.to_string())
            .collect();
        if qwords.is_empty() {
            return Vec::new();
        }
        let mut scored: Vec<(FormulaId, usize)> = self
            .nodes
            .iter()
            .map(|(id, n)| {
                let fields = format!(
                    "{} {} {} {} {} {} {} {}",
                    n.name,
                    n.description,
                    n.meta.taxonomy.join(" "),
                    n.meta.computational_role,
                    n.meta.math_foundation,
                    n.meta.core_equation,
                    n.meta.related_abilities.join(" "),
                    n.meta.related_blocks.join(" ")
                )
                .to_lowercase();
                let score = qwords.iter().filter(|w| fields.contains(w.as_str())).count();
                (id.clone(), score)
            })
            .filter(|(_, s)| *s > 0)
            .collect();
        scored.sort_by(|a, b| b.1.cmp(&a.1));
        scored.into_iter().map(|(id, _)| id).collect()
    }

    /// Keyword search across name, description, taxonomy, role, math foundation (cross-reference).
    /// Matches if any query word (len >= 3) appears in a field.
    pub fn search(&self, query: &str) -> Vec<FormulaId> {
        let words: Vec<String> = query
            .to_lowercase()
            .split(|c: char| !c.is_alphanumeric())
            .filter(|w| w.len() >= 3)
            .map(|w| w.to_string())
            .collect();
        if words.is_empty() {
            return Vec::new();
        }
        self.nodes
            .iter()
            .filter(|(_, n)| {
                let fields = format!(
                    "{} {} {} {} {} {} {} {}",
                    n.name,
                    n.description,
                    n.meta.taxonomy.join(" "),
                    n.meta.computational_role,
                    n.meta.math_foundation,
                    n.meta.core_equation,
                    n.meta.related_abilities.join(" "),
                    n.meta.related_blocks.join(" ")
                )
                .to_lowercase();
                words.iter().any(|w| fields.contains(w))
            })
            .map(|(id, _)| id.clone())
            .collect()
    }
}

impl Default for FormulaGraph {
    fn default() -> Self {
        Self::new()
    }
}
