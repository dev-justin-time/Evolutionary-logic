//! Hardware recommendation engine.

#[derive(Debug, Clone)]
pub struct TaskReq {
    pub polygons: usize,
    pub is_ml: bool,
}

#[derive(Debug, Clone)]
pub struct Recommendation {
    pub target: String,
    pub reason: String,
    pub estimated_speedup: f64,
}

pub struct Recommender;

impl Recommender {
    pub fn new() -> Self { Self }

    pub fn recommend(&self, req: &TaskReq, gpu_available: bool) -> Recommendation {
        if req.is_ml {
            return Recommendation {
                target: "TPU".into(),
                reason: "ML task".into(),
                estimated_speedup: 5.0,
            };
        }
        if req.polygons > 10_000 && gpu_available {
            return Recommendation {
                target: "GPU".into(),
                reason: format!("{} polygons exceed CPU threshold", req.polygons),
                estimated_speedup: 10.0,
            };
        }
        Recommendation {
            target: "CPU".into(),
            reason: "small workload".into(),
            estimated_speedup: 1.0,
        }
    }
}

impl Default for Recommender {
    fn default() -> Self { Self::new() }
}
