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
            // CCW sort around centroid (Graham scan ordering)
            let n = sorted.len();
            if n == 0 { return Ok(DataValue::Polygon(sorted)); }
            let cx = sorted.iter().map(|p| p.0).sum::<f64>() / n as f64;
            let cy = sorted.iter().map(|p| p.1).sum::<f64>() / n as f64;
            sorted.sort_by(|a, b| {
                let ang_a = (a.1 - cy).atan2(a.0 - cx);
                let ang_b = (b.1 - cy).atan2(b.0 - cx);
                ang_a.partial_cmp(&ang_b).unwrap_or(std::cmp::Ordering::Equal)
            });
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
        // Accepts a flat vector encoding two polygons: [x1,y1,...,xN,yN, u1,v1,...,uM,vM].
        // Returns true if any segment of polygon A intersects any segment of polygon B.
        if let DataValue::Vector(v) = input {
            if v.len() >= 8 {
                let half = v.len() / 2;
                let (a, b) = v.split_at(half);
                let mut a_pts: Vec<(f64, f64)> = Vec::new();
                let mut i = 0;
                while i + 1 < a.len() {
                    a_pts.push((a[i], a[i + 1]));
                    i += 2;
                }
                let mut b_pts: Vec<(f64, f64)> = Vec::new();
                let mut j = 0;
                while j + 1 < b.len() {
                    b_pts.push((b[j], b[j + 1]));
                    j += 2;
                }
                let na = a_pts.len();
                let nb = b_pts.len();
                for i in 0..na {
                    let p1 = a_pts[i];
                    let p2 = a_pts[(i + 1) % na];
                    for k in 0..nb {
                        let q1 = b_pts[k];
                        let q2 = b_pts[(k + 1) % nb];
                        if segments_intersect(p1, p2, q1, q2) {
                            return Ok(DataValue::Boolean(true));
                        }
                    }
                }
                return Ok(DataValue::Boolean(false));
            }
        }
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

fn orient(a: (f64, f64), b: (f64, f64), c: (f64, f64)) -> f64 {
    (b.0 - a.0) * (c.1 - a.1) - (b.1 - a.1) * (c.0 - a.0)
}

fn on_segment(a: (f64, f64), b: (f64, f64), c: (f64, f64)) -> bool {
    b.0 <= a.0.max(c.0) && b.0 >= a.0.min(c.0) && b.1 <= a.1.max(c.1) && b.1 >= a.1.min(c.1)
}

fn segments_intersect(p1: (f64, f64), p2: (f64, f64), q1: (f64, f64), q2: (f64, f64)) -> bool {
    let d1 = orient(q1, q2, p1);
    let d2 = orient(q1, q2, p2);
    let d3 = orient(p1, p2, q1);
    let d4 = orient(p1, p2, q2);
    if ((d1 > 0.0) != (d2 > 0.0)) && ((d3 > 0.0) != (d4 > 0.0)) {
        return true;
    }
    if d1 == 0.0 && on_segment(q1, p1, q2) {
        return true;
    }
    if d2 == 0.0 && on_segment(q1, p2, q2) {
        return true;
    }
    if d3 == 0.0 && on_segment(p1, q1, p2) {
        return true;
    }
    if d4 == 0.0 && on_segment(p1, q2, p2) {
        return true;
    }
    false
}
