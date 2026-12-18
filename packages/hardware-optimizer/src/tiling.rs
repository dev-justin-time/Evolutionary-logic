//! Adaptive tiling for massive datasets.

pub struct Tiler {
    pub tile_size: usize,
}

impl Tiler {
    pub fn new(tile_size: usize) -> Self { Self { tile_size } }

    /// Split a slice into tiles.
    pub fn tiles<T: Clone>(&self, data: &[T]) -> Vec<Vec<T>> {
        data.chunks(self.tile_size).map(|c| c.to_vec()).collect()
    }

    /// Merge tile results by concatenation.
    pub fn merge<T>(tiles: Vec<Vec<T>>) -> Vec<T> {
        tiles.into_iter().flatten().collect()
    }

    /// Optimize tile size based on available VRAM (bytes).
    pub fn optimize_tile_size(&mut self, item_bytes: usize, vram_bytes: usize) {
        if item_bytes == 0 { return; }
        let max_items = vram_bytes / item_bytes;
        self.tile_size = max_items.max(1).min(1_000_000);
    }
}

impl Default for Tiler {
    fn default() -> Self { Self { tile_size: 1000 } }
}
