// 2D Drawing Canvas Setup
const canvas2d = document.getElementById('canvas2d');
const ctx = canvas2d.getContext('2d');

// State variables
let currentTool = 'line';
let isDrawing = false;
let startX, startY;
let shapes = [];
let currentShape = null;
let extrusionDepth = 50;

// Three.js variables
let scene, camera, renderer, wireframeGroup;
let isAutoRotating = false;
let isDragging = false;
let previousMousePosition = { x: 0, y: 0 };

// Tool buttons
const toolButtons = {
    line: document.getElementById('lineTool'),
    rect: document.getElementById('rectTool'),
    circle: document.getElementById('circleTool'),
    polygon: document.getElementById('polygonTool')
};

// Initialize 2D canvas
function initCanvas2D() {
    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
}

// Tool selection
Object.keys(toolButtons).forEach(tool => {
    toolButtons[tool].addEventListener('click', () => {
        currentTool = tool;
        Object.values(toolButtons).forEach(btn => {
            btn.classList.remove('active', 'bg-blue-600');
            btn.classList.add('bg-gray-700');
        });
        toolButtons[tool].classList.add('active', 'bg-blue-600');
        toolButtons[tool].classList.remove('bg-gray-700');
    });
});

// Canvas event listeners
canvas2d.addEventListener('mousedown', startDrawing);
canvas2d.addEventListener('mousemove', draw);
canvas2d.addEventListener('mouseup', stopDrawing);
canvas2d.addEventListener('mouseleave', stopDrawing);

function startDrawing(e) {
    isDrawing = true;
    const rect = canvas2d.getBoundingClientRect();
    startX = e.clientX - rect.left;
    startY = e.clientY - rect.top;
    
    if (currentTool === 'polygon') {
        if (!currentShape) {
            currentShape = {
                type: 'polygon',
                points: [{ x: startX, y: startY }]
            };
        } else {
            currentShape.points.push({ x: startX, y: startY });
        }
    }
}

function draw(e) {
    if (!isDrawing) return;
    
    const rect = canvas2d.getBoundingClientRect();
    const currentX = e.clientX - rect.left;
    const currentY = e.clientY - rect.top;
    
    // Redraw all shapes
    redrawCanvas();
    
    // Draw current shape preview
    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    
    if (currentTool === 'line') {
        ctx.beginPath();
        ctx.moveTo(startX, startY);
        ctx.lineTo(currentX, currentY);
        ctx.stroke();
    } else if (currentTool === 'rect') {
        ctx.strokeRect(startX, startY, currentX - startX, currentY - startY);
    } else if (currentTool === 'circle') {
        const radius = Math.sqrt(Math.pow(currentX - startX, 2) + Math.pow(currentY - startY, 2));
        ctx.beginPath();
        ctx.arc(startX, startY, radius, 0, Math.PI * 2);
        ctx.stroke();
    } else if (currentTool === 'polygon' && currentShape) {
        ctx.beginPath();
        ctx.moveTo(currentShape.points[0].x, currentShape.points[0].y);
        for (let i = 1; i < currentShape.points.length; i++) {
            ctx.lineTo(currentShape.points[i].x, currentShape.points[i].y);
        }
        ctx.lineTo(currentX, currentY);
        ctx.stroke();
    }
}

function stopDrawing(e) {
    if (!isDrawing) return;
    
    const rect = canvas2d.getBoundingClientRect();
    const endX = e.clientX - rect.left;
    const endY = e.clientY - rect.top;
    
    if (currentTool !== 'polygon') {
        const shape = {
            type: currentTool,
            startX: startX,
            startY: startY,
            endX: endX,
            endY: endY
        };
        
        if (currentTool === 'circle') {
            shape.radius = Math.sqrt(Math.pow(endX - startX, 2) + Math.pow(endY - startY, 2));
        }
        
        shapes.push(shape);
    }
    
    isDrawing = false;
    redrawCanvas();
}

function redrawCanvas() {
    ctx.clearRect(0, 0, canvas2d.width, canvas2d.height);
    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    
    shapes.forEach(shape => {
        if (shape.type === 'line') {
            ctx.beginPath();
            ctx.moveTo(shape.startX, shape.startY);
            ctx.lineTo(shape.endX, shape.endY);
            ctx.stroke();
        } else if (shape.type === 'rect') {
            ctx.strokeRect(shape.startX, shape.startY, shape.endX - shape.startX, shape.endY - shape.startY);
        } else if (shape.type === 'circle') {
            ctx.beginPath();
            ctx.arc(shape.startX, shape.startY, shape.radius, 0, Math.PI * 2);
            ctx.stroke();
        } else if (shape.type === 'polygon') {
            ctx.beginPath();
            ctx.moveTo(shape.points[0].x, shape.points[0].y);
            for (let i = 1; i < shape.points.length; i++) {
                ctx.lineTo(shape.points[i].x, shape.points[i].y);
            }
            ctx.closePath();
            ctx.stroke();
        }
    });
    
    // Draw current polygon being created
    if (currentShape && currentTool === 'polygon') {
        ctx.beginPath();
        ctx.moveTo(currentShape.points[0].x, currentShape.points[0].y);
        for (let i = 1; i < currentShape.points.length; i++) {
            ctx.lineTo(currentShape.points[i].x, currentShape.points[i].y);
        }
        ctx.stroke();
    }
}

// Double-click to finish polygon
canvas2d.addEventListener('dblclick', () => {
    if (currentTool === 'polygon' && currentShape && currentShape.points.length >= 3) {
        shapes.push({ ...currentShape });
        currentShape = null;
        redrawCanvas();
    }
});

// Clear button
document.getElementById('clearBtn').addEventListener('click', () => {
    shapes = [];
    currentShape = null;
    redrawCanvas();
    clear3D();
});

// Depth slider
document.getElementById('depthSlider').addEventListener('input', (e) => {
    extrusionDepth = parseInt(e.target.value);
    document.getElementById('depthValue').textContent = extrusionDepth;
});

// Initialize Three.js
function initThreeJS() {
    const container = document.getElementById('canvas3d');
    const width = container.clientWidth;
    const height = container.clientHeight;
    
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1f2937);
    
    camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    camera.position.set(0, 0, 500);
    
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    container.appendChild(renderer.domElement);
    
    wireframeGroup = new THREE.Group();
    scene.add(wireframeGroup);
    
    // Add grid helper
    const gridHelper = new THREE.GridHelper(500, 20, 0x444444, 0x333333);
    gridHelper.rotation.x = Math.PI / 2;
    scene.add(gridHelper);
    
    // Mouse controls for 3D
    renderer.domElement.addEventListener('mousedown', onMouseDown);
    renderer.domElement.addEventListener('mousemove', onMouseMove);
    renderer.domElement.addEventListener('mouseup', onMouseUp);
    renderer.domElement.addEventListener('wheel', onMouseWheel);
    renderer.domElement.addEventListener('contextmenu', (e) => e.preventDefault());
    
    animate();
}

function onMouseDown(e) {
    isDragging = true;
    previousMousePosition = { x: e.clientX, y: e.clientY };
}

function onMouseMove(e) {
    if (!isDragging) return;
    
    const deltaX = e.clientX - previousMousePosition.x;
    const deltaY = e.clientY - previousMousePosition.y;
    
    if (e.buttons === 1) { // Left click - rotate
        wireframeGroup.rotation.y += deltaX * 0.01;
        wireframeGroup.rotation.x += deltaY * 0.01;
    } else if (e.buttons === 2) { // Right click - pan
        camera.position.x -= deltaX * 0.5;
        camera.position.y += deltaY * 0.5;
    }
    
    previousMousePosition = { x: e.clientX, y: e.clientY };
}

function onMouseUp() {
    isDragging = false;
}

function onMouseWheel(e) {
    camera.position.z += e.deltaY * 0.5;
    camera.position.z = Math.max(100, Math.min(1000, camera.position.z));
}

function animate() {
    requestAnimationFrame(animate);
    
    if (isAutoRotating) {
        wireframeGroup.rotation.y += 0.005;
    }
    
    renderer.render(scene, camera);
}

// Convert 2D to 3D
document.getElementById('convertBtn').addEventListener('click', convertTo3D);

function convertTo3D() {
    clear3D();
    
    const wireframeColor = document.getElementById('wireframeColor').value;
    const lineWidth = parseInt(document.getElementById('lineWidth').value);
    
    shapes.forEach(shape => {
        if (shape.type === 'line') {
            createLineWireframe(shape, wireframeColor);
        } else if (shape.type === 'rect') {
            createRectWireframe(shape, extrusionDepth, wireframeColor);
        } else if (shape.type === 'circle') {
            createCircleWireframe(shape, extrusionDepth, wireframeColor);
        } else if (shape.type === 'polygon') {
            createPolygonWireframe(shape, extrusionDepth, wireframeColor);
        }
    });
    
    // Center the wireframe
    centerWireframe();
}

function createLineWireframe(shape, color) {
    const material = new THREE.LineBasicMaterial({ color: color });
    const points = [];
    
    // Convert canvas coordinates to 3D coordinates
    const x1 = shape.startX - canvas2d.width / 2;
    const y1 = -(shape.startY - canvas2d.height / 2);
    const x2 = shape.endX - canvas2d.width / 2;
    const y2 = -(shape.endY - canvas2d.height / 2);
    
    points.push(new THREE.Vector3(x1, y1, 0));
    points.push(new THREE.Vector3(x2, y2, 0));
    
    const geometry = new THREE.BufferGeometry().setFromPoints(points);
    const line = new THREE.Line(geometry, material);
    wireframeGroup.add(line);
}

function createRectWireframe(shape, depth, color) {
    const material = new THREE.LineBasicMaterial({ color: color });
    const x = shape.startX - canvas2d.width / 2;
    const y = -(shape.startY - canvas2d.height / 2);
    const width = shape.endX - shape.startX;
    const height = shape.endY - shape.startY;
    
    // Create 8 corners of the 3D box
    const corners = [
        new THREE.Vector3(x, y, 0),
        new THREE.Vector3(x + width, y, 0),
        new THREE.Vector3(x + width, y - height, 0),
        new THREE.Vector3(x, y - height, 0),
        new THREE.Vector3(x, y, depth),
        new THREE.Vector3(x + width, y, depth),
        new THREE.Vector3(x + width, y - height, depth),
        new THREE.Vector3(x, y - height, depth)
    ];
    
    // Create edges
    const edges = [
        [0, 1], [1, 2], [2, 3], [3, 0], // Front face
        [4, 5], [5, 6], [6, 7], [7, 4], // Back face
        [0, 4], [1, 5], [2, 6], [3, 7]  // Connecting edges
    ];
    
    edges.forEach(edge => {
        const points = [corners[edge[0]], corners[edge[1]]];
        const geometry = new THREE.BufferGeometry().setFromPoints(points);
        const line = new THREE.Line(geometry, material);
        wireframeGroup.add(line);
    });
}

function createCircleWireframe(shape, depth, color) {
    const material = new THREE.LineBasicMaterial({ color: color });
    const centerX = shape.startX - canvas2d.width / 2;
    const centerY = -(shape.startY - canvas2d.height / 2);
    const radius = shape.radius;
    const segments = 32;
    
    // Create front circle
    const frontPoints = [];
    for (let i = 0; i <= segments; i++) {
        const angle = (i / segments) * Math.PI * 2;
        frontPoints.push(new THREE.Vector3(
            centerX + radius * Math.cos(angle),
            centerY + radius * Math.sin(angle),
            0
        ));
    }
    const frontGeometry = new THREE.BufferGeometry().setFromPoints(frontPoints);
    const frontCircle = new THREE.Line(frontGeometry, material);
    wireframeGroup.add(frontCircle);
    
    // Create back circle
    const backPoints = [];
    for (let i = 0; i <= segments; i++) {
        const angle = (i / segments) * Math.PI * 2;
        backPoints.push(new THREE.Vector3(
            centerX + radius * Math.cos(angle),
            centerY + radius * Math.sin(angle),
            depth
        ));
    }
    const backGeometry = new THREE.BufferGeometry().setFromPoints(backPoints);
    const backCircle = new THREE.Line(backGeometry, material);
    wireframeGroup.add(backCircle);
    
    // Create connecting lines
    for (let i = 0; i < 8; i++) {
        const angle = (i / 8) * Math.PI * 2;
        const points = [
            new THREE.Vector3(centerX + radius * Math.cos(angle), centerY + radius * Math.sin(angle), 0),
            new THREE.Vector3(centerX + radius * Math.cos(angle), centerY + radius * Math.sin(angle), depth)
        ];
        const geometry = new THREE.BufferGeometry().setFromPoints(points);
        const line = new THREE.Line(geometry, material);
        wireframeGroup.add(line);
    }
}

function createPolygonWireframe(shape, depth, color) {
    const material = new THREE.LineBasicMaterial({ color: color });
    
    // Create front polygon
    const frontPoints = shape.points.map(p => 
        new THREE.Vector3(p.x - canvas2d.width / 2, -(p.y - canvas2d.height / 2), 0)
    );
    frontPoints.push(frontPoints[0]); // Close the loop
    const frontGeometry = new THREE.BufferGeometry().setFromPoints(frontPoints);
    const frontPolygon = new THREE.Line(frontGeometry, material);
    wireframeGroup.add(frontPolygon);
    
    // Create back polygon
    const backPoints = shape.points.map(p => 
        new THREE.Vector3(p.x - canvas2d.width / 2, -(p.y - canvas2d.height / 2), depth)
    );
    backPoints.push(backPoints[0]); // Close the loop
    const backGeometry = new THREE.BufferGeometry().setFromPoints(backPoints);
    const backPolygon = new THREE.Line(backGeometry, material);
    wireframeGroup.add(backPolygon);
    
    // Create connecting lines
    shape.points.forEach(p => {
        const points = [
            new THREE.Vector3(p.x - canvas2d.width / 2, -(p.y - canvas2d.height / 2), 0),
            new THREE.Vector3(p.x - canvas2d.width / 2, -(p.y - canvas2d.height / 2), depth)
        ];
        const geometry = new THREE.BufferGeometry().setFromPoints(points);
        const line = new THREE.Line(geometry, material);
        wireframeGroup.add(line);
    });
}

function clear3D() {
    while (wireframeGroup.children.length > 0) {
        wireframeGroup.remove(wireframeGroup.children[0]);
    }
}

function centerWireframe() {
    wireframeGroup.position.set(0, 0, 0);
    wireframeGroup.rotation.set(0, 0, 0);
}

// Reset camera
document.getElementById('resetCamera').addEventListener('click', () => {
    camera.position.set(0, 0, 500);
    wireframeGroup.rotation.set(0, 0, 0);
});

// Toggle auto rotation
document.getElementById('toggleRotation').addEventListener('click', () => {
    isAutoRotating = !isAutoRotating;
    const btn = document.getElementById('toggleRotation');
    if (isAutoRotating) {
        btn.classList.remove('bg-gray-700');
        btn.classList.add('bg-green-600');
    } else {
        btn.classList.remove('bg-green-600');
        btn.classList.add('bg-gray-700');
    }
});

// Export JSON
document.getElementById('exportBtn').addEventListener('click', () => {
    const data = {
        shapes: shapes,
        extrusionDepth: extrusionDepth
    };
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'wireframe.json';
    a.click();
    URL.revokeObjectURL(url);
});

// Handle window resize
window.addEventListener('resize', () => {
    const container = document.getElementById('canvas3d');
    const width = container.clientWidth;
    const height = container.clientHeight;
    
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
});
import * as THREE from 'https://esm.sh/three@0.168.0';
import { OrbitControls } from 'https://esm.sh/three@0.168.0/examples/jsm/controls/OrbitControls.js';

const room = (typeof WebsimSocket !== 'undefined') ? new WebsimSocket() : null;

const canvas = document.getElementById('threeCanvas');
const topCanvas = document.getElementById('topView');
const sideCanvas = document.getElementById('sideView');

// Renderer
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setClearColor(0xffffff, 0);
renderer.setSize(Math.max(1, canvas.clientWidth), Math.max(1, canvas.clientHeight), false);

// Scene & Camera
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(45, Math.max(0.1, canvas.clientWidth / Math.max(1, canvas.clientHeight)), 10, 10000);
camera.position.set(1200, 900, 1200);
camera.lookAt(0, 300, 0);

// Controls
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.12;
controls.minDistance = 400;
controls.maxDistance = 5000;
controls.screenSpacePanning = false;
controls.minPolarAngle = 0.15;
controls.maxPolarAngle = Math.PI * 0.85;

// Lighting
scene.add(new THREE.AmbientLight(0xffffff, 0.6));
const dir = new THREE.DirectionalLight(0xffffff, 0.9);
dir.position.set(1200, 1600, 800);
dir.castShadow = true;
dir.shadow.mapSize.set(2048, 2048);
dir.shadow.radius = 4;
scene.add(dir);

// Ground + Grid
const groundMat = new THREE.MeshStandardMaterial({ color: 0xf3f4f6, roughness: 0.9, metalness: 0 });
const ground = new THREE.Mesh(new THREE.PlaneGeometry(10000, 10000), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const gridHelper = new THREE.GridHelper(2000, 40, 0xdddddd, 0xeeeeee);
gridHelper.position.y = 0;
scene.add(gridHelper);

// State
const objects = [];
let selected = null;
let idCounter = 1;
let snap = true;
let gridSize = parseFloat(document.getElementById('gridSize')?.value) || 50; // mm default

// Units: internal units = mm
let currentUnits = document.getElementById('units')?.value || 'mm';
function toScene(mm){ return mm; } // 1 scene unit = 1 mm
function fromScene(val){ return val; }

function mmToUI(mm, units){
  if(units === 'mm') return mm;
  if(units === 'cm') return mm / 10;
  if(units === 'in') return mm / 25.4;
  return mm;
}
function uiToMm(val, units){
  if(units === 'mm') return val;
  if(units === 'cm') return val * 10;
  if(units === 'in') return val * 25.4;
  return val;
}

// Materials
function makeMat(hex){ return new THREE.MeshStandardMaterial({ color: hex, metalness: 0.1, roughness: 0.65 }); }

// Add primitives
function addPanel({ w = 600, h = 800, d = 18, position = [0, 400, 0], color = 0xc89f6b, name = null } = {}){
  const geom = new THREE.BoxGeometry(toScene(w), toScene(h), toScene(d));
  const mesh = new THREE.Mesh(geom, makeMat(color));
  mesh.userData = { type: 'panel', w, h, d, name: name || `Panel ${idCounter++}` };
  mesh.position.set(toScene(position[0]), toScene(position[1]), toScene(position[2]));
  mesh.castShadow = true;
  scene.add(mesh);
  objects.push(mesh);
  selectObject(mesh);
  drawOrthos();
  return mesh;
}
function addShelf({ w = 800, d = 300, t = 18, y = 300, color = 0x9aa2a6, name = null } = {}){
  const geom = new THREE.BoxGeometry(toScene(w), toScene(t), toScene(d));
  const mesh = new THREE.Mesh(geom, makeMat(color));
  mesh.userData = { type: 'shelf', w, h: t, d, name: name || `Shelf ${idCounter++}` };
  mesh.position.set(0, toScene(y), 0);
  mesh.castShadow = true;
  scene.add(mesh);
  objects.push(mesh);
  selectObject(mesh);
  drawOrthos();
  return mesh;
}

// Selection & Raycasting
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

canvas.addEventListener('pointerdown', (e) => {
  if (e.button !== 0) return;
  const rect = canvas.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(objects, false);
  selectObject(hits.length ? hits[0].object : null);
});

function selectObject(obj){
  if (selected && selected.material && selected.material.emissive) selected.material.emissive.setHex(0x000000);
  selected = obj;
  const units = document.getElementById('units')?.value || currentUnits;
  document.getElementById('unitHint').innerText = `Units: ${units}`;
  if (selected) {
    if (selected.material && selected.material.emissive) selected.material.emissive = new THREE.Color(0x334455);
    document.getElementById('selectedName').innerText = selected.userData.name || 'Selected';
    const w_mm = selected.userData.w !== undefined ? selected.userData.w : (selected.geometry.parameters.width || 0);
    const h_mm = selected.userData.h !== undefined ? selected.userData.h : (selected.geometry.parameters.height || 0);
    const d_mm = selected.userData.d !== undefined ? selected.userData.d : (selected.geometry.parameters.depth || 0);
    const th_mm = selected.userData.thickness !== undefined ? selected.userData.thickness : 18;
    document.getElementById('width').value = Number(mmToUI(w_mm, units).toFixed(3));
    document.getElementById('height').value = Number(mmToUI(h_mm, units).toFixed(3));
    document.getElementById('depth').value = Number(mmToUI(d_mm, units).toFixed(3));
    document.getElementById('thickness').value = Number(mmToUI(th_mm, units).toFixed(3));
    document.getElementById('color').value = '#'+selected.material.color.getHexString();
  } else {
    document.getElementById('selectedName').innerText = 'None';
  }
}

// UI bindings
document.getElementById('addBox')?.addEventListener('click', () => addPanel());
document.getElementById('addShelf')?.addEventListener('click', () => addShelf());
document.getElementById('delete')?.addEventListener('click', () => {
  if (!selected) return;
  try { selected.geometry?.dispose(); } catch(e){}
  try { selected.material?.dispose(); } catch(e){}
  scene.remove(selected);
  const idx = objects.indexOf(selected);
  if (idx >= 0) objects.splice(idx, 1);
  selectObject(null);
  drawOrthos();
});

document.getElementById('apply')?.addEventListener('click', () => {
  if (!selected) return;
  const units = document.getElementById('units')?.value || currentUnits;
  const wv_ui = parseFloat(document.getElementById('width')?.value) || 100;
  const hv_ui = parseFloat(document.getElementById('height')?.value) || 100;
  const dv_ui = parseFloat(document.getElementById('depth')?.value) || 18;
  const th_ui = parseFloat(document.getElementById('thickness')?.value) || 18;
  const col = document.getElementById('color')?.value || '#c89f6b';
  const wv = uiToMm(wv_ui, units);
  const hv = uiToMm(hv_ui, units);
  const dv = uiToMm(dv_ui, units);
  const th = uiToMm(th_ui, units);

  selected.userData.w = wv;
  selected.userData.h = hv;
  selected.userData.d = dv;
  selected.userData.thickness = th;

  const geom = new THREE.BoxGeometry(toScene(wv), toScene(hv), toScene(dv));
  try { selected.geometry.dispose(); } catch(e){}
  selected.geometry = geom;
  selected.material.color.set(col);
  drawOrthos();
});

document.getElementById('snapToggle')?.addEventListener('click', () => {
  snap = !snap;
  document.getElementById('snapToggle').innerText = snap ? 'Snap: ON' : 'Snap: OFF';
});
document.getElementById('gridSize')?.addEventListener('change', (e) => {
  gridSize = parseFloat(e.target.value) || 50;
  drawOrthos();
});
document.getElementById('units')?.addEventListener('change', (e) => {
  currentUnits = e.target.value;
  if (selected) selectObject(selected);
});

// Export JSON
document.getElementById('exportJSON')?.addEventListener('click', () => {
  const out = objects.map(o => ({
    name: o.userData.name || '',
    type: o.userData.type,
    w: o.userData.w !== undefined ? o.userData.w : (o.geometry.parameters.width || 0),
    h: o.userData.h !== undefined ? o.userData.h : (o.geometry.parameters.height || 0),
    d: o.userData.d !== undefined ? o.userData.d : (o.geometry.parameters.depth || 0),
    position: [fromScene(o.position.x), fromScene(o.position.y), fromScene(o.position.z)],
    color: '#'+o.material.color.getHexString()
  }));
  const blob = new Blob([JSON.stringify(out, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = 'cabinet.json'; a.click();
  URL.revokeObjectURL(url);
});

// Save to localStorage / Websim
document.getElementById('save')?.addEventListener('click', async () => {
  const record = {
    createdAt: new Date().toISOString(),
    objects: objects.map(o => ({
      name: o.userData.name || '',
      type: o.userData.type,
      w: o.userData.w !== undefined ? o.userData.w : (o.geometry.parameters.width || 0),
      h: o.userData.h !== undefined ? o.userData.h : (o.geometry.parameters.height || 0),
      d: o.userData.d !== undefined ? o.userData.d : (o.geometry.parameters.depth || 0),
      position: [fromScene(o.position.x), fromScene(o.position.y), fromScene(o.position.z)],
      color: '#'+o.material.color.getHexString()
    })),
    camera: {
      position: [fromScene(camera.position.x), fromScene(camera.position.y), fromScene(camera.position.z)],
      target: [fromScene(controls.target.x), fromScene(controls.target.y), fromScene(controls.target.z)]
    }
  };
  try {
    localStorage.setItem('cabinet_last', JSON.stringify(record));
    if (room && room.collection) {
      await room.collection('cabinet').create({ ...record, type: 'cabinet' });
      alert('Saved to database and localStorage');
    } else {
      alert('Saved to localStorage (no database available)');
    }
  } catch (err) {
    console.error('Save failed', err);
    alert('Save failed: ' + (err.message || err));
  }
});

// Reset
document.getElementById('reset')?.addEventListener('click', resetSceneV5);

function resetSceneV5() {
  objects.slice().forEach(o => {
    try { o.geometry?.dispose(); } catch (e) {}
    try { o.material?.dispose(); } catch (e) {}
    scene.remove(o);
  });
  objects.length = 0;
  selectObject(null);
  camera.position.set(1200, 900, 1200);
  controls.target.set(0, 300, 0);
  controls.update();
  try { localStorage.removeItem('cabinet_last_v5'); } catch (e) {}
  drawOrthos();
  renderer.render(scene, camera);
  console.info('Scene reset (v5): objects cleared, camera restored, local snapshot removed.');
}

// Drag move (XZ plane)
let dragging = false;
let dragOffset = new THREE.Vector3();
canvas.addEventListener('pointerdown', (e) => {
  if (!selected) return;
  if (e.button !== 0) return;
  dragging = true;
  controls.enabled = false;
  const rect = canvas.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -selected.position.y);
  const pi = new THREE.Vector3();
  raycaster.ray.intersectPlane(plane, pi);
  dragOffset.copy(pi).sub(selected.position);
});
window.addEventListener('pointermove', (e) => {
  if (!dragging || !selected) return;
  const rect = canvas.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), -selected.position.y);
  const pi = new THREE.Vector3();
  if (raycaster.ray.intersectPlane(plane, pi)) {
    let target = pi.sub(dragOffset);
    if (snap) {
      target.x = Math.round(target.x / gridSize) * gridSize;
      target.z = Math.round(target.z / gridSize) * gridSize;
    }
    selected.position.x = target.x;
    selected.position.z = target.z;
    drawOrthos();
  }
});
window.addEventListener('pointerup', () => {
  if (dragging) {
    dragging = false;
    controls.enabled = true;
  }
});

// 2D orthographic drawing helpers (DPR-safe)
function resizeCanvasToDisplaySize(canvas){
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  const width = Math.max(1, Math.floor(rect.width * dpr));
  const height = Math.max(1, Math.floor(rect.height * dpr));
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
}
function clearCanvas2d(ctx){
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,ctx.canvas.width, ctx.canvas.height);
  ctx.fillStyle = '#fff';
  ctx.fillRect(0,0,ctx.canvas.width, ctx.canvas.height);
}

function drawTopView(){
  const cvs = topCanvas; if(!cvs) return;
  resizeCanvasToDisplaySize(cvs);
  const ctx = cvs.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  ctx.setTransform(dpr,0,0,dpr,0,0);
  clearCanvas2d(ctx);
  const cw = cvs.width / dpr;
  const ch = cvs.height / dpr;
  const cx = cw / 2;
  const cy = ch / 2;

  // grid (gridSize in mm)
  ctx.strokeStyle = '#eee'; ctx.lineWidth = 1;
  const step = gridSize;
  const range = 2000;
  for (let x = -range; x <= range; x += step) {
    const sx = cx + x;
    ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, ch); ctx.stroke();
  }
  for (let z = -range; z <= range; z += step) {
    const sz = cy + z;
    ctx.beginPath(); ctx.moveTo(0, sz); ctx.lineTo(cw, sz); ctx.stroke();
  }

  objects.forEach(o => {
    const x = cx + fromScene(o.position.x);
    const z = cy + fromScene(o.position.z);
    const w = o.userData.w !== undefined ? o.userData.w : (o.geometry.parameters.width || 0);
    const d = o.userData.d !== undefined ? o.userData.d : (o.geometry.parameters.depth || 0);
    ctx.fillStyle = '#' + o.material.color.getHexString();
    ctx.strokeStyle = o === selected ? '#000' : '#333';
    ctx.lineWidth = o === selected ? 3 : 1;
    ctx.fillRect(x - w/2, z - d/2, w, d);
    ctx.strokeRect(x - w/2, z - d/2, w, d);
  });
}

function drawSideView(){
  const cvs = sideCanvas; if(!cvs) return;
  resizeCanvasToDisplaySize(cvs);
  const ctx = cvs.getContext('2d');
  const dpr = window.devicePixelRatio || 1;
  ctx.setTransform(dpr,0,0,dpr,0,0);
  clearCanvas2d(ctx);
  const cw = cvs.width / dpr;
  const ch = cvs.height / dpr;
  const cx = cw / 2;
  const cy = ch - 20;

  ctx.strokeStyle = '#eee';
  for (let y = 0; y <= 2000; y += gridSize) {
    const sy = cy - y;
    ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(cw, sy); ctx.stroke();
  }

  objects.forEach(o => {
    const x = cx + fromScene(o.position.x);
    const y = cy - fromScene(o.position.y);
    const w = o.userData.w !== undefined ? o.userData.w : (o.geometry.parameters.width || 0);
    const h = o.userData.h !== undefined ? o.userData.h : (o.geometry.parameters.height || 0);
    ctx.fillStyle = '#' + o.material.color.getHexString();
    ctx.lineWidth = o === selected ? 3 : 1;
    ctx.fillRect(x - w/2, y - h/2, w, h);
    ctx.strokeRect(x - w/2, y - h/2, w, h);
  });
}

function drawOrthos(){ drawTopView(); drawSideView(); }

// DPR-safe resize & render loop
function onWindowResize(){
  const rect = canvas.getBoundingClientRect();
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.setSize(rect.width, rect.height, false);
  camera.aspect = rect.width / rect.height;
  camera.updateProjectionMatrix();
  drawOrthos();
}
window.addEventListener('resize', onWindowResize, { passive: true });

function animate(){
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}
onWindowResize();
animate();
drawOrthos();

// Simple carcass helpers
function inToMm(inches){ return inches * 25.4; }
function addFace({ w, h, thickness = 6, depthOffset = 1, color = 0xc89f6b, name, x = 0, y = 0 } = {}){
  const geom = new THREE.BoxGeometry(toScene(w), toScene(h), toScene(thickness));
  const mesh = new THREE.Mesh(geom, makeMat(color));
  mesh.userData = { type: 'face', w, h, d: thickness, name };
  mesh.position.set(toScene(x), toScene(y), toScene(depthOffset));
  scene.add(mesh);
  objects.push(mesh);
  return mesh;
}
function createBaseCarcass({
  width_in = 24, depth_in = 24, height_in = 30, thickness_mm = 18, toe_in = 5,
  topDrawer_in = 5.75, doorHeight_in = 23.875, clearance_top_in = 0.25,
  clearance_sides_in = 1/16, clearance_bottom_in = 0.125, clearance_between_in = 0.125, x = 0
} = {}){
  const W = inToMm(width_in);
  const D = inToMm(depth_in);
  const H = inToMm(height_in);
  const toeH = inToMm(toe_in);
  const topDrawerH = inToMm(topDrawer_in);
  const doorH = inToMm(doorHeight_in);
  const cTop = inToMm(clearance_top_in);
  const cSides = inToMm(clearance_sides_in);
  const cBottom = inToMm(clearance_bottom_in);
  const cBetween = inToMm(clearance_between_in);
  const th = thickness_mm;
  const carcassInnerHeight = H - toeH;
  const halfW = W/2;
  const halfD = D/2;

  addPanel({ w: th, h: carcassInnerHeight, d: D, position: [x - halfW + th/2, toeH + carcassInnerHeight/2, 0], color: 0xd9d2c6, name: 'Left Side' });
  addPanel({ w: th, h: carcassInnerHeight, d: D, position: [x + halfW - th/2, toeH + carcassInnerHeight/2, 0], color: 0xd9d2c6, name: 'Right Side' });
  addPanel({ w: W - (2*th), h: th, d: D, position: [x, toeH + th/2, 0], color: 0xe6d8c9, name: 'Bottom' });
  addPanel({ w: W - (2*th), h: th, d: D, position: [x, toeH + carcassInnerHeight - th/2, 0], color: 0xe6d8c9, name: 'Top' });
  addPanel({ w: W, h: carcassInnerHeight, d: th, position: [x, toeH + carcassInnerHeight/2, -halfD + th/2], color: 0xcfc2b2, name: 'Back' });
  addPanel({ w: W - (2*th), h: toeH, d: th, position: [x, toeH/2, halfD - th/2], color: 0xbfb6aa, name: 'Toe-kick' });

  const faceZ = halfD + (th/2) + 1;
  const topDrawerY = toeH + carcassInnerHeight - cTop - topDrawerH/2 - th/2;
  addFace({ w: W - 2 * cSides, h: topDrawerH, thickness: 6, depthOffset: faceZ, color: 0x9f7b5f, name: 'Top Drawer Front', x: x, y: topDrawerY });

  // Position door so its bottom aligns with the carcass inner bottom (just above the toe-kick),
  // i.e., door bottom = toeH + cBottom, so center Y = toeH + cBottom + doorH/2.
  const doorY = toeH + cBottom + (doorH / 2);
  addFace({ w: W - 2 * cSides, h: doorH, thickness: 6, depthOffset: faceZ, color: 0xc89f6b, name: 'Door Front', x: x, y: doorY });

  addShelf({ w: W - (2*th), d: D - 40, t: th, y: toeH + doorH/2 + cBottom + 10, color: 0x9aa2a6, name: 'Interior Shelf' });
  drawOrthos();
}

document.getElementById('addBaseCarcass')?.addEventListener('click', () => {
  const isPremium = document.getElementById('isPremium')?.checked || false;
  if (!isPremium) { alert("I'm sorry, but I cannot assist with that request."); return; }
  createBaseCarcass({ width_in: 24, depth_in: 24, height_in: 30, thickness_mm: 18, x: 0 });
});

/* Import handlers: PNG -> textured panel, PDF -> rasterize first page then textured panel.
   Uses dynamic import of pdfjs-dist when a PDF is uploaded. */

const fileInput = document.getElementById('fileInput');
const fileDrop = document.getElementById('fileDrop');
const importBtn = document.getElementById('importBtn');
const previewBtn = document.getElementById('previewBtn');
const importStatus = document.getElementById('importStatus');
let stagedFile = null;
let stagedImage = null;

fileDrop?.addEventListener('dragover', (e) => { e.preventDefault(); fileDrop.classList.add('drag'); });
fileDrop?.addEventListener('dragleave', () => { fileDrop.classList.remove('drag'); });
fileDrop?.addEventListener('drop', async (e) => {
  e.preventDefault(); fileDrop.classList.remove('drag');
  const f = e.dataTransfer.files[0];
  if (f) { fileInput.files = e.dataTransfer.files; await handleFileSelected(f); }
});

fileInput?.addEventListener('change', async (e) => {
  const f = e.target.files && e.target.files[0];
  if (f) await handleFileSelected(f);
});

async function handleFileSelected(file){
  stagedFile = file;
  stagedImage = null;
  importStatus.innerText = `Selected: ${file.name} (${Math.round(file.size/1024)} KB)`;
  if (file.type === 'image/png' || file.type.startsWith('image/')) {
    stagedImage = await fileToImage(file);
    importStatus.innerText += ' — PNG ready';
  } else if (file.type === 'application/pdf') {
    importStatus.innerText += ' — PDF selected (first page will be used)';
    try {
      const pdfLib = await import('https://esm.sh/pdfjs-dist@3.11.239/build/pdf.min.js');
      // pdfjs-dist exposes getDocument on default or PDFJS
      const getDocument = (pdfLib?.getDocument) ? pdfLib.getDocument : (pdfLib?.PDFJS?.getDocument);
      const arrayBuf = await file.arrayBuffer();
      const loadingTask = getDocument({ data: arrayBuf });
      const pdf = await loadingTask.promise;
      const page = await pdf.getPage(1);
      const viewport = page.getViewport({ scale: 2 });
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      canvas.width = Math.ceil(viewport.width);
      canvas.height = Math.ceil(viewport.height);
      await page.render({ canvasContext: ctx, viewport }).promise;
      stagedImage = new Image();
      stagedImage.src = canvas.toDataURL('image/png');
      await new Promise((res) => stagedImage.onload = res);
      importStatus.innerText += ' — PDF page rasterized';
    } catch (err) {
      console.error('PDF import failed', err);
      importStatus.innerText = 'PDF import failed: ' + (err.message || err);
      stagedFile = null;
    }
  } else {
    importStatus.innerText = 'Unsupported file type';
    stagedFile = null;
  }
}

async function fileToImage(file){
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
    img.onerror = (e) => { URL.revokeObjectURL(url); reject(e); };
    img.src = url;
  });
}

previewBtn?.addEventListener('click', async () => {
  if (!stagedImage) { importStatus.innerText = 'No raster image available to preview.'; return; }
  // Create a temporary panel in front of camera for preview then remove after 4s
  const scaleMm = parseFloat(document.getElementById('importScale')?.value) || 800;
  const aspect = stagedImage.width / stagedImage.height;
  const w = scaleMm;
  const h = Math.max(1, Math.round(scaleMm / aspect));
  const tex = new THREE.Texture(stagedImage);
  tex.needsUpdate = true;
  const mat = new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide });
  const geom = new THREE.PlaneGeometry(toScene(w), toScene(h));
  const mesh = new THREE.Mesh(geom, mat);
  mesh.position.copy(camera.position).add(new THREE.Vector3().subVectors(controls.target, camera.position).normalize().multiplyScalar(800));
  mesh.lookAt(camera.position);
  scene.add(mesh);
  setTimeout(() => {
    scene.remove(mesh);
    try { geom.dispose(); tex.dispose(); mat.dispose(); } catch(e){}
    importStatus.innerText = 'Preview removed';
  }, 3500);
  importStatus.innerText = 'Preview placed in scene';
});

importBtn?.addEventListener('click', async () => {
  if (!stagedImage) { importStatus.innerText = 'No image ready. Choose a PNG or PDF first.'; return; }
  const scaleMm = parseFloat(document.getElementById('importScale')?.value) || 800;
  const aspect = stagedImage.width / stagedImage.height;
  const w = scaleMm;
  const h = Math.max(1, Math.round(scaleMm / aspect));
  const tex = new THREE.Texture(stagedImage);
  tex.needsUpdate = true;
  const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 });
  const geom = new THREE.PlaneGeometry(toScene(w), toScene(h));
  const mesh = new THREE.Mesh(geom, mat);
  mesh.userData = { type: 'imported_image', w, h, d: 6, name: stagedFile?.name || `Image ${idCounter++}` };
  mesh.position.set(0, toScene(h/2), 0);
  scene.add(mesh);
  objects.push(mesh);
  selectObject(mesh);
  drawOrthos();
  importStatus.innerText = `Imported ${stagedFile?.name || 'image'} as panel (${w} x ${h} mm)`;
  // clear staged
  stagedFile = null;
  stagedImage = null;
  fileInput.value = '';
});

// seed example initial carcass
createBaseCarcass({ width_in: 24, depth_in: 24, height_in: 30, thickness_mm: 18, x: 0 });
// Initialize
initCanvas2D();
initThreeJS();
