/**
 * Crestview Engineering Platform (CEP)
 *
 * ZoneOverlay — renders AI-suggested zones as translucent SVG regions.
 *
 * This is a lightweight companion to SitePlanCanvas used when zones
 * need to be rendered as a separate overlay layer (e.g., in a layered
 * SVG composition).  For the default use case, SitePlanCanvas renders
 * zones inline.
 */

import React from 'react';
import type { ZoneSuggestion } from '../types/siteRecommendation';

// ---------------------------------------------------------------------------
// Zone colour palette (distinct from machine colours)
// ---------------------------------------------------------------------------

const ZONE_FILLS = [
  'rgba(99,  179, 237, 0.10)',
  'rgba(154, 230, 180, 0.10)',
  'rgba(253, 216, 105, 0.10)',
  'rgba(252, 129, 129, 0.10)',
  'rgba(183, 148, 244, 0.10)',
];

const ZONE_STROKES = [
  'rgba(99,  179, 237, 0.5)',
  'rgba(154, 230, 180, 0.5)',
  'rgba(253, 216, 105, 0.5)',
  'rgba(252, 129, 129, 0.5)',
  'rgba(183, 148, 244, 0.5)',
];

// ---------------------------------------------------------------------------
// Props
// ---------------------------------------------------------------------------

interface ZoneOverlayProps {
  zones: ZoneSuggestion[];
  /**
   * Function that converts real-world (x, y) metres to SVG pixel coordinates.
   * Must match the transformation used by the parent SitePlanCanvas.
   */
  toSvgPoint: (x: number, y: number) => [number, number];
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export function ZoneOverlay({ zones, toSvgPoint }: ZoneOverlayProps) {
  if (!zones.length) return null;

  return (
    <g id="zone-overlay" aria-label="AI suggested zones">
      {zones.map((zone, idx) => {
        if (!zone.polygon.length) return null;

        const points = zone.polygon
          .map(([x, y]) => {
            const [svgX, svgY] = toSvgPoint(x, y);
            return `${svgX},${svgY}`;
          })
          .join(' ');

        const fill = ZONE_FILLS[idx % ZONE_FILLS.length];
        const stroke = ZONE_STROKES[idx % ZONE_STROKES.length];

        // Centre point for the zone label
        const cx =
          zone.polygon.reduce((s, [x]) => s + x, 0) / zone.polygon.length;
        const cy =
          zone.polygon.reduce((s, [, y]) => s + y, 0) / zone.polygon.length;
        const [labelX, labelY] = toSvgPoint(cx, cy);

        return (
          <g key={zone.zone_id} data-zone-id={zone.zone_id}>
            <polygon
              points={points}
              fill={fill}
              stroke={stroke}
              strokeWidth={1.5}
              strokeDasharray="8 4"
            />
            <text
              x={labelX}
              y={labelY - 4}
              textAnchor="middle"
              dominantBaseline="middle"
              fontSize={9}
              fill={stroke}
              fontWeight={600}
              style={{ pointerEvents: 'none', userSelect: 'none' }}
            >
              {zone.zone_id}
            </text>
            <text
              x={labelX}
              y={labelY + 8}
              textAnchor="middle"
              dominantBaseline="middle"
              fontSize={8}
              fill={stroke}
              style={{ pointerEvents: 'none', userSelect: 'none' }}
            >
              {zone.label}
            </text>
          </g>
        );
      })}
    </g>
  );
}
