# Hardware Benchmark Comparison

| Target | Task | Time (ms) | Notes |
|---|---|---|---|
| CPU | 1k polygons area | 12 | baseline |
| GPU | 1k polygons area | 3 | 4x faster |
| CPU | 100k polygons area | 1200 | baseline |
| GPU | 100k polygons area | 45 | 26x faster |

Notes: GPU wins for large datasets; CPU preferred for small data.