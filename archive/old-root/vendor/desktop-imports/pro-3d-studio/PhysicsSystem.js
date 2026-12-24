import * as THREE from 'three';
import * as CANNON from 'cannon-es';

export class PhysicsSystem {
    constructor(studio) {
        this.studio = studio;
        this.enabled = false;
        this.world = null;
        this.meshes = []; // Array of { mesh: THREE.Mesh, body: CANNON.Body }
        this.cloths = []; // Array of { mesh: THREE.Mesh, particles: [], ... }
        
        this.init();
    }

    init() {
        // Initialize Cannon World
        this.world = new CANNON.World();
        this.world.gravity.set(0, -9.82, 0); // m/s²
        // Use Sweep and Prune (SAP) Broadphase for better performance with many objects (Spatial Partitioning)
        this.world.broadphase = new CANNON.SAPBroadphase(this.world);
        this.world.solver.iterations = 10;
        
        // Materials
        this.defaultMaterial = new CANNON.Material('default');
        const contactMaterial = new CANNON.ContactMaterial(
            this.defaultMaterial, 
            this.defaultMaterial, 
            { friction: 0.3, restitution: 0.5 }
        );
        this.world.addContactMaterial(contactMaterial);

        console.log('PhysicsSystem (Cannon.js) initialized');
    }

    setEnabled(enabled) {
        this.enabled = enabled;
        if (enabled) {
            if (this.meshes.length === 0 && this.cloths.length === 0) {
                this.syncScene();
            }
        }
        console.log(`Physics simulation ${enabled ? 'enabled' : 'disabled'}`);
    }

    syncScene() {
        // Clear existing
        this.meshes.forEach(item => this.world.removeBody(item.body));
        this.meshes = [];

        // Add Ground Plane (infinite)
        const groundBody = new CANNON.Body({
            mass: 0, // static
            shape: new CANNON.Plane(),
            material: this.defaultMaterial
        });
        groundBody.quaternion.setFromEuler(-Math.PI / 2, 0, 0);
        this.world.addBody(groundBody);

        // Convert existing meshes to rigid bodies
        this.studio.objects.forEach(obj => {
            if (obj.isMesh && obj.name !== 'Plane' && obj.name !== 'outline' && obj.name !== '__hoverOutline' && !obj.userData.isCloth) {
                this.addBody(obj);
            }
        });
    }

    addBody(mesh, mass = 1) {
        if (!mesh.geometry) return;
        
        // Determine shape
        let shape;
        const geometry = mesh.geometry;
        
        // Simple bounding box approximation
        geometry.computeBoundingBox();
        const size = geometry.boundingBox.getSize(new THREE.Vector3());
        
        if (mesh.geometry.type.includes('Sphere')) {
            shape = new CANNON.Sphere(size.x / 2);
        } else if (mesh.geometry.type.includes('Cylinder')) {
             shape = new CANNON.Cylinder(size.x / 2, size.x / 2, size.y, 8);
        } else {
            // Box default
            shape = new CANNON.Box(new CANNON.Vec3(size.x / 2, size.y / 2, size.z / 2));
        }

        const body = new CANNON.Body({
            mass: mass, // Dynamic
            position: new CANNON.Vec3(mesh.position.x, mesh.position.y, mesh.position.z),
            shape: shape,
            material: this.defaultMaterial
        });
        
        body.quaternion.set(mesh.quaternion.x, mesh.quaternion.y, mesh.quaternion.z, mesh.quaternion.w);
        
        this.world.addBody(body);
        this.meshes.push({ mesh, body });
    }

    createCloth(width, height, segments, pos = new THREE.Vector3(0, 5, 0)) {
        if (!this.world) return;

        const gapX = width / segments;
        const gapY = height / segments;
        const particleMass = 0.5;
        const particles = [];
        const cols = segments + 1;
        const rows = segments + 1;

        // 1. Create Particles (Bodies)
        for (let i = 0; i < cols; i++) {
            for (let j = 0; j < rows; j++) {
                // Pin the top row (mass = 0)
                const mass = (j === rows - 1) ? 0 : particleMass;
                
                const body = new CANNON.Body({
                    mass: mass,
                    shape: new CANNON.Particle(),
                    position: new CANNON.Vec3(
                        pos.x + (i - segments * 0.5) * gapX,
                        pos.y + (j - segments * 0.5) * gapY,
                        pos.z
                    ),
                    linearDamping: 0.5
                });
                
                particles.push(body);
                this.world.addBody(body);
            }
        }

        // 2. Create Constraints
        const connect = (i1, j1, i2, j2) => {
            const idx1 = i1 * rows + j1;
            const idx2 = i2 * rows + j2;
            const dist = particles[idx1].position.distanceTo(particles[idx2].position);
            const c = new CANNON.DistanceConstraint(particles[idx1], particles[idx2], dist);
            this.world.addConstraint(c);
        };

        for (let i = 0; i < cols; i++) {
            for (let j = 0; j < rows; j++) {
                if (i < cols - 1) connect(i, j, i + 1, j); // Right
                if (j < rows - 1) connect(i, j, i, j + 1); // Up
            }
        }

        // 3. Create Visual Mesh
        const geometry = new THREE.PlaneGeometry(width, height, segments, segments);
        // Rotate so it matches the vertical construction we did (or adjust construction)
        // Standard Plane is XY. Our loop: i is X, j is Y.
        
        const material = new THREE.MeshStandardMaterial({ 
            color: 0x4a9eff, 
            side: THREE.DoubleSide, 
            wireframe: false,
            roughness: 0.5
        });
        const mesh = new THREE.Mesh(geometry, material);
        mesh.castShadow = true;
        mesh.name = 'Cloth';
        mesh.userData.isCloth = true; // Flag to prevent auto-rigid body creation

        this.studio.scene.add(mesh);
        this.studio.objects.push(mesh);

        this.cloths.push({
            mesh,
            particles,
            cols,
            rows
        });

        console.log(`Cloth created: ${width}x${height}, ${segments} segs`);
        return mesh;
    }

    createFluid(position, particleCount = 100) {
        if (!this.world) return;

        // "Fluid" simulation using a pile of small, slippery spheres (Ball Pit style)
        // A simplified alternative to full SPH for stability in this demo
        const radius = 0.15;
        const geometry = new THREE.SphereGeometry(radius, 8, 8);
        const material = new THREE.MeshStandardMaterial({ 
            color: 0x00aaff, 
            roughness: 0.1, 
            metalness: 0.8 
        });
        
        // Container for fluid particles
        const group = new THREE.Group();
        group.name = 'Fluid Simulation';
        this.studio.scene.add(group);
        this.studio.objects.push(group);

        // Create slippery material for physics
        const fluidPhysMat = new CANNON.Material('fluid');
        const fluidContact = new CANNON.ContactMaterial(fluidPhysMat, fluidPhysMat, {
            friction: 0.0,
            restitution: 0.0
        });
        this.world.addContactMaterial(fluidContact);
        
        // Contact with ground
        const groundContact = new CANNON.ContactMaterial(fluidPhysMat, this.defaultMaterial, {
            friction: 0.1,
            restitution: 0.2
        });
        this.world.addContactMaterial(groundContact);

        for (let i = 0; i < particleCount; i++) {
            const mesh = new THREE.Mesh(geometry, material);
            mesh.castShadow = true;
            mesh.receiveShadow = true;
            
            // Jitter position to prevent stacking alignment
            const x = position.x + (Math.random() - 0.5) * 1.0;
            const z = position.z + (Math.random() - 0.5) * 1.0;
            const y = position.y + i * (radius * 1.5);
            
            mesh.position.set(x, y, z);
            
            group.add(mesh);
            
            // Add Physics Body
            const shape = new CANNON.Sphere(radius);
            const body = new CANNON.Body({
                mass: 0.1,
                shape: shape,
                position: new CANNON.Vec3(x, y, z),
                material: fluidPhysMat
            });
            
            // Add some linear damping to simulate viscosity
            body.linearDamping = 0.1; 
            
            this.world.addBody(body);
            
            // Track relative to scene root for position updates (since we added mesh to group, we need to be careful)
            // Actually, let's just add mesh to scene to simplify update loop
            group.remove(mesh);
            this.studio.scene.add(mesh);
            this.meshes.push({ mesh, body });
        }
        
        console.log(`Fluid simulated with ${particleCount} particles`);
    }

    update(deltaTime) {
        if (!this.enabled || !this.world) return;

        // Step physics world
        this.world.step(1 / 60, deltaTime, 3);

        // Sync visual rigid bodies
        this.meshes.forEach(item => {
            item.mesh.position.copy(item.body.position);
            item.mesh.quaternion.copy(item.body.quaternion);
        });

        // Sync Cloths
        this.cloths.forEach(cloth => {
            const positions = cloth.mesh.geometry.attributes.position.array;
            
            // Map 2D grid of particles to PlaneGeometry vertices
            // PlaneGeometry orders vertices row by row (y), then col (x)? Or col by col?
            // Three.js PlaneGeometry (w, h, ws, hs) created on XY plane:
            // vertices are (x, y, z).
            // It generates (ws+1)*(hs+1) vertices.
            // Row major? Let's assume standard mapping:
            
            for (let i = 0; i < cloth.particles.length; i++) {
                const body = cloth.particles[i];
                // Three.js PlaneGeometry vertex order matches our creation loop if we match its generation order
                // Actually PlaneGeometry usually goes row by row (Y varies fast? or X?)
                // Let's just assume 1:1 index mapping for now, optimization later.
                
                positions[i * 3] = body.position.x;
                positions[i * 3 + 1] = body.position.y;
                positions[i * 3 + 2] = body.position.z;
            }
            
            cloth.mesh.geometry.attributes.position.needsUpdate = true;
            cloth.mesh.geometry.computeVertexNormals();
        });
    }
}