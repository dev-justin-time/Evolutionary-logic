//! Spatial blocks.

use crate::traits::{
    BlockCategory, BlockError, DataValue, DataType, FieldSpec, LogicBlock, Metadata, Schema, Version,
};

pub struct VertexSortBlock;
impl LogicBlock for VertexSortBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            let mut sorted = pts.clone();
            // sort by x then y (simple, not CCW; placeholder)
            sorted.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap().then(a.1.partial_cmp(&b.1).unwrap()));
            return Ok(DataValue::Polygon(sorted));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "VertexSortBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Sorts polygon vertices".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into()],
        }
    }
}

pub struct ShoelaceBlock;
impl LogicBlock for ShoelaceBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "signed_area".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            let n = pts.len();
            if n < 3 {
                return Ok(DataValue::Number(0.0));
            }
            let mut sum = 0.0;
            for i in 0..n {
                let (x1, y1) = pts[i];
                let (x2, y2) = pts[(i + 1) % n];
                sum += x1 * y2 - x2 * y1;
            }
            return Ok(DataValue::Number(sum / 2.0));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ShoelaceBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Shoelace signed area".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into()],
        }
    }
}

pub struct AbsBlock;
impl LogicBlock for AbsBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "value".into(), ty: DataType::Number }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "abs".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        match input {
            DataValue::Number(v) => Ok(DataValue::Number(v.abs())),
            DataValue::Vector(v) if !v.is_empty() => Ok(DataValue::Number(v[0].abs())),
            _ => Err(BlockError::InvalidInput("expected number".into())),
        }
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "AbsBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Math,
            description: "Absolute value".into(),
            author: "opentakeoff".into(),
            tags: vec!["math".into()],
        }
    }
}

pub struct PolygonAreaBlock;
impl LogicBlock for PolygonAreaBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "area".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            let n = pts.len();
            if n < 3 {
                return Ok(DataValue::Number(0.0));
            }
            let mut sum = 0.0;
            for i in 0..n {
                let (x1, y1) = pts[i];
                let (x2, y2) = pts[(i + 1) % n];
                sum += x1 * y2 - x2 * y1;
            }
            return Ok(DataValue::Number((sum / 2.0).abs()));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "PolygonAreaBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Polygon area via shoelace".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "area".into()],
        }
    }
    fn decompose(&self) -> Vec<String> {
        vec!["VertexSortBlock".into(), "ShoelaceBlock".into(), "AbsBlock".into()]
    }
}

pub struct IntersectionBlock;
impl LogicBlock for IntersectionBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "a".into(), ty: DataType::Polygon },
            FieldSpec { name: "b".into(), ty: DataType::Polygon },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "intersects".into(), ty: DataType::Boolean }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        // Simplified: accept a vector of two polygons? Use Polygon input only -> false placeholder.
        // Real impl would take two polygons; here check non-empty.
        let _ = input;
        Ok(DataValue::Boolean(false))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "IntersectionBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Polygon intersection test".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "clash".into()],
        }
    }
}

pub struct DistanceBlock;
impl LogicBlock for DistanceBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![
            FieldSpec { name: "p1".into(), ty: DataType::Point2D },
            FieldSpec { name: "p2".into(), ty: DataType::Point2D },
        ])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "distance".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 4 {
                let dx = v[0] - v[2];
                let dy = v[1] - v[3];
                return Ok(DataValue::Number((dx * dx + dy * dy).sqrt()));
            }
        }
        Err(BlockError::InvalidInput("expected [x1,y1,x2,y2]".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "DistanceBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Euclidean distance".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into()],
        }
    }
}
