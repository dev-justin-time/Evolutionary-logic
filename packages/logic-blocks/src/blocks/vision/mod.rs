//! Vision blocks.

use crate::traits::{
    BlockCategory, BlockError, DataValue, DataType, FieldSpec, LogicBlock, Metadata, Schema, Version,
};

pub struct EdgeDetectBlock;
impl LogicBlock for EdgeDetectBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "image".into(), ty: DataType::Matrix }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "edges".into(), ty: DataType::Matrix }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        // Placeholder: return input unchanged
        Ok(input.clone())
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "EdgeDetectBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Vision,
            description: "Edge detection (placeholder)".into(),
            author: "opentakeoff".into(),
            tags: vec!["vision".into()],
        }
    }
}

pub struct ContourBlock;
impl LogicBlock for ContourBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "edges".into(), ty: DataType::Matrix }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "contours".into(), ty: DataType::Vector }])
    }
    fn compute(&self, _input: &DataValue) -> Result<DataValue, BlockError> {
        Ok(DataValue::Vector(vec![]))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ContourBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Vision,
            description: "Contour extraction (placeholder)".into(),
            author: "opentakeoff".into(),
            tags: vec!["vision".into()],
        }
    }
}

pub struct OCRBlock;
impl LogicBlock for OCRBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "image".into(), ty: DataType::Matrix }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "text".into(), ty: DataType::Text }])
    }
    fn compute(&self, _input: &DataValue) -> Result<DataValue, BlockError> {
        Ok(DataValue::Text(String::new()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "OCRBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Vision,
            description: "OCR (placeholder)".into(),
            author: "opentakeoff".into(),
            tags: vec!["vision".into(), "ocr".into()],
        }
    }
}
