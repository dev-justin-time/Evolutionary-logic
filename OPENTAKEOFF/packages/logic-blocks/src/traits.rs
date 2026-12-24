//! Core trait definitions for the LogicBlock component system.
//!
//! Every computational operation in OpenTakeoff Pro is modelled as a
//! `LogicBlock`. Blocks declare their input/output schemas, compute a result,
//! and expose metadata used by the registry, composer and optimizer.

use std::collections::BTreeMap;
use std::fmt;

/// A data type understood by the block system.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum DataType {
    Number,
    Integer,
    Boolean,
    Text,
    Point2D,
    Polygon,
    Matrix,
    Vector,
    Any,
}

impl fmt::Display for DataType {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            DataType::Number => write!(f, "Number"),
            DataType::Integer => write!(f, "Integer"),
            DataType::Boolean => write!(f, "Boolean"),
            DataType::Text => write!(f, "Text"),
            DataType::Point2D => write!(f, "Point2D"),
            DataType::Polygon => write!(f, "Polygon"),
            DataType::Matrix => write!(f, "Matrix"),
            DataType::Vector => write!(f, "Vector"),
            DataType::Any => write!(f, "Any"),
        }
    }
}

/// A single field in a schema.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct FieldSpec {
    pub name: String,
    pub ty: DataType,
}

/// Input or output schema for a block.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Schema {
    pub fields: Vec<FieldSpec>,
}

impl Schema {
    pub fn new(fields: Vec<FieldSpec>) -> Self {
        Self { fields }
    }

    pub fn compatible_with(&self, other: &Schema) -> bool {
        if self.fields.len() != other.fields.len() {
            return false;
        }
        self.fields
            .iter()
            .zip(other.fields.iter())
            .all(|(a, b)| a.ty == DataType::Any || b.ty == DataType::Any || a.ty == b.ty)
    }
}

/// Runtime value exchanged between blocks.
#[derive(Debug, Clone, PartialEq)]
pub enum DataValue {
    Number(f64),
    Integer(i64),
    Boolean(bool),
    Text(String),
    Point2D(f64, f64),
    Polygon(Vec<(f64, f64)>),
    Vector(Vec<f64>),
    Matrix(Vec<Vec<f64>>),
    Null,
}

impl DataValue {
    pub fn as_number(&self) -> Option<f64> {
        match self {
            DataValue::Number(v) => Some(*v),
            DataValue::Integer(v) => Some(*v as f64),
            _ => None,
        }
    }
}

/// Semantic version of a block.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Version {
    pub major: u32,
    pub minor: u32,
    pub patch: u32,
}

impl Version {
    pub fn new(major: u32, minor: u32, patch: u32) -> Self {
        Self { major, minor, patch }
    }
}

impl fmt::Display for Version {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}.{}.{}", self.major, self.minor, self.patch)
    }
}

/// Block category.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BlockCategory {
    Math,
    Spatial,
    Vision,
    Data,
    Control,
}

impl fmt::Display for BlockCategory {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            BlockCategory::Math => write!(f, "Math"),
            BlockCategory::Spatial => write!(f, "Spatial"),
            BlockCategory::Vision => write!(f, "Vision"),
            BlockCategory::Data => write!(f, "Data"),
            BlockCategory::Control => write!(f, "Control"),
        }
    }
}

/// Metadata describing a block.
#[derive(Debug, Clone)]
pub struct Metadata {
    pub name: String,
    pub version: Version,
    pub category: BlockCategory,
    pub description: String,
    pub author: String,
    pub tags: Vec<String>,
}

/// Errors produced by blocks.
#[derive(Debug, Clone)]
pub enum BlockError {
    InvalidInput(String),
    SchemaMismatch(String),
    ComputeFailed(String),
    NotFound(String),
}

impl fmt::Display for BlockError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            BlockError::InvalidInput(m) => write!(f, "invalid input: {}", m),
            BlockError::SchemaMismatch(m) => write!(f, "schema mismatch: {}", m),
            BlockError::ComputeFailed(m) => write!(f, "compute failed: {}", m),
            BlockError::NotFound(m) => write!(f, "not found: {}", m),
        }
    }
}

impl std::error::Error for BlockError {}

/// The core trait implemented by every logic block.
pub trait LogicBlock: Send + Sync {
    fn input_schema(&self) -> Schema;
    fn output_schema(&self) -> Schema;
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError>;
    fn metadata(&self) -> Metadata;

    /// Optional decomposition into simpler block ids.
    fn decompose(&self) -> Vec<String> {
        Vec::new()
    }

    /// Unique block id (name + version).
    fn block_id(&self) -> String {
        let m = self.metadata();
        format!("{}@{}", m.name, m.version)
    }
}

/// A type-erased block handle.
pub type BlockHandle = Box<dyn LogicBlock>;

/// Helper to build a field map from a DataValue::Vector? Keep simple.
pub fn field_map(value: &DataValue) -> BTreeMap<String, DataValue> {
    let mut map = BTreeMap::new();
    if let DataValue::Vector(v) = value {
        for (i, item) in v.iter().enumerate() {
            map.insert(format!("v{}", i), DataValue::Number(*item));
        }
    }
    map
}
