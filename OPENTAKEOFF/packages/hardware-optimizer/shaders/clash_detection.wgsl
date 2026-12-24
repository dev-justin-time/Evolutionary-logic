// WGSL: polygon intersection test (AABB overlap)
struct Params { n: u32, }
@group(0) @binding(0) var<storage, read> a: array<f32>;
@group(0) @binding(1) var<storage, read> b: array<f32>;
@group(0) @binding(2) var<storage, read_write> out: array<u32>;
@group(0) @binding(3) var<uniform> params: Params;

@compute @workgroup_size(64)
fn clash_detect(@builtin(global_invocation_id) gid: vec3<u32>) {
    let i = gid.x;
    if (i >= params.n) { return; }
    let ia = i * 4u;
    let ib = i * 4u;
    let ax0 = a[ia]; let ay0 = a[ia+1u]; let ax1 = a[ia+2u]; let ay1 = a[ia+3u];
    let bx0 = b[ib]; let by0 = b[ib+1u]; let bx1 = b[ib+2u]; let by1 = b[ib+3u];
    var clash: u32 = 0u;
    if (!(ax1 < bx0 || bx1 < ax0 || ay1 < by0 || by1 < ay0)) { clash = 1u; }
    out[i] = clash;
}