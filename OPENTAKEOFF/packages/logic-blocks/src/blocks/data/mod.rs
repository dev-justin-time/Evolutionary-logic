//! Data blocks.

use crate::traits::{
    BlockCategory, BlockError, DataValue, DataType, FieldSpec, LogicBlock, Metadata, Schema, Version,
};

pub struct FilterBlock;
impl LogicBlock for FilterBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "filtered".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            let filtered: Vec<f64> = v.iter().copied().filter(|x| *x != 0.0).collect();
            return Ok(DataValue::Vector(filtered));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "FilterBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Filters zero values".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into()],
        }
    }
}

pub struct SortBlock;
impl LogicBlock for SortBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "sorted".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            let mut sorted = v.clone();
            sorted.sort_by(|a, b| a.partial_cmp(b).unwrap());
            return Ok(DataValue::Vector(sorted));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "SortBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Sorts ascending".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into()],
        }
    }
}

pub struct AggregateBlock;
impl LogicBlock for AggregateBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "sum".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            let sum: f64 = v.iter().sum();
            return Ok(DataValue::Number(sum));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "AggregateBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Sums values".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into()],
        }
    }
}

pub struct MeanBlock;
impl LogicBlock for MeanBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "mean".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.is_empty() { return Ok(DataValue::Number(0.0)); }
            let sum: f64 = v.iter().sum();
            return Ok(DataValue::Number(sum / v.len() as f64));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "MeanBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Arithmetic mean".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "mean".into()],
        }
    }
}

pub struct MinBlock;
impl LogicBlock for MinBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "min".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.is_empty() { return Ok(DataValue::Number(0.0)); }
            let m = v.iter().cloned().fold(f64::INFINITY, f64::min);
            return Ok(DataValue::Number(m));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "MinBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Minimum value".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "min".into()],
        }
    }
}

pub struct MaxBlock;
impl LogicBlock for MaxBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "max".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.is_empty() { return Ok(DataValue::Number(0.0)); }
            let m = v.iter().cloned().fold(f64::NEG_INFINITY, f64::max);
            return Ok(DataValue::Number(m));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "MaxBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Maximum value".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "max".into()],
        }
    }
}

pub struct UniqueBlock;
impl LogicBlock for UniqueBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "unique".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            let mut out: Vec<f64> = Vec::new();
            for x in v {
                if !out.iter().any(|y| (*y - *x).abs() < 1e-9) {
                    out.push(*x);
                }
            }
            return Ok(DataValue::Vector(out));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "UniqueBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Removes duplicate values".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "unique".into()],
        }
    }
}

pub struct CountBlock;
impl LogicBlock for CountBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "count".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            return Ok(DataValue::Number(v.len() as f64));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "CountBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Counts elements".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "count".into()],
        }
    }
}

pub struct ReverseBlock;
impl LogicBlock for ReverseBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "data".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "reversed".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            let mut out = v.clone();
            out.reverse();
            return Ok(DataValue::Vector(out));
        }
        Err(BlockError::InvalidInput("expected vector".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ReverseBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Reverses vector order".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "reverse".into()],
        }
    }
}

pub struct FlattenBlock;
impl LogicBlock for FlattenBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "matrix".into(), ty: DataType::Matrix }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "flat".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Matrix(m) = input {
            let mut out: Vec<f64> = Vec::new();
            for row in m {
                for &v in row {
                    out.push(v);
                }
            }
            return Ok(DataValue::Vector(out));
        }
        Err(BlockError::InvalidInput("expected matrix".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "FlattenBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Data,
            description: "Flattens matrix to vector".into(),
            author: "opentakeoff".into(),
            tags: vec!["data".into(), "flatten".into()],
        }
    }
}
