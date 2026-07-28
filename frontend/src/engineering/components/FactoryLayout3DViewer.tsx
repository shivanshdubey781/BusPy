import React, { forwardRef, useEffect, useImperativeHandle, useRef } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { useEngineeringWorkspace } from '../context/EngineeringWorkspaceContext';
import { LayoutMetadataDocument, LayoutMetadataObject } from '../metadata/metadataTypes';
import { EngineeringItemType } from '../types/engineering';

export interface SvgObjectMetadata {
  id: string;
  type: EngineeringItemType;
  code?: string;
  name?: string;
  building?: string;
  department?: string;
  status?: string;
}

export type ViewDirection =
  | 'Top View'
  | 'SW Isometric'
  | 'SE Isometric'
  | 'NE Isometric'
  | 'NW Isometric'
  | 'Front View'
  | 'Back View'
  | 'Left View'
  | 'Right View';

export type RenderStyle =
  | '3D Smooth Shading'
  | '3D Flat Shading'
  | '3D Wireframe'
  | '3D Hidden Lines'
  | '2D Plan View';

interface FactoryLayout3DViewerProps {
  metadata?: LayoutMetadataDocument;
  viewDirection: ViewDirection;
  renderStyle: RenderStyle;
  onSelectObject?: (metadata: SvgObjectMetadata) => void;
  selectedId?: string;
}

export interface FactoryLayout3DViewerRef {
  zoomIn: () => void;
  zoomOut: () => void;
  resetView: () => void;
}

// Vivid saturated colors for each department category
const CATEGORY_COLORS: Record<string, number> = {
  'Structural Fabrication': 0x2563eb,
  'Welding': 0x7c3aed,
  'Body Assembly': 0x9333ea,
  'Painting': 0xdb2777,
  'Final Assembly': 0x059669,
  'Inspection': 0xd97706,
  'Quality Assurance': 0xea580c,
  'Material Handling': 0x16a34a,
  'Utility - Compressed Air': 0x0891b2,
  'Utility - Electrical': 0xca8a04,
  'Utility - HVAC': 0x0284c7,
  'Utility - Water': 0x2563eb,
  'Utility - Fire Fighting': 0xdc2626,
  'Utility - ETP/STP': 0x059669,
  'Utility - Gas System': 0xea580c,
  'Utility - IT Infrastructure': 0x7c3aed,
};

// Lighter tints for department floor zones
const DEPT_FLOOR_COLORS: Record<string, number> = {
  'Structural Fabrication': 0x93c5fd,
  'Welding': 0xc4b5fd,
  'Body Assembly': 0xd8b4fe,
  'Painting': 0xf9a8d4,
  'Final Assembly': 0x6ee7b7,
  'Inspection': 0xfcd34d,
  'Quality Assurance': 0xfdba74,
  'Material Handling': 0x86efac,
  'Utility - Compressed Air': 0x67e8f9,
  'Utility - Electrical': 0xfde047,
  'Utility - HVAC': 0x7dd3fc,
  'Utility - Water': 0x93c5fd,
  'Utility - Fire Fighting': 0xfca5a5,
  'Utility - ETP/STP': 0x6ee7b7,
  'Utility - Gas System': 0xfdba74,
  'Utility - IT Infrastructure': 0xc4b5fd,
};

// Building tint colors
const BUILDING_COLORS: Record<string, number> = {
  'Phase-1 Front Shed (B)': 0x3b82f6,
  'Rear Shed (C)': 0x8b5cf6,
  'Phase-3 Building (C)': 0x06b6d4,
  'Utility Block': 0xf59e0b,
  'Administration Building': 0x10b981,
};

// Scene center based on metadata bounding box: x=[30,700], y=[60,490]
const CX = 365;
const CZ = 275;

export const FactoryLayout3DViewer = forwardRef<FactoryLayout3DViewerRef, FactoryLayout3DViewerProps>(
  ({ metadata, viewDirection, renderStyle, onSelectObject, selectedId }, ref) => {
    const mountRef = useRef<HTMLDivElement>(null);
    const sceneRef = useRef<THREE.Scene | null>(null);
    const cameraRef = useRef<THREE.OrthographicCamera | null>(null);
    const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
    const meshesMapRef = useRef<Map<string, THREE.Mesh>>(new Map());
    const tooltipRef = useRef<HTMLDivElement | null>(null);
    const controlsRef = useRef<OrbitControls | null>(null);
    const { selectMetadataItem } = useEngineeringWorkspace();

    // ─── Main Scene Setup ─────────────────────────────────────
    useEffect(() => {
      const container = mountRef.current;
      if (!container) return;

      const W = container.clientWidth || 800;
      const H = container.clientHeight || 500;
      const isWire = renderStyle === '3D Wireframe';
      const isHidden = renderStyle === '3D Hidden Lines';

      // ── Scene ──
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(isHidden ? 0xffffff : 0xf0f4f8);
      sceneRef.current = scene;

      // ── Camera (orthographic, sized to fit full 841×594 layout) ──
      const aspect = W / H;
      const frustum = 420; // half-height in world units
      const camera = new THREE.OrthographicCamera(
        -frustum * aspect, frustum * aspect, frustum, -frustum, 1, 5000
      );
      camera.zoom = 1.4;
      camera.updateProjectionMatrix();
      cameraRef.current = camera;

      // ── Renderer ──
      const renderer = new THREE.WebGLRenderer({ antialias: true });
      renderer.setSize(W, H);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.shadowMap.enabled = !isHidden;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;

      container.innerHTML = '';
      container.appendChild(renderer.domElement);
      rendererRef.current = renderer;

      // ── Controls ──
      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.05;
      controls.screenSpacePanning = true;
      controls.minZoom = 0.1;
      controls.maxZoom = 15;
      controls.target.set(CX, 15, CZ);
      controls.update();
      controlsRef.current = controls;

      // ── Tooltip overlay ──
      const tip = document.createElement('div');
      tip.style.cssText = `
      position:absolute; pointer-events:none; display:none;
      background:rgba(15,23,42,0.93); color:#f8fafc; padding:10px 14px;
      border-radius:8px; font:600 13px/1.4 Inter,system-ui,sans-serif;
      box-shadow:0 8px 24px rgba(0,0,0,0.25); z-index:100; max-width:240px;
      backdrop-filter:blur(8px); border:1px solid rgba(255,255,255,0.08);
    `;
      container.appendChild(tip);
      tooltipRef.current = tip;

      // ── Lighting (bright, professional) ──
      scene.add(new THREE.AmbientLight(0xffffff, 1.0));

      const sun = new THREE.DirectionalLight(0xffffff, 1.2);
      sun.position.set(600, 800, 400);
      sun.castShadow = true;
      sun.shadow.mapSize.set(4096, 4096);
      sun.shadow.camera.left = -800;
      sun.shadow.camera.right = 800;
      sun.shadow.camera.top = 800;
      sun.shadow.camera.bottom = -800;
      sun.shadow.bias = -0.0005;
      scene.add(sun);

      const fill = new THREE.DirectionalLight(0xe0e7ff, 0.6);
      fill.position.set(-400, 400, -300);
      scene.add(fill);

      const rim = new THREE.DirectionalLight(0xdbeafe, 0.3);
      rim.position.set(0, 300, -600);
      scene.add(rim);

      // ── Ground plane (light concrete) ──
      const gndGeo = new THREE.PlaneGeometry(1000, 750);
      const gndMat = new THREE.MeshStandardMaterial({
        color: isHidden ? 0xfafafa : 0xe2e8f0,
        roughness: 0.92
      });
      const gnd = new THREE.Mesh(gndGeo, gndMat);
      gnd.rotation.x = -Math.PI / 2;
      gnd.position.set(CX, -0.5, CZ);
      gnd.receiveShadow = true;
      scene.add(gnd);

      // Subtle grid
      if (!isHidden) {
        const grid = new THREE.GridHelper(1000, 40, 0xc1cdd9, 0xd5dee8);
        grid.position.set(CX, 0.02, CZ);
        scene.add(grid);
      }

      // ── Plot boundary road ──
      const plotGeo = new THREE.PlaneGeometry(841, 594);
      const plotMat = new THREE.MeshStandardMaterial({
        color: isHidden ? 0xf5f5f5 : 0xcbd5e1,
        roughness: 0.9
      });
      const plot = new THREE.Mesh(plotGeo, plotMat);
      plot.rotation.x = -Math.PI / 2;
      plot.position.set(420, 0.05, 297);
      plot.receiveShadow = true;
      scene.add(plot);

      // Plot boundary edges
      const plotEdge = new THREE.EdgesGeometry(new THREE.BoxGeometry(841, 0.1, 594));
      const plotLine = new THREE.LineSegments(plotEdge,
        new THREE.LineBasicMaterial({ color: 0x94a3b8 })
      );
      plotLine.position.set(420, 0.1, 297);
      scene.add(plotLine);

      // ── Existing Plantation (Row of trees at Z = 25) ──
      if (!isHidden && !isWire) {
        const trunkGeo = new THREE.CylinderGeometry(1, 1, 8, 8);
        const trunkMat = new THREE.MeshStandardMaterial({ color: 0x78350f, roughness: 0.9 });
        const leafGeo = new THREE.SphereGeometry(6, 8, 8);
        const leafMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.8 });

        for (let tx = 40; tx < 800; tx += 45) {
          const treeGroup = new THREE.Group();

          const trunk = new THREE.Mesh(trunkGeo, trunkMat);
          trunk.position.y = 4;
          trunk.castShadow = true;
          treeGroup.add(trunk);

          const leaves = new THREE.Mesh(leafGeo, leafMat);
          leaves.position.y = 9;
          leaves.castShadow = true;
          treeGroup.add(leaves);

          treeGroup.position.set(tx, 0.1, 25);
          scene.add(treeGroup);
        }
      }

      // ── Underground Water Tank (at X = 713.5, Z = 29) ──
      if (!isWire) {
        const tankGeo = new THREE.BoxGeometry(75, 4, 18);
        const tankMat = new THREE.MeshStandardMaterial({
          color: isHidden ? 0xdddddd : 0xbfdbfe,
          roughness: 0.4,
          metalness: 0.1,
          transparent: true,
          opacity: 0.8
        });
        const tankMesh = new THREE.Mesh(tankGeo, tankMat);
        tankMesh.position.set(713.5, 2, 29);
        tankMesh.castShadow = true;
        tankMesh.receiveShadow = true;
        scene.add(tankMesh);

        const tankEdge = new THREE.EdgesGeometry(tankGeo);
        const tankLine = new THREE.LineSegments(tankEdge, new THREE.LineBasicMaterial({ color: 0x2563eb }));
        tankLine.position.copy(tankMesh.position);
        scene.add(tankLine);
      }

      // ── Road Surface (at Z = 545) ──
      if (!isWire) {
        const roadGeo = new THREE.BoxGeometry(811, 0.4, 32);
        const roadMat = new THREE.MeshStandardMaterial({
          color: isHidden ? 0xdddddd : 0x334155,
          roughness: 0.95
        });
        const roadMesh = new THREE.Mesh(roadGeo, roadMat);
        roadMesh.position.set(420, 0.2, 545);
        roadMesh.receiveShadow = true;
        scene.add(roadMesh);

        // Dash lines
        for (let rx = 30; rx < 810; rx += 40) {
          const lineGeo = new THREE.PlaneGeometry(15, 0.5);
          const lineMat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
          const lineMesh = new THREE.Mesh(lineGeo, lineMat);
          lineMesh.rotation.x = -Math.PI / 2;
          lineMesh.position.set(rx, 0.42, 545);
          scene.add(lineMesh);
        }
      }

      // ── Main Gates (Left Gate at X = 42.5, Right Gate at X = 793.5, Z = 526) ──
      if (!isWire) {
        const pillarGeo = new THREE.BoxGeometry(4, 15, 4);
        const pillarMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, roughness: 0.8 });
        const barGeo = new THREE.BoxGeometry(31, 1, 1);
        const barMat = new THREE.MeshStandardMaterial({ color: 0xb91c1c });

        // Gate 1 (Left)
        const p1a = new THREE.Mesh(pillarGeo, pillarMat);
        p1a.position.set(25, 7.5, 526);
        p1a.castShadow = true;
        scene.add(p1a);

        const p1b = new THREE.Mesh(pillarGeo, pillarMat);
        p1b.position.set(60, 7.5, 526);
        p1b.castShadow = true;
        scene.add(p1b);

        const bar1 = new THREE.Mesh(barGeo, barMat);
        bar1.position.set(42.5, 5, 526);
        bar1.castShadow = true;
        scene.add(bar1);

        // Gate 2 (Right)
        const p2a = new THREE.Mesh(pillarGeo, pillarMat);
        p2a.position.set(776, 7.5, 526);
        p2a.castShadow = true;
        scene.add(p2a);

        const p2b = new THREE.Mesh(pillarGeo, pillarMat);
        p2b.position.set(811, 7.5, 526);
        p2b.castShadow = true;
        scene.add(p2b);

        const bar2 = new THREE.Mesh(barGeo, barMat);
        bar2.position.set(793.5, 5, 526);
        bar2.castShadow = true;
        scene.add(bar2);
      }

      // ── Parked Cars in Parking Bays (X = 120 + p * 35) ──
      if (!isHidden && !isWire) {
        const carColors = [0xef4444, 0x3b82f6, 0x10b981, 0xf59e0b, 0x64748b, 0xd97706];
        const wheelGeo = new THREE.CylinderGeometry(1.2, 1.2, 1.2, 8);
        const wheelMat = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.9 });

        // Park at bays: 1, 3, 5, 7, 9, 11, 13
        const parkIndices = [1, 3, 5, 7, 9, 11, 13];
        parkIndices.forEach((pIdx, cIdx) => {
          const px = 120 + pIdx * 35;
          const pz = 545; // centered in parking slot

          const carGroup = new THREE.Group();

          // Body
          const bodyGeo = new THREE.BoxGeometry(8, 3, 14);
          const bodyMat = new THREE.MeshStandardMaterial({
            color: carColors[cIdx % carColors.length],
            roughness: 0.3,
            metalness: 0.1
          });
          const body = new THREE.Mesh(bodyGeo, bodyMat);
          body.position.y = 2.0;
          body.castShadow = true;
          body.receiveShadow = true;
          carGroup.add(body);

          // Cabin
          const cabGeo = new THREE.BoxGeometry(7, 2.5, 8);
          const cabMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.2 });
          const cab = new THREE.Mesh(cabGeo, cabMat);
          cab.position.set(0, 4.25, -1);
          cab.castShadow = true;
          carGroup.add(cab);

          // Wheels
          for (let wx = -4.0; wx <= 4.0; wx += 8) {
            for (let wz = -4.0; wz <= 4.0; wz += 8) {
              const wheel = new THREE.Mesh(wheelGeo, wheelMat);
              wheel.rotation.z = Math.PI / 2;
              wheel.position.set(wx, 1.2, wz);
              wheel.castShadow = true;
              carGroup.add(wheel);
            }
          }

          carGroup.position.set(px + 15, 0, pz);
          scene.add(carGroup);
        });
      }

      // ── Build 3D from metadata ──
      const meshesMap = new Map<string, THREE.Mesh>();

      if (metadata?.objects) {
        // Render order: buildings → departments → equipment
        const sorted = [...metadata.objects].sort((a, b) => {
          const ord: Record<string, number> = { building: 0, department: 1, equipment: 2 };
          return (ord[a.type] ?? 1) - (ord[b.type] ?? 1);
        });

        for (const obj of sorted) {
          const ox = obj.x ?? 0;
          const oy = obj.y ?? 0;
          const ow = obj.width ?? 10;
          const oh = obj.height ?? 10;
          const px = ox + ow / 2;
          const pz = oy + oh / 2;

          if (obj.type === 'building') {
            // ─ Building: tall transparent shell with colored edges ─
            const bldColor = BUILDING_COLORS[obj.name] ?? 0x64748b;
            const wallH = 50;

            const bldMat = new THREE.MeshStandardMaterial({
              color: bldColor,
              transparent: true,
              opacity: isHidden ? 0.03 : 0.08,
              wireframe: isWire,
              side: THREE.DoubleSide,
              depthWrite: false,
            });
            const bldGeo = new THREE.BoxGeometry(ow, wallH, oh);
            const bldMesh = new THREE.Mesh(bldGeo, bldMat);
            bldMesh.position.set(px, wallH / 2, pz);
            scene.add(bldMesh);

            // Wireframe edges
            const edgeMat = new THREE.LineBasicMaterial({ color: bldColor, transparent: true, opacity: 0.5 });
            const edgeLine = new THREE.LineSegments(new THREE.EdgesGeometry(bldGeo), edgeMat);
            edgeLine.position.copy(bldMesh.position);
            scene.add(edgeLine);

            // Roof indicator bar
            const roofGeo = new THREE.BoxGeometry(ow, 1.5, oh);
            const roofMat = new THREE.MeshStandardMaterial({
              color: bldColor,
              transparent: true,
              opacity: 0.2,
            });
            const roofMesh = new THREE.Mesh(roofGeo, roofMat);
            roofMesh.position.set(px, wallH, pz);
            scene.add(roofMesh);

          } else if (obj.type === 'department') {
            // ─ Department: colored floor slab ─
            const floorColor = DEPT_FLOOR_COLORS[obj.name] ?? 0xf1f5f9;
            const accentColor = CATEGORY_COLORS[obj.name] ?? 0x64748b;

            const floorMat = new THREE.MeshStandardMaterial({
              color: floorColor,
              roughness: 0.75,
              wireframe: isWire,
            });
            const floorGeo = new THREE.BoxGeometry(ow, 1.2, oh);
            const floorMesh = new THREE.Mesh(floorGeo, floorMat);
            floorMesh.position.set(px, 0.6, pz);
            floorMesh.receiveShadow = true;
            scene.add(floorMesh);

            // Department border edges
            const borderLine = new THREE.LineSegments(
              new THREE.EdgesGeometry(floorGeo),
              new THREE.LineBasicMaterial({ color: accentColor, transparent: true, opacity: 0.7 })
            );
            borderLine.position.copy(floorMesh.position);
            scene.add(borderLine);

          } else if (obj.type === 'equipment') {
            // ─ Equipment: solid colored 3D block ─
            const color = CATEGORY_COLORS[obj.department ?? ''] ?? 0x64748b;
            const eqH = Math.max(15, Math.min(28, (ow + oh) * 0.5));
            const selected = selectedId === obj.svg_id;

            const mat = new THREE.MeshStandardMaterial({
              color: isHidden ? 0xaaaaaa : color,
              wireframe: isWire,
              roughness: 0.35,
              metalness: 0.15,
            });

            const geo = new THREE.BoxGeometry(ow, eqH, oh);
            const mesh = new THREE.Mesh(geo, mat);
            mesh.position.set(px, eqH / 2 + 1.2, pz);
            mesh.castShadow = true;
            mesh.receiveShadow = true;
            mesh.userData = { metadata: obj };

            // Top white accent strip
            if (!isWire && !isHidden) {
              const capGeo = new THREE.BoxGeometry(ow * 0.88, 2.5, oh * 0.88);
              const capMat = new THREE.MeshStandardMaterial({
                color: 0xffffff,
                roughness: 0.2,
                metalness: 0.05
              });
              const cap = new THREE.Mesh(capGeo, capMat);
              cap.position.y = eqH / 2 + 1.25;
              mesh.add(cap);
            }

            // Dark base
            if (!isWire && !isHidden) {
              const baseGeo = new THREE.BoxGeometry(ow + 1.5, 1.5, oh + 1.5);
              const baseMat = new THREE.MeshStandardMaterial({
                color: 0x475569,
                roughness: 0.8
              });
              const base = new THREE.Mesh(baseGeo, baseMat);
              base.position.set(px, 0.75, pz);
              base.receiveShadow = true;
              scene.add(base);
            }

            // Edge outlines for visibility
            if (!isWire) {
              const edgeLine = new THREE.LineSegments(
                new THREE.EdgesGeometry(geo),
                new THREE.LineBasicMaterial({
                  color: isHidden ? 0x666666 : 0x1e293b,
                  transparent: true,
                  opacity: 0.3,
                })
              );
              edgeLine.position.copy(mesh.position);
              scene.add(edgeLine);
            }

            // Selection glow
            if (selected) {
              const glowGeo = new THREE.BoxGeometry(ow + 4, eqH + 4, oh + 4);
              const glowMat = new THREE.MeshBasicMaterial({
                color: 0xfbbf24,
                side: THREE.BackSide,
                transparent: true,
                opacity: 0.45,
              });
              const glow = new THREE.Mesh(glowGeo, glowMat);
              mesh.add(glow);
            }

            scene.add(mesh);
            meshesMap.set(obj.svg_id, mesh);
          }
        }
      }

      meshesMapRef.current = meshesMap;

      // ── Animation Loop ──
      let animId: number;
      const loop = () => {
        animId = requestAnimationFrame(loop);
        controls.update();
        renderer.render(scene, camera);
      };
      loop();

      // ── Hover tooltip ──
      const ray = new THREE.Raycaster();
      const mouse = new THREE.Vector2();

      const onMove = (e: MouseEvent) => {
        const rect = container.getBoundingClientRect();
        mouse.x = ((e.clientX - rect.left) / W) * 2 - 1;
        mouse.y = -((e.clientY - rect.top) / H) * 2 + 1;
        ray.setFromCamera(mouse, camera);
        const hits = ray.intersectObjects(scene.children, true);
        let found = false;
        for (const hit of hits) {
          let c: THREE.Object3D | null = hit.object;
          while (c && !c.userData?.metadata) c = c.parent;
          if (c?.userData?.metadata) {
            const m = c.userData.metadata as LayoutMetadataObject;
            tip.style.display = 'block';
            tip.style.left = `${e.clientX - rect.left + 16}px`;
            tip.style.top = `${e.clientY - rect.top - 12}px`;
            tip.innerHTML = `
            <div style="color:#60a5fa;margin-bottom:3px">${m.name}</div>
            <div style="font-weight:400;color:#94a3b8;font-size:11px">${m.department ?? m.building ?? ''}</div>
            ${m.code ? `<div style="font-weight:400;color:#cbd5e1;font-size:10px;margin-top:3px">ID: ${m.code}</div>` : ''}
          `;
            found = true;
            container.style.cursor = 'pointer';
            break;
          }
        }
        if (!found) {
          tip.style.display = 'none';
          container.style.cursor = 'grab';
        }
      };
      container.addEventListener('mousemove', onMove);

      // ── Resize ──
      const onResize = () => {
        const w2 = container.clientWidth;
        const h2 = container.clientHeight;
        const a2 = w2 / h2;
        camera.left = -frustum * a2;
        camera.right = frustum * a2;
        camera.top = frustum;
        camera.bottom = -frustum;
        camera.updateProjectionMatrix();
        renderer.setSize(w2, h2);
      };
      window.addEventListener('resize', onResize);

      return () => {
        cancelAnimationFrame(animId);
        window.removeEventListener('resize', onResize);
        container.removeEventListener('mousemove', onMove);
        controls.dispose();
        renderer.dispose();
      };
    }, [metadata, renderStyle, selectedId]);

    useImperativeHandle(ref, () => ({
      zoomIn: () => {
        const cam = cameraRef.current;
        const controls = controlsRef.current;
        if (!cam) return;
        cam.zoom = Math.min(15, cam.zoom * 1.15);
        cam.updateProjectionMatrix();
        if (controls) controls.update();
      },
      zoomOut: () => {
        const cam = cameraRef.current;
        const controls = controlsRef.current;
        if (!cam) return;
        cam.zoom = Math.max(0.1, cam.zoom / 1.15);
        cam.updateProjectionMatrix();
        if (controls) controls.update();
      },
      resetView: () => {
        const cam = cameraRef.current;
        const controls = controlsRef.current;
        if (!cam) return;
        cam.zoom = 1.4;
        const tgt = new THREE.Vector3(CX, 15, CZ);
        cam.position.set(CX - 500, 600, CZ + 500); // SW Isometric default
        if (controls) {
          controls.target.copy(tgt);
          controls.update();
        } else {
          cam.lookAt(tgt);
        }
        cam.updateProjectionMatrix();
      }
    }));

    // ─── Camera View Direction ─────────────────────────────────
    useEffect(() => {
      const cam = cameraRef.current;
      const controls = controlsRef.current;
      if (!cam) return;
      const tgt = new THREE.Vector3(CX, 15, CZ);

      switch (viewDirection) {
        case 'Top View':
          cam.position.set(CX, 1200, CZ);
          break;
        case 'SW Isometric':
          cam.position.set(CX - 500, 600, CZ + 500);
          break;
        case 'SE Isometric':
          cam.position.set(CX + 500, 600, CZ + 500);
          break;
        case 'NE Isometric':
          cam.position.set(CX + 500, 600, CZ - 500);
          break;
        case 'NW Isometric':
          cam.position.set(CX - 500, 600, CZ - 500);
          break;
        case 'Front View':
          cam.position.set(CX, 100, CZ + 1000);
          break;
        case 'Back View':
          cam.position.set(CX, 100, CZ - 1000);
          break;
        case 'Left View':
          cam.position.set(CX - 1000, 100, CZ);
          break;
        case 'Right View':
          cam.position.set(CX + 1000, 100, CZ);
          break;
      }
      if (controls) {
        controls.target.copy(tgt);
        controls.update();
      } else {
        cam.lookAt(tgt);
      }
      cam.updateProjectionMatrix();
    }, [viewDirection]);

    // ─── Click Selection ───────────────────────────────────────
    const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
      const container = mountRef.current;
      const camera = cameraRef.current;
      const scene = sceneRef.current;
      if (!container || !camera || !scene) return;

      const rect = container.getBoundingClientRect();
      const mx = ((e.clientX - rect.left) / container.clientWidth) * 2 - 1;
      const my = -((e.clientY - rect.top) / container.clientHeight) * 2 + 1;

      const ray = new THREE.Raycaster();
      ray.setFromCamera(new THREE.Vector2(mx, my), camera);

      const hits = ray.intersectObjects(scene.children, true);
      for (const hit of hits) {
        let c: THREE.Object3D | null = hit.object;
        while (c && !c.userData?.metadata) c = c.parent;
        if (c?.userData?.metadata) {
          const meta = c.userData.metadata as SvgObjectMetadata;
          selectMetadataItem({
            type: meta.type as 'equipment' | 'building' | 'department',
            code: meta.code,
            name: meta.name,
            id: meta.id,
          });
          if (onSelectObject) onSelectObject(meta);
          break;
        }
      }
    };

    return (
      <div
        ref={mountRef}
        onPointerDown={handlePointerDown}
        style={{
          width: '100%',
          height: '100%',
          position: 'relative',
          cursor: 'grab',
          userSelect: 'none',
        }}
      />
    );
  });
