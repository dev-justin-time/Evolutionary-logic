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

pub struct SubtractBlock;
impl LogicBlock for SubtractBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Number },
            FieldSpec { name: "b".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "difference".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                return Ok(DataValue::Number(v[0] - v[1]));
            }
        }
        Err(BlockError::InvalidInput("expected vector [a, b]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "SubtractBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Subtracts b from a".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "subtract".into()],
        }
    }
}

pub struct DivideBlock;
impl LogicBlock for DivideBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Number },
            FieldSpec { name: "b".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "quotient".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                if v[1] == 0.0 {
                    return Err(BlockError::InvalidInput("division by zero".into()));
                }
                return Ok(DataValue::Number(v[0] / v[1]));
            }
        }
        Err(BlockError::InvalidInput("expected vector [a, b]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "DivideBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Divides a by b".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "divide".into()],
        }
    }
}

pub struct PowerBlock;
impl LogicBlock for PowerBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "base".into(), ty: DataType::Number },
            FieldSpec { name: "exp".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "result".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                return Ok(DataValue::Number(v[0].powf(v[1])));
            }
        }
        Err(BlockError::InvalidInput("expected vector [base, exp]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "PowerBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Raises base to exp".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "power".into()],
        }
    }
}

pub struct SqrtBlock;
impl LogicBlock for SqrtBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "value".into(), ty: DataType::Number }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "sqrt".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        match input {
            DataValue::Number(v) => {
                if *v < 0.0 {
                    return Err(BlockError::InvalidInput("negative input".into()));
                }
                Ok(DataValue::Number(v.sqrt()))
            }
            DataValue::Vector(v) if !v.is_empty() => {
                if v[0] < 0.0 {
                    return Err(BlockError::InvalidInput("negative input".into()));
                }
                Ok(DataValue::Number(v[0].sqrt()))
            }
            _ => Err(BlockError::InvalidInput("expected number".into())),
        }
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "SqrtBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Square root".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "sqrt".into()],
        }
    }
}

pub struct ClampBlock;
impl LogicBlock for ClampBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "value".into(), ty: DataType::Number },
            FieldSpec { name: "min".into(), ty: DataType::Number },
            FieldSpec { name: "max".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "clamped".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 3 {
                let val = v[0].max(v[1]).min(v[2]);
                return Ok(DataValue::Number(val));
            }
        }
        Err(BlockError::InvalidInput("expected vector [value, min, max]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ClampBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Clamps value between min and max".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "clamp".into()],
        }
    }
}

pub struct ModuloBlock;
impl LogicBlock for ModuloBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Number },
            FieldSpec { name: "b".into(), ty: DataType::Number },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "remainder".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 2 {
                if v[1] == 0.0 {
                    return Err(BlockError::InvalidInput("modulo by zero".into()));
                }
                return Ok(DataValue::Number(v[0] % v[1]));
            }
        }
        Err(BlockError::InvalidInput("expected vector [a, b]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ModuloBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Remainder of a / b".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "modulo".into()],
        }
    }
}

pub struct RoundBlock;
impl LogicBlock for RoundBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "value".into(), ty: DataType::Number }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "rounded".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        match input {
            DataValue::Number(v) => Ok(DataValue::Number(v.round())),
            DataValue::Vector(v) if !v.is_empty() => Ok(DataValue::Number(v[0].round())),
            _ => Err(BlockError::InvalidInput("expected number".into())),
        }
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "RoundBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Rounds to nearest integer".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into(), "round".into()],
        }
    }
}
