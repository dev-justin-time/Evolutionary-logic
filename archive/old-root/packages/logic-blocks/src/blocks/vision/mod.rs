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
        // Sobel edge detection on a flat row-major Matrix (values 0..255).
        if let DataValue::Matrix(m) = input {
            let rows = m.len();
            if rows == 0 { return Ok(DataValue::Matrix(vec![])); }
            let cols = m[0].len();
            if cols == 0 { return Ok(DataValue::Matrix(vec![vec![0.0; cols]; rows])); }
            // grayscale ensure
            let mut out = vec![vec![0.0f64; cols]; rows];
            for r in 1..rows.saturating_sub(1) {
                for c in 1..cols.saturating_sub(1) {
                    let gx = -m[r-1][c-1] + m[r-1][c+1]
                           - 2.0*m[r][c-1] + 2.0*m[r][c+1]
                           - m[r+1][c-1] + m[r+1][c+1];
                    let gy = -m[r-1][c-1] - 2.0*m[r-1][c] - m[r-1][c+1]
                           + m[r+1][c-1] + 2.0*m[r+1][c] + m[r+1][c+1];
                    let mag = (gx*gx + gy*gy).sqrt();
                    out[r][c] = mag.min(255.0);
                }
            }
            return Ok(DataValue::Matrix(out));
        }
        Err(BlockError::InvalidInput("expected matrix".into()))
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
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        // Extract contour points (non-zero edge pixels) as flat [x,y,...] vector.
        if let DataValue::Matrix(m) = input {
            let mut pts: Vec<f64> = Vec::new();
            for (r, row) in m.iter().enumerate() {
                for (c, &v) in row.iter().enumerate() {
                    if v > 0.0 {
                        pts.push(c as f64);
                        pts.push(r as f64);
                    }
                }
            }
            return Ok(DataValue::Vector(pts));
        }
        Err(BlockError::InvalidInput("expected matrix".into()))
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
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        // Basic OCR placeholder: counts high-intensity regions; real OCR needs an ML backend.
        if let DataValue::Matrix(m) = input {
            let mut n = 0usize;
            for row in m {
                for &v in row {
                    if v > 127.0 { n += 1; }
                }
            }
            return Ok(DataValue::Text(format!("regions:{}", n)));
        }
        Err(BlockError::InvalidInput("expected matrix".into()))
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
