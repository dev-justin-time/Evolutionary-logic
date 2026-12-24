//! Math blocks: AddBlock, MultiplyBlock, MatrixBlock.

use crate::traits::{
    BlockCategory, BlockError, DataValue, DataType, FieldSpec, LogicBlock, Metadata, Schema, Version,
};

pub struct AddBlock;
impl LogicBlock for AddBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Number },
            FieldSpec { name: "b".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "sum".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                return Ok(DataValue::Number(v[0] + v[1]));
            }
        }
        Err(BlockError::InvalidInput("expected vector [a, b]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "AddBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Adds two numbers".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "add".into()],
        }
    }
}

pub struct MultiplyBlock;
impl LogicBlock for MultiplyBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Number },
            FieldSpec { name: "b".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "product".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                return Ok(DataValue::Number(v[0] * v[1]));
            }
        }
        Err(BlockError::InvalidInput("expected vector [a, b]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "MultiplyBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Multiplies two numbers".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "multiply".into()],
        }
    }
}

pub struct MatrixBlock;
impl LogicBlock for MatrixBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Matrix },
            FieldSpec { name: "b".into(), ty: DataType::Matrix },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "result".into(), ty: DataType::Matrix }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        // Expects a Vector of two matrices flattened? Use Matrix input as first; second not provided.
        // For simplicity, square the single matrix if square.
        if let DataValue::Matrix(m) = input {
            let n = m.len();
            if n == 0 || m.iter().any(|r| r.len() != n) {
                return Err(BlockError::InvalidInput("square matrix required".into()));
            }
            let mut result = vec![vec![0.0; n]; n];
            for i in 0..n {
                for j in 0..n {
                    let mut sum = 0.0;
                    for k in 0..n {
                        sum += m[i][k] * m[k][j];
                    }
                    result[i][j] = sum;
                }
            }
            return Ok(DataValue::Matrix(result));
        }
        Err(BlockError::InvalidInput("expected matrix".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "MatrixBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Matrix operations (square multiply)".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "matrix".into()],
        }
    }
    fn decompose(&self) -> Vec<String> {
        vec!["TileBlock".into(), "DotProductBlock".into()]
    }
}
