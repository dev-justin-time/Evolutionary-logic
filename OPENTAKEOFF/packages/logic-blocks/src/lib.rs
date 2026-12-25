//! logic-blocks crate.
//!

pub mod blocks;
pub mod composer;
pub mod hardware;
pub mod optimizer;
pub mod registry;
pub mod traits;

use crate::blocks::data::{AggregateBlock, CountBlock, FilterBlock, FlattenBlock, MaxBlock, MeanBlock, MinBlock, ReverseBlock, SortBlock, UniqueBlock};
use crate::blocks::math::{AddBlock, ClampBlock, DivideBlock, MatrixBlock, ModuloBlock, MultiplyBlock, PowerBlock, RoundBlock, SqrtBlock, SubtractBlock};
use crate::blocks::spatial::{AbsBlock, BoundingBoxBlock, CentroidBlock, ContainsPointBlock, DistanceBlock, IntersectionBlock, PerimeterBlock, PolygonAreaBlock, PolygonIntersectionBlock, RotateBlock, ScaleBlock, ShoelaceBlock, TranslateBlock, VertexSortBlock};
use crate::blocks::vision::{BlurBlock, ContourBlock, DilateBlock, EdgeDetectBlock, InvertBlock, OCRBlock, ThresholdBlock};
use crate::traits::LogicBlock;

/// All available system logic blocks (cross-referenced catalog).
pub fn system_blocks() -> Vec<Box<dyn LogicBlock>> {
    vec![
        Box::new(AddBlock),
        Box::new(MultiplyBlock),
        Box::new(MatrixBlock),
        Box::new(SubtractBlock),
        Box::new(DivideBlock),
        Box::new(PowerBlock),
        Box::new(SqrtBlock),
        Box::new(ClampBlock),
        Box::new(ModuloBlock),
        Box::new(RoundBlock),
        Box::new(FilterBlock),
        Box::new(SortBlock),
        Box::new(AggregateBlock),
        Box::new(MeanBlock),
        Box::new(MinBlock),
        Box::new(MaxBlock),
        Box::new(UniqueBlock),
        Box::new(CountBlock),
        Box::new(ReverseBlock),
        Box::new(FlattenBlock),
        Box::new(VertexSortBlock),
        Box::new(ShoelaceBlock),
        Box::new(AbsBlock),
        Box::new(PolygonAreaBlock),
        Box::new(IntersectionBlock),
        Box::new(PolygonIntersectionBlock),
        Box::new(DistanceBlock),
        Box::new(PerimeterBlock),
        Box::new(CentroidBlock),
        Box::new(BoundingBoxBlock),
        Box::new(ScaleBlock),
        Box::new(TranslateBlock),
        Box::new(RotateBlock),
        Box::new(ContainsPointBlock),
        Box::new(EdgeDetectBlock),
        Box::new(ContourBlock),
        Box::new(OCRBlock),
        Box::new(ThresholdBlock),
        Box::new(InvertBlock),
        Box::new(BlurBlock),
        Box::new(DilateBlock),
    ]
}

/// Names of available system logic blocks.
pub fn system_block_names() -> Vec<String> {
    system_blocks().iter().map(|b| b.metadata().name).collect()
}

// ---- C ABI bridge (for Python ctypes) ----
use std::ffi::CString;
use std::os::raw::c_char;

#[no_mangle]
pub extern "C" fn lb_version() -> *mut c_char {
    let v = env!("CARGO_PKG_VERSION");
    CString::new(v).unwrap().into_raw()
}

#[no_mangle]
pub extern "C" fn lb_block_names() -> *mut c_char {
    let names = system_block_names();
    let json = serde_json::to_string(&names).unwrap_or_else(|_| "[]".to_string());
    CString::new(json).unwrap().into_raw()
}

#[no_mangle]
pub extern "C" fn lb_free_string(ptr: *mut c_char) {
    if ptr.is_null() { return; }
    unsafe { let _ = CString::from_raw(ptr); }
}

#[no_mangle]
pub extern "C" fn lb_add(a: f64, b: f64) -> f64 {
    a + b
}

#[cfg(test)]
mod tests {
    use crate::blocks::math::AddBlock;
    use crate::composer::BlockChain;
    use crate::traits::DataValue;

    #[test]
    fn add_block_chain() {
        let mut chain = BlockChain::new("t");
        chain.push(AddBlock).unwrap();
        let out = chain.execute(&DataValue::Vector(vec![2.0, 3.0])).unwrap();
        assert_eq!(out, DataValue::Number(5.0));
    }
}
