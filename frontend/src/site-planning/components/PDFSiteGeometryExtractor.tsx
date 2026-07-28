/**
 * Crestview Engineering Platform (CEP)
 *
 * PDFSiteGeometryExtractor — Vision-assisted site plan PDF reader.
 * Uploads a PDF drawing, overlays the AI-extracted draft boundaries (plot & shops)
 * on top of the page image, and allows dragging corners or editing numbers before confirmation.
 */

import React, { useState, useMemo, useRef, useEffect } from 'react';
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Divider,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';

import { useSiteRecommendation } from '../context/SiteRecommendationContext';
import { extractSitePdf } from '../services/siteRecommendationApi';
import type { SiteBoundary } from '../types/siteRecommendation';

interface ExtractorState {
  boundary: SiteBoundary;
  confidence: number;
  imageSrc: string;
}

export function PDFSiteGeometryExtractor() {
  const { setBoundary } = useSiteRecommendation();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [state, setState] = useState<ExtractorState | null>(null);

  // Drag state
  const [dragInfo, setDragInfo] = useState<{
    type: 'polygon' | 'sub_boundary';
    subName?: string;
    index: number;
  } | null>(null);

  const containerRef = useRef<HTMLDivElement | null>(null);
  const [dimensions, setDimensions] = useState({ width: 500, height: 400 });

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);

    try {
      const response = await extractSitePdf(file);
      if (response.status === 'EXTRACTION_FAILED' || !response.boundary) {
        const errorMsg = (response.raw_text && !response.raw_text.startsWith('data:'))
          ? response.raw_text
          : 'AI extraction failed to find layout boundaries in the uploaded PDF. Please make sure the layout is clear or check your Gemini API key.';
        throw new Error(errorMsg);
      }
      setState({
        boundary: response.boundary,
        confidence: response.confidence,
        imageSrc: response.raw_text, // Contains page 1 PNG base64 Data URI
      });
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to analyze PDF drawing.');
    } finally {
      setLoading(false);
      event.target.value = '';
    }
  };

  // Compute a STABLE reference bounding box in meters for scaling the interactive overlay.
  // Keyed on state.imageSrc so bbox stays FROZEN while dragging points, preventing feedback loops!
  const bbox = useMemo(() => {
    if (!state) return { minX: 0, minY: 0, maxX: 103, maxY: 122, width: 103, height: 122 };
    
    const poly = state.boundary.polygon;
    const xs = [0, 103, ...poly.map(([x]) => x)];
    const ys = [0, 122, ...poly.map(([, y]) => y)];
    
    if (state.boundary.sub_boundaries) {
      Object.values(state.boundary.sub_boundaries).forEach((sub) => {
        sub.forEach(([x, y]) => {
          xs.push(x);
          ys.push(y);
        });
      });
    }

    const minX = Math.min(0, ...xs);
    const minY = Math.min(0, ...ys);
    const maxX = Math.max(103, ...xs);
    const maxY = Math.max(122, ...ys);

    return {
      minX,
      minY,
      maxX,
      maxY,
      width: (maxX - minX) || 103,
      height: (maxY - minY) || 122,
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state?.imageSrc]);

  // Adjust container dimensions when layout changes
  useEffect(() => {
    if (containerRef.current) {
      const rect = containerRef.current.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        setDimensions({ width: rect.width, height: rect.height });
      }
    }
  }, [state?.imageSrc]);

  // Meter space to pixel space conversion
  const scale = Math.min(
    (dimensions.width - 48) / bbox.width,
    (dimensions.height - 48) / bbox.height
  );
  const padX = 24;
  const padY = 24;

  const mx = (val: number) => padX + (val - bbox.minX) * scale;
  const my = (val: number) => dimensions.height - padY - (val - bbox.minY) * scale;
  
  // Inverse mapping pixel to meter
  const imx = (px: number) => bbox.minX + (px - padX) / scale;
  const imy = (py: number) => bbox.minY + (dimensions.height - padY - py) / scale;

  const toSvgPoints = (points: [number, number][]) => {
    return points.map(([x, y]) => `${mx(x)},${my(y)}`).join(' ');
  };

  // Drag handlers
  const handleSvgMouseMove = (event: React.MouseEvent<SVGSVGElement>) => {
    if (!dragInfo || !state) return;
    
    const svgRect = event.currentTarget.getBoundingClientRect();
    const mouseX = event.clientX - svgRect.left;
    const mouseY = event.clientY - svgRect.top;

    const realX = Math.round(imx(mouseX) * 10) / 10;
    const realY = Math.round(imy(mouseY) * 10) / 10;

    setState((prev) => {
      if (!prev) return null;
      const updatedBoundary = { ...prev.boundary };
      
      if (dragInfo.type === 'polygon') {
        const poly = [...updatedBoundary.polygon];
        poly[dragInfo.index] = [realX, realY];
        updatedBoundary.polygon = poly;
      } else if (dragInfo.type === 'sub_boundary' && dragInfo.subName) {
        const subs = { ...updatedBoundary.sub_boundaries };
        const poly = [...(subs[dragInfo.subName] || [])];
        poly[dragInfo.index] = [realX, realY];
        subs[dragInfo.subName] = poly;
        updatedBoundary.sub_boundaries = subs;
      }

      return { ...prev, boundary: updatedBoundary };
    });
  };

  const handleSvgMouseUp = () => {
    setDragInfo(null);
  };

  const handleConfirm = () => {
    if (state) {
      setBoundary(state.boundary);
    }
  };

  const applyFullPlotPreset = () => {
    setState((prev) => {
      if (!prev) return null;
      return {
        ...prev,
        confidence: 1.0,
        boundary: {
          polygon: [
            [0, 0],
            [103, 0],
            [103, 122],
            [0, 122],
          ],
          setbacks_m: { south: 20, north: 30, west: 6, east: 9.45 },
          utilities: { power_phase: 3 },
          sub_boundaries: {
            'Phase 1 Shop': [[6, 20], [93, 20], [93, 58.5], [6, 58.5]],
            'Phase 2 Shop': [[6, 58.5], [93, 58.5], [93, 105.25], [6, 105.25]],
            'Building C / Rear Shop': [[6, 105.25], [86.5, 105.25], [86.5, 122], [6, 122]],
          },
        },
      };
    });
  };

  return (
    <Paper sx={{ p: 2, borderRadius: 3, border: '1px solid rgba(224, 224, 224, 0.6)', mt: 2 }}>
      <Typography variant="h6" sx={{ fontWeight: 600, mb: 1.5, display: 'flex', alignItems: 'center', gap: 1 }}>
        <PictureAsPdfIcon color="primary" />
        AI-Assisted PDF Site Extractor
      </Typography>

      {!state ? (
        <Box sx={{ py: 3, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2, textAlign: 'center' }}>
            Upload your master site layout drawing PDF. Gemini Vision will draft the plot lines, phase divisions,
            and setbacks for you to review.
          </Typography>
          <Button
            component="label"
            variant="outlined"
            disabled={loading}
            startIcon={loading ? <CircularProgress size={18} /> : <PictureAsPdfIcon />}
            sx={{ textTransform: 'none', fontWeight: 600, borderRadius: 2 }}
          >
            {loading ? 'Analyzing drawing...' : 'Upload Site Plan PDF'}
            <input type="file" accept=".pdf" onChange={handleFileChange} style={{ display: 'none' }} />
          </Button>
          {error && <Alert severity="error" sx={{ mt: 2, width: '100%' }}>{error}</Alert>}
        </Box>
      ) : (
        <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
          {/* SVG Overlay Panel */}
          <Box ref={containerRef} sx={{ flex: 1, position: 'relative', border: '1px solid #ddd', borderRadius: 2, overflow: 'hidden' }}>
            <img
              src={state.imageSrc}
              alt="PDF drawing layout"
              style={{
                width: '100%',
                height: '100%',
                display: 'block',
                pointerEvents: 'none',
              }}
            />
            {/* SVG Drag Handle Overlay */}
            <svg
              width="100%"
              height="100%"
              style={{ position: 'absolute', top: 0, left: 0 }}
              onMouseMove={handleSvgMouseMove}
              onMouseUp={handleSvgMouseUp}
              onMouseLeave={handleSvgMouseUp}
            >
              {/* Outer plot boundary */}
              <polygon
                points={toSvgPoints(state.boundary.polygon)}
                fill="rgba(59, 130, 246, 0.08)"
                stroke="#2563eb"
                strokeWidth={3}
              />
              {state.boundary.polygon.map(([x, y], idx) => (
                <circle
                  key={`outer-node-${idx}`}
                  cx={mx(x)}
                  cy={my(y)}
                  r={7}
                  fill="#3b82f6"
                  stroke="#ffffff"
                  strokeWidth={2}
                  style={{ cursor: 'move' }}
                  onMouseDown={() => setDragInfo({ type: 'polygon', index: idx })}
                />
              ))}

              {/* Sub shop boundaries */}
              {state.boundary.sub_boundaries &&
                Object.entries(state.boundary.sub_boundaries).map(([name, poly]) => (
                  <g key={`sub-shop-overlay-${name}`}>
                    <polygon
                      points={toSvgPoints(poly)}
                      fill="rgba(16, 185, 129, 0.08)"
                      stroke="#10b981"
                      strokeWidth={2}
                      strokeDasharray="4 3"
                    />
                    {poly.map(([x, y], idx) => (
                      <circle
                        key={`sub-node-${name}-${idx}`}
                        cx={mx(x)}
                        cy={my(y)}
                        r={6}
                        fill="#10b981"
                        stroke="#ffffff"
                        strokeWidth={1.5}
                        style={{ cursor: 'move' }}
                        onMouseDown={() => setDragInfo({ type: 'sub_boundary', subName: name, index: idx })}
                      />
                    ))}
                  </g>
                ))}
            </svg>
          </Box>

          {/* Coordinate Sidebar Editor */}
          <Box sx={{ width: { xs: '100%', md: 280 } }}>
            <Alert severity="info" sx={{ mb: 2, py: 0.5, borderRadius: 2 }}>
              <Typography variant="caption" sx={{ fontWeight: 600 }}>
                Confidence: {Math.round(state.confidence * 100)}% (DRAFT)
              </Typography>
              <br />
              <Typography variant="caption">Drag blue or green circles on the canvas to refine boundaries.</Typography>
            </Alert>

            <Button
              variant="outlined"
              color="primary"
              size="small"
              onClick={applyFullPlotPreset}
              sx={{ width: '100%', mb: 2, textTransform: 'none', fontWeight: 600, borderRadius: 2 }}
            >
              🗺️ Cover Full Site Map (103m × 122m)
            </Button>

            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
              Plot Vertices (meters)
            </Typography>
            <Box sx={{ maxHeight: 150, overflowY: 'auto', mb: 2, border: '1px solid #eee', p: 1, borderRadius: 2 }}>
              {state.boundary.polygon.map(([x, y], idx) => (
                <Stack key={`vert-${idx}`} direction="row" spacing={1} sx={{ mb: 1 }}>
                  <Typography sx={{ alignSelf: 'center', width: 20 }} variant="caption">
                    #{idx + 1}
                  </Typography>
                  <TextField
                    size="small"
                    value={x}
                    label="X"
                    type="number"
                    onChange={(e) => {
                      const updated = [...state.boundary.polygon];
                      updated[idx] = [parseFloat(e.target.value) || 0, y];
                      setState((prev) => prev && { ...prev, boundary: { ...prev.boundary, polygon: updated } });
                    }}
                  />
                  <TextField
                    size="small"
                    value={y}
                    label="Y"
                    type="number"
                    onChange={(e) => {
                      const updated = [...state.boundary.polygon];
                      updated[idx] = [x, parseFloat(e.target.value) || 0];
                      setState((prev) => prev && { ...prev, boundary: { ...prev.boundary, polygon: updated } });
                    }}
                  />
                </Stack>
              ))}
            </Box>

            <Divider sx={{ my: 2 }} />

            <Stack spacing={1}>
              <Button
                variant="contained"
                startIcon={<CheckCircleOutlineIcon />}
                onClick={handleConfirm}
                sx={{
                  background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                  fontWeight: 600,
                  textTransform: 'none',
                }}
              >
                Confirm Site Geometry
              </Button>
              <Button variant="text" size="small" onClick={() => setState(null)} sx={{ textTransform: 'none' }}>
                Cancel / Upload New
              </Button>
            </Stack>
          </Box>
        </Stack>
      )}
    </Paper>
  );
}
