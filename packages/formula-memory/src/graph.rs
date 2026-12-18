//! Formula graph data structure with cycle detection.

use std::collections::{HashMap, HashSet, VecDeque};

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct FormulaId(pub String);

#[derive(Debug, Clone)]
pub struct FormulaNode {
    pub id: FormulaId,
    pub name: String,
    pub description: String,
    pub inputs: Vec<String>,
    pub outputs: Vec<String>,
    pub usage_count: u64,
    pub perf_ms: f64,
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

    fn would_create_cycle(&self, from: &FormulaId, to: &FormulaId) -> bool {
        // adding edge from->to creates cycle if to can reach from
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
                // reconstruct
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
}

impl Default for FormulaGraph {
    fn default() -> Self {
        Self::new()
    }
}
