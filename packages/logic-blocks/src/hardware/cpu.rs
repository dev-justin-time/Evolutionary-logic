//! CPU implementation of logic blocks.

use crate::traits::{BlockError, DataValue};

/// CPU executor for simple numeric blocks.
pub struct CpuExecutor;

impl CpuExecutor {
    pub fn new() -> Self {
        Self
    }

    pub fn add(&self, a: f64, b: f64) -> f64 {
        a + b
    }

    pub fn multiply(&self, a: f64, b: f64) -> f64 {
        a * b
    }

    pub fn matrix_multiply(&self, a: &[Vec<f64>], b: &[Vec<f64>]) -> Result<Vec<Vec<f64>>, BlockError> {
        if a.is_empty() || b.is_empty() || a[0].len() != b.len() {
            return Err(BlockError::InvalidInput("incompatible matrix dims".into()));
        }
        let (m, k, n) = (a.len(), a[0].len(), b[0].len());
        let mut result = vec![vec![0.0; n]; m];
        for i in 0..m {
            for j in 0..n {
                let mut sum = 0.0;
                for t in 0..k {
                    sum += a[i][t] * b[t][j];
                }
                result[i][j] = sum;
            }
        }
        Ok(result)
    }

    pub fn polygon_area(&self, vertices: &[(f64, f64)]) -> f64 {
        let n = vertices.len();
        if n < 3 {
            return 0.0;
        }
        let mut sum = 0.0;
        for i in 0..n {
            let (x1, y1) = vertices[i];
            let (x2, y2) = vertices[(i + 1) % n];
            sum += x1 * y2 - x2 * y1;
        }
        (sum / 2.0).abs()
    }
}

impl Default for CpuExecutor {
    fn default() -> Self {
        Self::new()
    }
}

/// Compute helper returning DataValue.
pub fn compute_add(input: &DataValue) -> Result<DataValue, BlockError> {
    if let DataValue::Vector(v) = input {
        if v.len() >= 2 {
            return Ok(DataValue::Number(v[0] + v[1]));
        }
    }
    Err(BlockError::InvalidInput("expected vector of >=2 numbers".into()))
}
