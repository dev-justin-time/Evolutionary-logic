//! GPU benchmark placeholder (CPU fallback).

fn main() {
    let n = 1000usize;
    let a: Vec<f64> = (0..n).map(|i| i as f64).collect();
    let b: Vec<f64> = (0..n).map(|i| (i + 1) as f64).collect();
    let start = std::time::Instant::now();
    let mut s = 0.0;
    for _ in 0..100 {
        s += a.iter().zip(&b).map(|(x, y)| x * y).sum::<f64>();
    }
    let elapsed = start.elapsed();
    println!("gpu bench (fallback): sum={} elapsed={:?}", s, elapsed);
}