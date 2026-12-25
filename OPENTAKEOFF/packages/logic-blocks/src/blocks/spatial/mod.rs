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

pub struct PolygonIntersectionBlock;
impl LogicBlock for PolygonIntersectionBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygons".into(), ty: DataType::Vector }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "intersection".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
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
                let result = polygon_intersect(&a_pts, &b_pts);
                let mut out: Vec<f64> = Vec::new();
                for (x, y) in result {
                    out.push(x);
                    out.push(y);
                }
                return Ok(DataValue::Vector(out));
            }
        }
        Err(BlockError::InvalidInput("expected vector encoding two polygons".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "PolygonIntersectionBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Polygon intersection (Sutherland-Hodgman)".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "intersection".into()],
        }
    }
}

fn polygon_intersect(subject: &[(f64, f64)], clip: &[(f64, f64)]) -> Vec<(f64, f64)> {
    if subject.is_empty() || clip.is_empty() { return vec![]; }
    let mut output: Vec<(f64, f64)> = subject.to_vec();
    for i in 0..clip.len() {
        if output.is_empty() { return vec![]; }
        let edge_start = clip[i];
        let edge_end = clip[(i + 1) % clip.len()];
        let input = output;
        output = vec![];
        if input.is_empty() { continue; }
        let mut s = input[input.len() - 1];
        for e in input {
            if is_inside_half(e, edge_start, edge_end) {
                if !is_inside_half(s, edge_start, edge_end) {
                    output.push(intersect_seg(s, e, edge_start, edge_end));
                }
                output.push(e);
            } else if is_inside_half(s, edge_start, edge_end) {
                output.push(intersect_seg(s, e, edge_start, edge_end));
            }
            s = e;
        }
    }
    output
}

fn is_inside_half(p: (f64, f64), a: (f64, f64), b: (f64, f64)) -> bool {
    (b.0 - a.0) * (p.1 - a.1) - (b.1 - a.1) * (p.0 - a.0) >= 0.0
}

fn intersect_seg(p1: (f64, f64), p2: (f64, f64), p3: (f64, f64), p4: (f64, f64)) -> (f64, f64) {
    let x1 = p1.0; let y1 = p1.1;
    let x2 = p2.0; let y2 = p2.1;
    let x3 = p3.0; let y3 = p3.1;
    let x4 = p4.0; let y4 = p4.1;
    let denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4);
    if denom.abs() < 1e-10 { return p1; }
    let t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom;
    (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
}

pub struct PerimeterBlock;
impl LogicBlock for PerimeterBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "perimeter".into(), ty: DataType::Number }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            let n = pts.len();
            if n < 2 { return Ok(DataValue::Number(0.0)); }
            let mut sum = 0.0;
            for i in 0..n {
                let (x1, y1) = pts[i];
                let (x2, y2) = pts[(i + 1) % n];
                sum += ((x2 - x1).powi(2) + (y2 - y1).powi(2)).sqrt();
            }
            return Ok(DataValue::Number(sum));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "PerimeterBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Polygon perimeter".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "perimeter".into()],
        }
    }
}

pub struct CentroidBlock;
impl LogicBlock for CentroidBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "centroid".into(), ty: DataType::Point2D }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            let n = pts.len();
            if n == 0 { return Ok(DataValue::Vector(vec![0.0, 0.0])); }
            let cx = pts.iter().map(|p| p.0).sum::<f64>() / n as f64;
            let cy = pts.iter().map(|p| p.1).sum::<f64>() / n as f64;
            return Ok(DataValue::Vector(vec![cx, cy]));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "CentroidBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Polygon centroid".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "centroid".into()],
        }
    }
}

pub struct BoundingBoxBlock;
impl LogicBlock for BoundingBoxBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "bbox".into(), ty: DataType::Vector }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Polygon(pts) = input {
            if pts.is_empty() { return Ok(DataValue::Vector(vec![0.0, 0.0, 0.0, 0.0])); }
            let mut minx = f64::INFINITY;
            let mut miny = f64::INFINITY;
            let mut maxx = f64::NEG_INFINITY;
            let mut maxy = f64::NEG_INFINITY;
            for (x, y) in pts {
                minx = minx.min(*x); miny = miny.min(*y);
                maxx = maxx.max(*x); maxy = maxy.max(*y);
            }
            return Ok(DataValue::Vector(vec![minx, miny, maxx, maxy]));
        }
        Err(BlockError::InvalidInput("expected polygon".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "BoundingBoxBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Axis-aligned bounding box".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "bbox".into()],
        }
    }
}

pub struct ScaleBlock;
impl LogicBlock for ScaleBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 3 {
                let factor = v[v.len() - 1];
                let mut out: Vec<(f64, f64)> = Vec::new();
                let mut i = 0;
                while i + 1 < v.len() - 1 {
                    out.push((v[i] * factor, v[i + 1] * factor));
                    i += 2;
                }
                return Ok(DataValue::Polygon(out));
            }
        }
        Err(BlockError::InvalidInput("expected flat coords + factor".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ScaleBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Scales polygon coordinates".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "scale".into()],
        }
    }
}

pub struct TranslateBlock;
impl LogicBlock for TranslateBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 4 {
                let dx = v[v.len() - 2];
                let dy = v[v.len() - 1];
                let mut out: Vec<(f64, f64)> = Vec::new();
                let mut i = 0;
                while i + 1 < v.len() - 2 {
                    out.push((v[i] + dx, v[i + 1] + dy));
                    i += 2;
                }
                return Ok(DataValue::Polygon(out));
            }
        }
        Err(BlockError::InvalidInput("expected flat coords + dx,dy".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "TranslateBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Translates polygon coordinates".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "translate".into()],
        }
    }
}

pub struct RotateBlock;
impl LogicBlock for RotateBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 3 {
                let angle = v[v.len() - 1];
                let (sin, cos) = angle.sin_cos();
                let mut out: Vec<(f64, f64)> = Vec::new();
                let mut i = 0;
                while i + 1 < v.len() - 1 {
                    let x = v[i];
                    let y = v[i + 1];
                    out.push((x * cos - y * sin, x * sin + y * cos));
                    i += 2;
                }
                return Ok(DataValue::Polygon(out));
            }
        }
        Err(BlockError::InvalidInput("expected flat coords + angle".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "RotateBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Rotates polygon coordinates".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "rotate".into()],
        }
    }
}

pub struct ContainsPointBlock;
impl LogicBlock for ContainsPointBlock {
    fn input_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "polygon".into(), ty: DataType::Polygon }])
    }
    fn output_schema(&self) -> Schema {
        Schema::new(vec![FieldSpec { name: "contains".into(), ty: DataType::Boolean }])
    }
    fn compute(&self, input: &DataValue) -> Result<DataValue, BlockError> {
        if let DataValue::Vector(v) = input {
            if v.len() >= 4 {
                let px = v[v.len() - 2];
                let py = v[v.len() - 1];
                let mut pts: Vec<(f64, f64)> = Vec::new();
                let mut i = 0;
                while i + 1 < v.len() - 2 {
                    pts.push((v[i], v[i + 1]));
                    i += 2;
                }
                let mut inside = false;
                let n = pts.len();
                let mut j = n.saturating_sub(1);
                for i in 0..n {
                    let (xi, yi) = pts[i];
                    let (xj, yj) = pts[j];
                    if ((yi > py) != (yj > py)) && (px < (xj - xi) * (py - yi) / (yj - yi) + xi) {
                        inside = !inside;
                    }
                    j = i;
                }
                return Ok(DataValue::Boolean(inside));
            }
        }
        Err(BlockError::InvalidInput("expected flat polygon + point".into()))
    }
    fn metadata(&self) -> Metadata {
        Metadata {
            name: "ContainsPointBlock".into(),
            version: Version::new(1, 0, 0),
            category: BlockCategory::Spatial,
            description: "Point-in-polygon test".into(),
            author: "opentakeoff".into(),
            tags: vec!["spatial".into(), "contains".into()],
        }
    }
}
