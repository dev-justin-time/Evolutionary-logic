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
