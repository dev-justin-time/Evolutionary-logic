import * as THREE from 'three';

export class UIManager {
    constructor(studio) {
        this.studio = studio;
        this.consoleOutput = document.querySelector('.console-output');
        this.frameRateInput = document.getElementById('frameRate');
        this.animSpeedInput = document.getElementById('animSpeed');
    }

    init() {
        this.setupGlobalListeners();
        this.setupMenuSystem();
        this.setupToolbar();
        this.setupMobileToggles();
        this.setupPanels();
        this.setupConsole();
        this.setupTimelineInteraction();
        this.setupTexturePaintControls();
        this.setupVertexPaintControls();
        this.updateMaterialPresets();
        this.setupRenderControls();
        this.setupImportExportControls();
    }

    log(message, type = 'info') {
        if (!this.consoleOutput) return;
        const line = document.createElement('div');
        line.className = `console-line ${type}`;
        line.textContent = message;
        this.consoleOutput.appendChild(line);
        this.consoleOutput.scrollTop = this.consoleOutput.scrollHeight;
    }

    setupGlobalListeners() {
         // Range inputs value display
         document.addEventListener('input', (event) => {
            if (event.target.type === 'range') {
                const valueSpan = event.target.parentNode.querySelector('.value');
                if (valueSpan) {
                    valueSpan.textContent = parseFloat(event.target.value).toFixed(2);
                }
            }
        });

        // Window resize is handled in App for renderer, but we handle nav cube here
        window.addEventListener('resize', () => {
            this.studio.updateNavCubeOrientation();
        });
    }

    setupMobileToggles() {
        const overlay = document.querySelector('.sidebar-overlay');
        const sidebars = document.querySelectorAll('.sidebar');
        
        document.querySelectorAll('.mobile-toggle-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const target = document.querySelector(`.${btn.dataset.toggle}`);
                const isOpening = !target.classList.contains('open');
                
                // Close all first
                sidebars.forEach(s => s.classList.remove('open'));
                document.querySelectorAll('.mobile-toggle-btn').forEach(b => b.classList.remove('active'));
                
                if (isOpening) {
                    target.classList.add('open');
                    btn.classList.add('active');
                    overlay?.classList.add('active');
                } else {
                    overlay?.classList.remove('active');
                }
            });
        });

        overlay?.addEventListener('click', () => {
            sidebars.forEach(s => s.classList.remove('open'));
            document.querySelectorAll('.mobile-toggle-btn').forEach(b => b.classList.remove('active'));
            overlay.classList.remove('active');
        });
    }

    setupMenuSystem() {
        document.querySelectorAll('[data-action]').forEach(item => {
            item.addEventListener('click', (e) => {
                e.stopPropagation();
                const action = item.dataset.action;
                this.studio.handleMenuAction(action);
            });
        });
    }

    setupToolbar() {
        // Tools
        document.querySelectorAll('[data-tool]').forEach(tool => {
            tool.addEventListener('click', () => {
                document.querySelector('.tool-item.active')?.classList.remove('active');
                tool.classList.add('active');

                if (this.studio.currentTool !== 'select' && this.studio.hoveredObject) {
                    this.studio.setObjectHover(this.studio.hoveredObject, false);
                    this.studio.hoveredObject = null;
                }

                this.studio.setTransformMode(tool.dataset.tool);
            });
        });

        // View Mode
        document.querySelectorAll('[data-shading]').forEach(button => {
            button.addEventListener('click', () => {
                document.querySelector('.shading-option.active')?.classList.remove('active');
                button.classList.add('active');
                this.studio.setViewMode(button.dataset.shading);
            });
        });

        // Viewport Camera Buttons
        document.querySelectorAll('.viewport-btn[data-view]').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.viewport-btn[data-view]').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                this.studio.setCameraView(btn.dataset.view);
            });
        });

        // View Mode Select
        const viewModeSelect = document.getElementById('viewMode');
        viewModeSelect?.addEventListener('change', (e) => {
             this.studio.setViewMode(e.target.value);
             document.querySelectorAll('[data-shading]').forEach(btn => {
                 btn.classList.toggle('active', btn.dataset.shading === e.target.value);
             });
        });

        // Nav Cube
        const navCube = document.querySelector('.nav-cube');
        navCube?.querySelectorAll('.cube-face').forEach(face => {
            face.addEventListener('click', (e) => {
                e.stopPropagation();
                const dir = face.dataset.dir;
                if (dir) {
                    this.studio.setCameraView(dir);
                    document.querySelectorAll('.viewport-btn[data-view]').forEach(b => b.classList.remove('active'));
                    const btn = document.querySelector(`.viewport-btn[data-view="${dir}"]`);
                    if (btn) btn.classList.add('active');
                }
            });
        });
    }

    setupPanels() {
        // Tabs
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => {
                const panelType = tab.dataset.panel;
                const parent = tab.closest('.sidebar') || tab.closest('.bottom-panel');
                parent.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                parent.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
                parent.querySelector(`.${panelType}-panel`)?.classList.add('active');
            });
        });

        // Asset Categories
        document.querySelectorAll('.assets-panel .category').forEach(cat => {
            cat.addEventListener('click', async () => {
                const panel = cat.closest('.assets-panel');
                panel.querySelectorAll('.category').forEach(c => c.classList.remove('active'));
                cat.classList.add('active');

                const assetGrid = panel.querySelector('.asset-grid');
                
                if (cat.dataset.source === 'cloud') {
                    // Handle Cloud Store
                    if (!this.studio.cloudSystem) return;
                    
                    assetGrid.innerHTML = '<div class="loading-spinner" style="margin: 20px auto;"></div><div style="text-align:center; width:100%; color:#888; font-size:12px; margin-top:10px;">Connecting to Asset Store...</div>';
                    
                    try {
                        const assets = await this.studio.cloudSystem.fetchAssets();
                        this.renderCloudAssets(assets, assetGrid);
                    } catch (e) {
                        assetGrid.innerHTML = '<div style="color:#ff4444; text-align:center; padding:20px;">Failed to connect to store.</div>';
                    }
                } else {
                    // Reset to local assets (simplified restoration)
                    this.renderLocalAssets(assetGrid);
                }
            });
        });

        // Properties Input
        document.addEventListener('input', (event) => {
            if (event.target.matches('.property-row input')) {
                this.studio.updateObjectProperty(event.target);
            }
        });

        // Material Panel
        const matPanel = document.querySelector('.materials-panel');
        matPanel?.addEventListener('input', (ev) => {
            if (!this.studio.selectedObject || !this.studio.selectedObject.material) return;
            const mat = this.studio.selectedObject.material;
            if (ev.target.type === 'color') {
                mat.color.set(ev.target.value);
                this.studio.render();
            } else if (ev.target.type === 'range') {
                const rows = [...matPanel.querySelectorAll('.property-row')];
                const metallicRow = rows.find(r => r.querySelector('label')?.textContent.includes('Metallic'));
                const roughRow = rows.find(r => r.querySelector('label')?.textContent.includes('Roughness'));
                if (ev.target === metallicRow?.querySelector('input[type="range"]')) {
                    mat.metalness = parseFloat(ev.target.value);
                } else if (ev.target === roughRow?.querySelector('input[type="range"]')) {
                    mat.roughness = parseFloat(ev.target.value);
                }
                mat.needsUpdate = true;
                this.studio.render();
            }
        });
    }

    renderCloudAssets(assets, container) {
        container.innerHTML = '';
        assets.forEach(asset => {
            const el = document.createElement('div');
            el.className = 'asset-item';
            el.innerHTML = `
                <div class="asset-thumbnail" style="position:relative; overflow:hidden;">
                    <i class="fas ${asset.icon}"></i>
                    <div style="position:absolute; top:0; right:0; background:#4a9eff; color:white; font-size:9px; padding:2px 4px; border-bottom-left-radius:4px;">${asset.cost || 'Free'}</div>
                </div>
                <span>${asset.name}</span>
            `;
            el.addEventListener('click', async () => {
                this.showLoading(`Downloading ${asset.name}...`);
                try {
                    await this.studio.cloudSystem.downloadAndImport(asset.id);
                    this.log(`Imported ${asset.name}`, 'success');
                } catch (e) {
                    this.log(`Download failed: ${e.message}`, 'error');
                } finally {
                    this.hideLoading();
                }
            });
            container.appendChild(el);
        });
    }

    renderLocalAssets(container) {
        // Restore default local assets view
        container.innerHTML = `
            <div class="asset-item" onclick="document.querySelector('[data-action=add-cube]').click()">
                <div class="asset-thumbnail"><i class="fas fa-cube"></i></div>
                <span>Default Cube</span>
            </div>
            <div class="asset-item" onclick="document.querySelector('[data-action=add-sphere]').click()">
                <div class="asset-thumbnail"><i class="fas fa-circle"></i></div>
                <span>UV Sphere</span>
            </div>
            <div class="asset-item" onclick="document.querySelector('[data-action=add-cylinder]').click()">
                <div class="asset-thumbnail"><i class="fas fa-database"></i></div>
                <span>Cylinder</span>
            </div>
            <div class="asset-item" onclick="document.querySelector('[data-action=gen-terrain]').click()">
                <div class="asset-thumbnail"><i class="fas fa-mountain"></i></div>
                <span>Terrain</span>
            </div>
        `;
    }

    setupConsole() {
        const consoleInput = document.querySelector('.console-input input');
        if (consoleInput) {
            consoleInput.addEventListener('keydown', (event) => {
                if (event.key === 'Enter') {
                    const command = event.target.value.trim();
                    if (command) {
                        this.log(command, 'command');
                        this.studio.executeConsoleCommand(command);
                        event.target.value = '';
                    }
                }
            });
        }
    }

    setupRenderControls() {
        document.querySelectorAll('.render-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                if (btn.textContent.includes('Render Image')) {
                    this.studio.renderImage();
                } else if (btn.textContent.includes('Render Animation')) {
                    this.studio.renderAnimation();
                }
            });
        });
    }

    setupImportExportControls() {
        const projectOpen = document.getElementById('projectOpen');
        projectOpen?.addEventListener('change', async (e) => {
            const file = e.target.files?.[0];
            if (!file) return;
            
            this.showLoading('Loading Project...');
            await new Promise(r => setTimeout(r, 50));

            const reader = new FileReader();
            reader.onload = (ev) => {
                try {
                    const data = JSON.parse(ev.target.result);
                    this.studio.loadProject(data);
                    this.log('Project loaded', 'success');
                } catch (err) {
                    this.log(`Load error: ${err.message}`, 'error');
                } finally {
                    this.hideLoading();
                }
            };
            reader.readAsText(file);
            e.target.value = '';
        });

        const modelImport = document.getElementById('modelImport');
        modelImport?.addEventListener('change', async (e) => {
            const file = e.target.files?.[0];
            if (!file) return;

            this.showLoading(`Importing ${file.name}...`);
            await new Promise(r => setTimeout(r, 50));

            try {
                await this.studio.importExport.importModel(file);
            } catch(e) {
                this.log('Import failed', 'error');
            } finally {
                this.hideLoading();
            }
            e.target.value = '';
        });
    }

    setupTexturePaintControls() {
        const colorPicker = document.getElementById('brushColor');
        const sizeSlider = document.getElementById('brushSize');
        const opacitySlider = document.getElementById('brushOpacity');

        if (colorPicker) {
            colorPicker.addEventListener('input', (e) => {
                if (this.studio.texturePaintSystem) {
                    this.studio.texturePaintSystem.setBrushColor(e.target.value);
                }
            });
        }

        if (sizeSlider) {
            sizeSlider.addEventListener('input', (e) => {
                if (this.studio.texturePaintSystem) {
                    this.studio.texturePaintSystem.setBrushSize(parseInt(e.target.value));
                }
            });
        }
        
        if (opacitySlider) {
            opacitySlider.addEventListener('input', (e) => {
                if (this.studio.texturePaintSystem) {
                    this.studio.texturePaintSystem.brush.opacity = parseFloat(e.target.value);
                }
            });
        }

        const addLayerBtn = document.getElementById('addPaintLayerBtn');
        if (addLayerBtn) {
            addLayerBtn.addEventListener('click', () => {
                if (this.studio.texturePaintSystem) {
                    this.studio.texturePaintSystem.addLayer();
                }
            });
        }
    }

    setupVertexPaintControls() {
        const colorPicker = document.getElementById('vertexBrushColor');
        const sizeSlider = document.getElementById('vertexBrushSize');
        const strengthSlider = document.getElementById('vertexBrushStrength');

        if (colorPicker) {
            colorPicker.addEventListener('input', (e) => {
                if (this.studio.vertexPaintSystem) {
                    this.studio.vertexPaintSystem.setBrushColor(e.target.value);
                }
            });
        }

        if (sizeSlider) {
            sizeSlider.addEventListener('input', (e) => {
                if (this.studio.vertexPaintSystem) {
                    this.studio.vertexPaintSystem.setBrushSize(parseFloat(e.target.value));
                }
            });
        }

        if (strengthSlider) {
            strengthSlider.addEventListener('input', (e) => {
                if (this.studio.vertexPaintSystem) {
                    this.studio.vertexPaintSystem.setBrushStrength(parseFloat(e.target.value));
                }
            });
        }
    }

    updatePaintLayersList() {
        const list = document.getElementById('paintLayersList');
        if (!list || !this.studio.texturePaintSystem) return;

        list.innerHTML = '';
        const system = this.studio.texturePaintSystem;

        // Iterate backwards so top layer is top of list
        for (let i = system.layers.length - 1; i >= 0; i--) {
            const layer = system.layers[i];
            const isActive = (i === system.activeLayerIndex);
            
            const el = document.createElement('div');
            el.className = `paint-layer-item ${isActive ? 'active' : ''}`;
            el.innerHTML = `
                <div class="layer-vis-toggle" title="Toggle Visibility">
                    <i class="fas ${layer.visible ? 'fa-eye' : 'fa-eye-slash'}"></i>
                </div>
                <div class="paint-layer-name">${layer.name}</div>
                ${system.layers.length > 1 ? '<i class="fas fa-trash" style="font-size:10px; opacity:0.5; padding:4px;"></i>' : ''}
            `;

            // Click to select
            el.addEventListener('click', (e) => {
                if (!e.target.closest('.layer-vis-toggle') && !e.target.classList.contains('fa-trash')) {
                    system.setActiveLayer(i);
                }
            });

            // Toggle visibility
            el.querySelector('.layer-vis-toggle').addEventListener('click', (e) => {
                e.stopPropagation();
                system.toggleLayerVisibility(i);
            });

            // Delete
            const trash = el.querySelector('.fa-trash');
            if (trash) {
                trash.addEventListener('click', (e) => {
                    e.stopPropagation();
                    system.removeLayer(i);
                });
            }

            list.appendChild(el);
        }
    }

    toggleTexturePaintUI(show) {
        const panel = document.getElementById('texturePaintPanel');
        if (panel) {
            panel.classList.toggle('active', show);
        }
        // Also hide properties panel to reduce clutter?
        const rightSidebar = document.querySelector('.right-sidebar');
        // Optional: rightSidebar.style.display = show ? 'none' : 'flex';
    }

    toggleVertexPaintUI(show) {
        const panel = document.getElementById('vertexPaintPanel');
        if (panel) {
            panel.classList.toggle('active', show);
        }
    }

    showLoading(message = 'Loading...') {
        const overlay = document.getElementById('loadingOverlay');
        const text = overlay?.querySelector('.loading-text');
        if (overlay && text) {
            text.textContent = message;
            overlay.classList.add('active');
        }
    }

    hideLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.classList.remove('active');
        }
    }

    updateOutliner() {
        const outlinerTree = document.querySelector('.outliner-tree');
        if (!outlinerTree) return;

        const sceneItem = outlinerTree.querySelector('.tree-item:not(.nested)');
        outlinerTree.innerHTML = '';
        if (sceneItem) outlinerTree.appendChild(sceneItem);

        [...this.studio.objects, ...this.studio.lights].forEach(object => {
            if (object.name) {
                const item = document.createElement('div');
                item.className = 'tree-item nested';
                if (object === this.studio.selectedObject) {
                    item.classList.add('selected');
                }

                let icon = 'fas fa-cube';
                if (object.isLight) icon = 'fas fa-lightbulb';
                else if (object.isCamera) icon = 'fas fa-video';
                else if (object.isPoints) icon = 'fas fa-magic';
                else if (object.isGroup) icon = 'fas fa-layer-group';

                item.innerHTML = `
                    <i class="${icon}"></i>
                    <span>${object.name}</span>
                    <div class="item-actions">
                        <i class="fas fa-eye"></i>
                        <i class="fas fa-lock"></i>
                    </div>
                `;

                item.addEventListener('click', () => {
                    this.studio.selectObject(object);
                });

                outlinerTree.appendChild(item);
            }
        });
    }

    updateOutlinerSelection(object) {
        document.querySelectorAll('.tree-item').forEach(item => {
            item.classList.remove('selected');
        });

        const objectName = object.name || 'Unnamed';
        const treeItems = document.querySelectorAll('.tree-item');
        treeItems.forEach(item => {
            if (item.querySelector('span')?.textContent === objectName) {
                item.classList.add('selected');
            }
        });
    }

    updatePropertiesPanel(object) {
        if (!object) return;
        const position = object.position;
        const rotation = object.rotation;
        const scale = object.scale;

        const locationInputs = document.querySelectorAll('.vector-input .x-input, .vector-input .y-input, .vector-input .z-input');
        if (locationInputs.length >= 3) {
            locationInputs[0].value = position.x.toFixed(2);
            locationInputs[1].value = position.y.toFixed(2);
            locationInputs[2].value = position.z.toFixed(2);
        }

        const rotationInputs = document.querySelectorAll('.property-row')[1]?.querySelectorAll('input');
        if (rotationInputs && rotationInputs.length >= 3) {
            rotationInputs[0].value = (rotation.x * 180 / Math.PI).toFixed(0);
            rotationInputs[1].value = (rotation.y * 180 / Math.PI).toFixed(0);
            rotationInputs[2].value = (rotation.z * 180 / Math.PI).toFixed(0);
        }

        const scaleInputs = document.querySelectorAll('.property-row')[2]?.querySelectorAll('input');
        if (scaleInputs && scaleInputs.length >= 3) {
            scaleInputs[0].value = scale.x.toFixed(2);
            scaleInputs[1].value = scale.y.toFixed(2);
            scaleInputs[2].value = scale.z.toFixed(2);
        }
    }

    updateViewportStats() {
        const stats = document.querySelector('.viewport-stats');
        if (stats && this.studio.selectedObject) {
            let vertices = 0;
            let faces = 0;
            if (this.studio.selectedObject.geometry) {
                vertices = this.studio.selectedObject.geometry.attributes.position?.count || 0;
                faces = this.studio.selectedObject.geometry.index ? 
                       this.studio.selectedObject.geometry.index.count / 3 : vertices / 3;
            }
            stats.innerHTML = `
                <span>Verts: ${Math.floor(vertices)}</span>
                <span>Faces: ${Math.floor(faces)}</span>
                <span>Tris: ${Math.floor(faces)}</span>
            `;
        }
    }

    updateMaterialPresets() {
        const materialsPanel = document.querySelector('.materials-panel');
        if (!materialsPanel || materialsPanel.querySelector('.material-presets')) return;

        const presetsSection = document.createElement('div');
        presetsSection.className = 'material-presets';
        presetsSection.innerHTML = `
            <h4>Material Presets</h4>
            <div class="preset-grid">
                ${Object.keys(this.studio.materialPresets || {}).map(name => `
                    <div class="preset-item" data-preset="${name}">
                        <div class="preset-preview"></div>
                        <span>${name}</span>
                    </div>
                `).join('')}
            </div>
        `;

        const ref = materialsPanel.querySelector('.material-properties');
        if (ref) materialsPanel.insertBefore(presetsSection, ref);

        presetsSection.querySelectorAll('.preset-item').forEach(item => {
            item.addEventListener('click', () => {
                const presetName = item.dataset.preset;
                this.studio.applyMaterialPreset(presetName);
            });
        });
    }

    updateMaterialUI(preset) {
        const colorInput = document.querySelector('.materials-panel input[type="color"]');
        const metallicSlider = document.querySelector('.materials-panel input[type="range"]');
        const roughnessSlider = document.querySelectorAll('.materials-panel input[type="range"]')[1];

        if (colorInput) colorInput.value = '#' + preset.color.toString(16).padStart(6, '0');
        if (metallicSlider) {
            metallicSlider.value = preset.metallic;
            metallicSlider.nextElementSibling.textContent = preset.metallic.toFixed(2);
        }
        if (roughnessSlider) {
            roughnessSlider.value = preset.roughness;
            roughnessSlider.nextElementSibling.textContent = preset.roughness.toFixed(2);
        }
    }

    setupTimelineInteraction() {
        const timeline = document.querySelector('.track-timeline');
        if (!timeline) return;

        timeline.addEventListener('click', (event) => {
            const rect = timeline.getBoundingClientRect();
            const x = event.clientX - rect.left;
            const frame = Math.round((x / rect.width) * this.studio.totalFrames);
            this.studio.setCurrentFrame(frame);
            this.studio.addKeyframe(frame);
        });

        // Timeline controls
        document.querySelectorAll('.timeline-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const action = btn.dataset.action;
                this.studio.handleTimelineAction(action);
            });
        });
    }

    updateTimelineScrubber() {
        const timeline = document.querySelector('.track-timeline');
        if (!timeline) return;
        const existingScrubber = timeline.querySelector('.timeline-scrubber');
        if (existingScrubber) existingScrubber.remove();

        const scrubber = document.createElement('div');
        scrubber.className = 'timeline-scrubber';
        scrubber.style.left = `${(this.studio.currentFrame / this.studio.totalFrames) * 100}%`;
        timeline.appendChild(scrubber);
    }

    updateTimelineKeyframes() {
        const timeline = document.querySelector('.track-timeline');
        if (!timeline) return;
        timeline.querySelectorAll('.keyframe').forEach(kf => kf.remove());

        if (this.studio.selectedObject && this.studio.keyframes.has(this.studio.selectedObject.uuid)) {
            const keyframes = this.studio.keyframes.get(this.studio.selectedObject.uuid);
            keyframes.forEach(kf => {
                const keyframeEl = document.createElement('div');
                keyframeEl.className = 'keyframe';
                keyframeEl.style.left = `${(kf.frame / this.studio.totalFrames) * 100}%`;
                keyframeEl.title = `Frame ${kf.frame}`;
                timeline.appendChild(keyframeEl);
            });
        }
    }

    updatePerformanceUI(profiler) {
        const fpsElement = document.getElementById('fpsCounter');
        const drawCallsElement = document.getElementById('drawCalls');
        const trianglesElement = document.getElementById('triangles');
        const memoryElement = document.getElementById('memoryUsage');

        if (fpsElement) fpsElement.textContent = profiler.fps;
        if (drawCallsElement) drawCallsElement.textContent = profiler.drawCalls;
        if (trianglesElement) trianglesElement.textContent = `${(profiler.triangles / 1000).toFixed(1)}k`;
        if (memoryElement) memoryElement.textContent = `${profiler.memory.used}MB`;
    }

    togglePerfMonitor(show) {
        const monitor = document.getElementById('perfMonitor');
        if (monitor) monitor.classList.toggle('show', show);
    }

    showSculptTools() {
        const toolbar = document.querySelector('.main-toolbar');
        if (toolbar.querySelector('.sculpt-tools')) return;

        const sculptTools = document.createElement('div');
        sculptTools.className = 'sculpt-tools tool-group';
        sculptTools.innerHTML = `
            <div class="tool-item active" data-sculpt="brush" title="Brush">
                <i class="fas fa-paint-brush"></i>
            </div>
            <div class="tool-item" data-sculpt="smooth" title="Smooth">
                <i class="fas fa-water"></i>
            </div>
            <div class="tool-item" data-sculpt="inflate" title="Inflate">
                <i class="fas fa-plus-circle"></i>
            </div>
            <div class="tool-item" data-sculpt="pinch" title="Pinch">
                <i class="fas fa-compress-alt"></i>
            </div>
        `;

        toolbar.appendChild(sculptTools);

        sculptTools.querySelectorAll('.tool-item').forEach(tool => {
            tool.addEventListener('click', () => {
                sculptTools.querySelector('.active')?.classList.remove('active');
                tool.classList.add('active');
                if (this.studio.sculptSystem) this.studio.sculptSystem.setMode(tool.dataset.sculpt);
            });
        });
    }
}