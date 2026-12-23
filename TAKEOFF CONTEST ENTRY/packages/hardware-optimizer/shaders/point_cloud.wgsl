// WGSL: point cloud transform (scale + translate)
struct Params { n: u32, sx: f32, sy: f32, sz: f32, tx: f32, ty: f32, tz: f32, }
@group(0) @binding(0) var<storage, read> pts: array<f32>;
@group(0) @binding(1) var<storage, read_write> out: array<f32>;
@group(0) @binding(2) var<uniform> params: Params;

@compute @workgroup_size(64)
fn point_cloud(@builtin(global_invocation_id) gid: vec3<u32>) {
    let i = gid.x;
    if (i >= params.n) { return; }
    let b = i * 3u;
    out[b + 0u] = pts[b + 0u] * params.sx + params.tx;
    out[b + 1u] = pts[b + 1u] * params.sy + params.ty;
    out[b + 2u] = pts[b + 2u] * params.sz + params.tz;
}