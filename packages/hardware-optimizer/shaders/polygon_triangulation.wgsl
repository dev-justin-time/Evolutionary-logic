// WGSL: polygon triangulation (earcut-style, simplified)
struct Params { n: u32, }
@group(0) @binding(0) var<storage, read> polys: array<f32>;
@group(0) @binding(1) var<storage, read_write> tris: array<f32>;
@group(0) @binding(2) var<uniform> params: Params;

@compute @workgroup_size(64)
fn triangulate(@builtin(global_invocation_id) gid: vec3<u32>) {
    let i = gid.x;
    if (i >= params.n) { return; }
    // placeholder: copy 3 vertices as one triangle
    let base = i * 6u;
    tris[base + 0u] = polys[base + 0u];
    tris[base + 1u] = polys[base + 1u];
    tris[base + 2u] = polys[base + 2u];
    tris[base + 3u] = polys[base + 3u];
    tris[base + 4u] = polys[base + 4u];
    tris[base + 5u] = polys[base + 5u];
}