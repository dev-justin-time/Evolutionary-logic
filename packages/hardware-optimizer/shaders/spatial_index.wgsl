// WGSL: spatial index query (R-tree style placeholder)
struct Params { n: u32, qminx: f32, qminy: f32, qmaxx: f32, qmaxy: f32, }
@group(0) @binding(0) var<storage, read> boxes: array<f32>;
@group(0) @binding(1) var<storage, read_write> hits: array<u32>;
@group(0) @binding(2) var<uniform> params: Params;

@compute @workgroup_size(64)
fn spatial_index(@builtin(global_invocation_id) gid: vec3<u32>) {
    let i = gid.x;
    if (i >= params.n) { return; }
    let b = i * 4u;
    let minx = boxes[b + 0u];
    let miny = boxes[b + 1u];
    let maxx = boxes[b + 2u];
    let maxy = boxes[b + 3u];
    var hit: u32 = 0u;
    if (!(maxx < params.qminx || minx > params.qmaxx || maxy < params.qminy || miny > params.qmaxy)) {
        hit = 1u;
    }
    hits[i] = hit;
}