/**
 * Crestview Engineering Platform (CEP)
 *
 * SitePlanCanvas — SVG rendering of the site boundary, sub-boundaries (shops),
 * zone suggestions, and placed/staged machines.
 *
 * The canvas maps real-world metres to SVG pixels using a computed scale
 * factor so that all elements fit inside the available viewport.
 */

import React, { useMemo } from 'react';
import type {
  BoundingBox,
  PlacedMachine,
  SiteBoundary,
  ZoneSuggestion,
} from '../types/siteRecommendation';

// ---------------------------------------------------------------------------
// Colour palette (deterministic per machine index)
// ---------------------------------------------------------------------------

const MACHINE_COLOURS = [
  '#4f8ef7', '#f76b4f', '#4fc97e', '#f7c84f', '#b44ff7',
  '#4ff7f4', '#f74fb0', '#a0f74f', '#f7974f', '#4f6af7',
];

function machineColour(index: number): string {
  return MACHINE_COLOURS[index % MACHINE_COLOURS.length];
}

function fireColour(fireClass: string | null): string {
  if (!fireClass) return '#4f8ef7';
  switch (fireClass.toUpperCase()) {
    case 'A': return '#e53935';
    case 'B': return '#fb8c00';
    case 'C': return '#fdd835';
    default: return '#e53935';
  }
}

// ---------------------------------------------------------------------------
// Props
// ---------------------------------------------------------------------------

interface SitePlanCanvasProps {
  boundary: SiteBoundary;
  placements: PlacedMachine[];
  zones: ZoneSuggestion[];
  /** Canvas width in pixels (default 600). */
  width?: number;
  /** Canvas height in pixels (default 480). */
  height?: number;
  /** Whether to show machine code labels (default true). */
  showLabels?: boolean;
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export function SitePlanCanvas({
  boundary,
  placements,
  zones,
  width = 600,
  height = 480,
  showLabels = true,
}: SitePlanCanvasProps) {
  const PADDING = 36; // px

  // Compute a bounding box that covers the boundary polygon, sub-boundaries, and placements
  const bbox = useMemo(() => {
    if (!boundary.polygon.length) {
      return { minX: 0, minY: 0, maxX: 10, maxY: 10, width: 10, height: 10 };
    }
    const xs = boundary.polygon.map(([x]) => x);
    const ys = boundary.polygon.map(([, y]) => y);

    // Include sub-boundaries in bounding box calculation
    if (boundary.sub_boundaries) {
      Object.values(boundary.sub_boundaries).forEach((poly) => {
        poly.forEach(([x, y]) => {
          xs.push(x);
          ys.push(y);
        });
      });
    }

    // Include placements (including unplaced/staged machines which reside outside)
    placements.forEach((pm) => {
      const [w, h] = pm.machine.footprint_m;
      xs.push(pm.x, pm.x + w);
      ys.push(pm.y, pm.y + h);
    });

    const minX = Math.min(...xs);
    const minY = Math.min(...ys);
    const maxX = Math.max(...xs);
    const maxY = Math.max(...ys);
    
    return {
      minX,
      minY,
      maxX,
      maxY,
      width: maxX - minX || 10,
      height: maxY - minY || 10,
    };
  }, [boundary, placements]);

  // Uniform scale that fits the complete bounding box within the canvas
  const scale = useMemo(() => {
    const availW = width - PADDING * 2;
    const availH = height - PADDING * 2;
    const scaleX = bbox.width > 0 ? availW / bbox.width : 1;
    const scaleY = bbox.height > 0 ? availH / bbox.height : 1;
    return Math.min(scaleX, scaleY);
  }, [bbox, width, height]);

  // Transform real-world metres → SVG pixels
  const tx = (x: number) => PADDING + (x - bbox.minX) * scale;
  const ty = (y: number) => height - PADDING - (y - bbox.minY) * scale;

  // Polygon points string helper
  const toPoints = (polygon: [number, number][]) =>
    polygon.map(([x, y]) => `${tx(x)},${ty(y)}`).join(' ');

  // Detect boundary limits for unplaced staging detection
  const boundaryBbox = useMemo(() => {
    if (!boundary.polygon.length) return null;
    const xs = boundary.polygon.map(([x]) => x);
    const ys = boundary.polygon.map(([, y]) => y);
    return {
      minX: Math.min(...xs),
      minY: Math.min(...ys),
    };
  }, [boundary]);

  // Identify staged machines
  const stagedPlacements = useMemo(() => {
    if (!boundaryBbox) return [];
    return placements.filter(pm => pm.x < boundaryBbox.minX || pm.y < boundaryBbox.minY);
  }, [placements, boundaryBbox]);

  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      style={{ display: 'block', background: '#111827', borderRadius: 8 }}
      aria-label="Site plan canvas"
    >
      {/* Grid pattern background */}
      <defs>
        <pattern id="grid" width={20} height={20} patternUnits="userSpaceOnUse">
          <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(75, 85, 99, 0.05)" strokeWidth="1" />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#grid)" />

      {/* ----------------------------------------------------------------- */}
      {/* Sub-boundaries (Shops / Phases) — rendered below zones           */}
      {/* ----------------------------------------------------------------- */}
      {boundary.sub_boundaries &&
        Object.entries(boundary.sub_boundaries).map(([name, poly]) => (
          <g key={`sub-bound-${name}`}>
            <polygon
              points={toPoints(poly as [number, number][])}
              fill="rgba(16, 185, 129, 0.03)"
              stroke="rgba(16, 185, 129, 0.25)"
              strokeWidth={1.5}
              strokeDasharray="4 2"
            />
            {poly.length > 0 && (() => {
              const cx = poly.reduce((s, [x]) => s + x, 0) / poly.length;
              const cy = poly.reduce((s, [, y]) => s + y, 0) / poly.length;
              return (
                <text
                  x={tx(cx)}
                  y={ty(cy) - 8}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize={9}
                  fill="rgba(16, 185, 129, 0.6)"
                  fontWeight={600}
                  style={{ pointerEvents: 'none', userSelect: 'none', letterSpacing: '0.05em' }}
                >
                  {name.toUpperCase()}
                </text>
              );
            })()}
          </g>
        ))}

      {/* ----------------------------------------------------------------- */}
      {/* Zone overlays (rendered below machines)                           */}
      {/* ----------------------------------------------------------------- */}
      {zones.map((zone) => (
        <polygon
          key={zone.zone_id}
          points={toPoints(zone.polygon as [number, number][])}
          fill="rgba(99, 179, 237, 0.06)"
          stroke="rgba(99, 179, 237, 0.25)"
          strokeWidth={1}
          strokeDasharray="6 4"
        />
      ))}

      {/* Zone labels */}
      {zones.map((zone) => {
        if (!zone.polygon.length) return null;
        const cx =
          zone.polygon.reduce((s, [x]) => s + x, 0) / zone.polygon.length;
        const cy =
          zone.polygon.reduce((s, [, y]) => s + y, 0) / zone.polygon.length;
        return (
          <text
            key={`label-${zone.zone_id}`}
            x={tx(cx)}
            y={ty(cy)}
            textAnchor="middle"
            dominantBaseline="middle"
            fontSize={9}
            fill="rgba(99, 179, 237, 0.5)"
            style={{ pointerEvents: 'none', userSelect: 'none' }}
          >
            {zone.label}
          </text>
        );
      })}

      {/* ----------------------------------------------------------------- */}
      {/* Staging Area Box for Unplaced elements                            */}
      {/* ----------------------------------------------------------------- */}
      {stagedPlacements.length > 0 && boundaryBbox && (
        <g>
          {(() => {
            const minStagedX = Math.min(...stagedPlacements.map(p => p.x));
            const maxStagedX = Math.max(...stagedPlacements.map(p => p.x + p.machine.footprint_m[0]));
            
            const startX = tx(minStagedX - 2.0);
            const endX = tx(boundaryBbox.minX - 10.0);
            const startY = ty(boundaryBbox.minY - 5.0);
            const endY = ty(boundaryBbox.minY - 25.0);

            return (
              <>
                <rect
                  x={startX}
                  y={startY}
                  width={endX - startX}
                  height={endY - startY}
                  fill="rgba(239, 68, 68, 0.02)"
                  stroke="rgba(239, 68, 68, 0.2)"
                  strokeWidth={1}
                  strokeDasharray="3 3"
                  rx={4}
                />
                <text
                  x={startX + 8}
                  y={startY + 12}
                  fontSize={8}
                  fill="rgba(239, 68, 68, 0.5)"
                  fontWeight={600}
                  style={{ pointerEvents: 'none', userSelect: 'none' }}
                >
                  STAGING AREA (UNPLACED UTILITIES)
                </text>
              </>
            );
          })()}
        </g>
      )}

      {/* ----------------------------------------------------------------- */}
      {/* Site boundary                                                      */}
      {/* ----------------------------------------------------------------- */}
      <polygon
        points={toPoints(boundary.polygon as [number, number][])}
        fill="none"
        stroke="#3b82f6"
        strokeWidth={2}
      />

      {/* Setback indicator (dashed inner boundary) */}
      {(() => {
        const sb = Math.min(...Object.values(boundary.setbacks_m), 0) || 0;
        if (sb <= 0) return null;
        const inner: [number, number][] = boundary.polygon.map(
          ([x, y]) => [x + sb, y + sb],
        ) as [number, number][];
        return (
          <polygon
            points={toPoints(inner)}
            fill="none"
            stroke="rgba(59, 130, 246, 0.2)"
            strokeWidth={1}
            strokeDasharray="4 3"
          />
        );
      })()}

      {/* ----------------------------------------------------------------- */}
      {/* Placed / Staged machines                                           */}
      {/* ----------------------------------------------------------------- */}
      {placements.map((pm, idx) => {
        const [w, h] = pm.machine.footprint_m;
        const svgX = tx(pm.x);
        const svgY = ty(pm.y + h); // top-left in SVG
        const svgW = w * scale;
        const svgH = h * scale;
        
        // Staged elements get a distinct red/orange color scheme
        const isStaged = boundaryBbox ? (pm.x < boundaryBbox.minX || pm.y < boundaryBbox.minY) : false;
        const colour = isStaged
          ? '#ef4444' 
          : (pm.machine.fire_class ? fireColour(pm.machine.fire_class) : machineColour(idx));

        const cx = svgX + svgW / 2;
        const cy = svgY + svgH / 2;

        return (
          <g key={pm.machine.code}>
            <rect
              x={svgX}
              y={svgY}
              width={Math.max(svgW, 4)}
              height={Math.max(svgH, 4)}
              fill={`${colour}22`}
              stroke={colour}
              strokeWidth={1.5}
              rx={2}
            />
            {/* Header power bar */}
            <rect
              x={svgX}
              y={svgY}
              width={Math.max(svgW, 4)}
              height={Math.max(svgH * 0.12, 2)}
              fill={colour}
              rx={2}
            />
            {showLabels && svgW > 18 && svgH > 10 && (
              <text
                x={cx}
                y={cy}
                textAnchor="middle"
                dominantBaseline="middle"
                fontSize={Math.max(8, Math.min(10, svgW / 4.2))}
                fill="#ffffff"
                fontWeight={600}
                style={{ pointerEvents: 'none', userSelect: 'none' }}
              >
                {pm.machine.code}
              </text>
            )}
            {/* Tiny hover label for full description */}
            <title>{`${pm.machine.label || pm.machine.code} (${w}m x ${h}m) - ${pm.machine.assigned_area || 'Unassigned'}`}</title>
          </g>
        );
      })}

      {/* ----------------------------------------------------------------- */}
      {/* Scale bar                                                          */}
      {/* ----------------------------------------------------------------- */}
      {scale > 0 && (
        <g transform={`translate(${width - PADDING - 60}, ${height - PADDING / 2 + 4})`}>
          <line x1={0} y1={0} x2={scale * 5} y2={0} stroke="#3b82f6" strokeWidth={2} />
          <line x1={0} y1={-3} x2={0} y2={3} stroke="#3b82f6" strokeWidth={1.5} />
          <line x1={scale * 5} y1={-3} x2={scale * 5} y2={3} stroke="#3b82f6" strokeWidth={1.5} />
          <text
            x={scale * 2.5}
            y={-6}
            textAnchor="middle"
            fontSize={8}
            fill="#3b82f6"
            fontWeight={600}
          >
            5 m
          </text>
        </g>
      )}
    </svg>
  );
}
