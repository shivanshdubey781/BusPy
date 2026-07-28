import DownloadIcon from '@mui/icons-material/Download';
import FitScreenIcon from '@mui/icons-material/FitScreen';
import FullscreenIcon from '@mui/icons-material/Fullscreen';
import LayersIcon from '@mui/icons-material/Layers';
import RestartAltIcon from '@mui/icons-material/RestartAlt';
import SearchIcon from '@mui/icons-material/Search';
import ViewInArIcon from '@mui/icons-material/ViewInAr';
import ZoomInIcon from '@mui/icons-material/ZoomIn';
import ZoomOutIcon from '@mui/icons-material/ZoomOut';
import {
  Alert,
  Box,
  Checkbox,
  CircularProgress,
  FormControl,
  FormControlLabel,
  IconButton,
  InputAdornment,
  Menu,
  MenuItem,
  Paper,
  Select,
  Skeleton,
  Stack,
  TextField,
  ToggleButton,
  ToggleButtonGroup,
  Tooltip,
  Typography,
} from '@mui/material';
import { MouseEvent as ReactMouseEvent, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useEngineeringWorkspace } from '../context/EngineeringWorkspaceContext';
import { getLayoutMetadata } from '../metadata/metadataService';
import { LayoutMetadataDocument, LayoutMetadataObject } from '../metadata/metadataTypes';
import { getFactoryLayoutSvg } from '../services/layoutApi';
import { EngineeringItemType } from '../types/engineering';
import { FactoryLayout3DViewer, FactoryLayout3DViewerRef, RenderStyle, ViewDirection } from './FactoryLayout3DViewer';

type LayerKey = 'building' | 'department' | 'equipment' | 'utilities' | 'roads' | 'grid';

interface SvgObjectMetadata {
  id: string;
  type: EngineeringItemType;
  code?: string;
  name?: string;
  building?: string;
  department?: string;
  status?: string;
}

const layerLabels: Record<LayerKey, string> = {
  building: 'Buildings',
  department: 'Departments',
  equipment: 'Equipment',
  utilities: 'Utilities',
  roads: 'Roads & Parking',
  grid: 'Grid Lines',
};

const viewerObjectSelector = '.svg-object, [data-type="building"], [data-type="department"], [data-type="equipment"]';
const selectableSelector = viewerObjectSelector;

function embeddedMetadata(element: Element): SvgObjectMetadata | undefined {
  const type = element.getAttribute('data-type') as EngineeringItemType | null;
  if (!type) return undefined;
  return {
    id: element.id,
    type,
    code: element.getAttribute('data-code') ?? undefined,
    name: element.getAttribute('data-name') ?? undefined,
    building: element.getAttribute('data-building') ?? undefined,
    department: element.getAttribute('data-department') ?? undefined,
    status: element.getAttribute('data-status') ?? 'ACTIVE',
  };
}

function metadataFromJson(item: LayoutMetadataObject): SvgObjectMetadata {
  return {
    id: item.svg_id,
    type: item.type,
    code: item.code,
    name: item.name,
    building: item.building ?? undefined,
    department: item.department ?? undefined,
    status: item.status,
  };
}

function downloadBlob(blob: Blob, fileName: string) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = fileName;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function FactoryLayoutViewer() {
  const { globalSearch, setGlobalSearch, selectedItem, selectMetadataItem } = useEngineeringWorkspace();
  const [svgMarkup, setSvgMarkup] = useState('');
  const [layoutMetadata, setLayoutMetadata] = useState<LayoutMetadataDocument>();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>();
  const [metadataWarning, setMetadataWarning] = useState<string>();
  const [scale, setScale] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [hoveredId, setHoveredId] = useState<string>();
  const [selectedSvgId, setSelectedSvgId] = useState<string>();
  const [searchResultId, setSearchResultId] = useState<string>();
  const [isInteracting, setIsInteracting] = useState(false);
  const [viewMode, setViewMode] = useState<'2D' | '3D'>('2D');
  const [viewDirection, setViewDirection] = useState<ViewDirection>('SW Isometric');
  const [renderStyle, setRenderStyle] = useState<RenderStyle>('3D Smooth Shading');
  const [layers, setLayers] = useState<Record<LayerKey, boolean>>({
    building: true,
    department: true,
    equipment: true,
    utilities: true,
    roads: true,
    grid: true,
  });

  const [layerAnchor, setLayerAnchor] = useState<HTMLElement | null>(null);

  const viewer3DRef = useRef<FactoryLayout3DViewerRef>(null);
  const viewportRef = useRef<HTMLDivElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);
  const dragging = useRef<{ active: boolean; x: number; y: number }>({ active: false, x: 0, y: 0 });
  const minScaleRef = useRef(0.15);
  const fitOffsetRef = useRef({ x: 0, y: 0 });

  const transform = useMemo(() => `translate(${offset.x}px, ${offset.y}px) scale(${scale})`, [offset, scale]);
  const metadataBySvgId = useMemo(
    () => new Map((layoutMetadata?.objects ?? []).map((item) => [item.svg_id, item])),
    [layoutMetadata]
  );

  // Clamp offset so at least 40% of the SVG content remains visible in the viewport
  const clampOffset = useCallback((nextOffset: { x: number; y: number }, nextScale: number) => {
    const viewport = viewportRef.current;
    if (!viewport) return nextOffset;
    const contentW = 841 * nextScale;
    const contentH = 594 * nextScale;
    const vw = viewport.clientWidth;
    const vh = viewport.clientHeight;
    if (!vw || !vh) return nextOffset;
    const padX = Math.min(vw * 0.6, contentW * 0.6);
    const padY = Math.min(vh * 0.6, contentH * 0.6);
    return {
      x: Math.max(-contentW + padX, Math.min(vw - padX, nextOffset.x)),
      y: Math.max(-contentH + padY, Math.min(vh - padY, nextOffset.y)),
    };
  }, []);

  const queryObjects = useCallback(
    () => Array.from(contentRef.current?.querySelectorAll(viewerObjectSelector) ?? []),
    []
  );

  const readMetadata = useCallback(
    (element: Element): SvgObjectMetadata | undefined => {
      const embedded = embeddedMetadata(element);
      if (embedded) return embedded;
      const item = metadataBySvgId.get(element.id);
      return item ? metadataFromJson(item) : undefined;
    },
    [metadataBySvgId]
  );

  const clearClass = useCallback((className: string) => {
    contentRef.current?.querySelectorAll('.' + className).forEach((element) => element.classList.remove(className));
  }, []);

  const markObject = useCallback(
    (id: string | undefined, className: string) => {
      clearClass(className);
      if (id) contentRef.current?.querySelector('#' + CSS.escape(id))?.classList.add(className);
    },
    [clearClass]
  );

  const fitToScreen = useCallback(() => {
    const viewport = viewportRef.current;
    if (!viewport) return;
    const vw = viewport.clientWidth;
    const vh = viewport.clientHeight;
    if (!vw || !vh) return;

    const boxW = 841;
    const boxH = 594;

    const nextScale = Math.min(vw / boxW, vh / boxH) * 0.95;
    minScaleRef.current = nextScale;
    const nextOffset = {
      x: (vw - boxW * nextScale) / 2,
      y: (vh - boxH * nextScale) / 2,
    };
    fitOffsetRef.current = nextOffset;
    setScale(nextScale);
    setOffset(nextOffset);
  }, []);

  // Resize observer to keep SVG fitted when viewport resizes
  useEffect(() => {
    const viewport = viewportRef.current;
    if (!viewport) return;
    const observer = new ResizeObserver(() => {
      fitToScreen();
    });
    observer.observe(viewport);
    return () => observer.disconnect();
  }, [fitToScreen]);

  useEffect(() => {
    let cancelled = false;
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 30000);
    setLoading(true);
    setError(undefined);
    Promise.all([getFactoryLayoutSvg(controller.signal), getLayoutMetadata(controller.signal)])
      .then(([svg, metadata]) => {
        if (!cancelled) {
          setSvgMarkup(svg);
          setLayoutMetadata(metadata);
        }
      })
      .catch((loadError: unknown) => {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : 'Factory layout could not be loaded.');
        }
      })
      .finally(() => {
        window.clearTimeout(timeout);
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, []);

  useEffect(() => {
    if (!svgMarkup) return;
    window.requestAnimationFrame(() => {
      const embeddedObjects = Array.from(contentRef.current?.querySelectorAll(selectableSelector) ?? []);
      const jsonObjects = Array.from(metadataBySvgId.keys())
        .map((id) => contentRef.current?.querySelector('#' + CSS.escape(id)))
        .filter((element): element is Element => Boolean(element));
      const objects = Array.from(new Set([...embeddedObjects, ...jsonObjects]));
      setMetadataWarning(
        objects.length ? undefined : 'No SVG objects match embedded metadata or /api/layout/metadata svg_id values.'
      );
      objects.forEach((element) => {
        const metadata = readMetadata(element);
        element.setAttribute('tabindex', '0');
        element.setAttribute('role', 'button');
        element.setAttribute('aria-label', metadata?.name ?? element.getAttribute('data-name') ?? element.id);
        element.classList.add('svg-object');
      });
      fitToScreen();
    });
  }, [fitToScreen, metadataBySvgId, readMetadata, svgMarkup]);

  // Native Non-Passive Wheel Zoom for 100% Smooth, Stable Zooming
  useEffect(() => {
    const viewport = viewportRef.current;
    if (!viewport) return;

    const onNativeWheel = (e: WheelEvent) => {
      e.preventDefault();
      e.stopPropagation();

      setIsInteracting(true);

      const zoomFactor = e.deltaY > 0 ? 0.92 : 1.08;

      setScale((prevScale) => {
        const nextScale = Math.min(8.0, Math.max(minScaleRef.current, prevScale * zoomFactor));
        if (nextScale === prevScale) return prevScale;

        const rect = viewport.getBoundingClientRect();
        const cursorX = e.clientX - rect.left;
        const cursorY = e.clientY - rect.top;

        setOffset((prevOffset) =>
          clampOffset(
            {
              x: cursorX - (cursorX - prevOffset.x) * (nextScale / prevScale),
              y: cursorY - (cursorY - prevOffset.y) * (nextScale / prevScale),
            },
            nextScale
          )
        );

        return nextScale;
      });

      const timer = setTimeout(() => setIsInteracting(false), 200);
      return () => clearTimeout(timer);
    };

    viewport.addEventListener('wheel', onNativeWheel, { passive: false });
    return () => viewport.removeEventListener('wheel', onNativeWheel);
  }, [clampOffset]);

  useEffect(() => {
    markObject(hoveredId, 'svg-hover');
  }, [hoveredId, markObject]);

  useEffect(() => {
    markObject(selectedSvgId, 'svg-selected');
  }, [markObject, selectedSvgId]);

  useEffect(() => {
    markObject(searchResultId, 'svg-search-match');
  }, [markObject, searchResultId]);

  useEffect(() => {
    queryObjects().forEach((element) => {
      const type = readMetadata(element)?.type as LayerKey | undefined;
      if (type && type in layers) {
        element.classList.toggle('svg-layer-hidden', !layers[type]);
      }
    });
  }, [layers, queryObjects, readMetadata, svgMarkup]);

  useEffect(() => {
    if (!selectedItem) return;
    const match = queryObjects().find(
      (element) =>
        readMetadata(element)?.type === selectedItem.type &&
        (element.id === selectedItem.id ||
          readMetadata(element)?.code === selectedItem.code ||
          readMetadata(element)?.name === selectedItem.name)
    );
    setSelectedSvgId(match?.id);
  }, [queryObjects, readMetadata, selectedItem]);

  useEffect(() => {
    const needle = globalSearch.trim().toLowerCase();
    if (!needle) {
      setSearchResultId(undefined);
      return;
    }
    const match = queryObjects().find((element) =>
      [readMetadata(element)?.name, readMetadata(element)?.code, element.id].some((value) =>
        value?.toLowerCase().includes(needle)
      )
    );
    setSearchResultId(match?.id);
  }, [globalSearch, queryObjects, readMetadata]);

  const selectSvgElement = useCallback(
    (element: Element | null) => {
      const target = element?.closest(viewerObjectSelector);
      if (!target) return;
      const metadata = readMetadata(target);
      if (!metadata) return;
      setSelectedSvgId(metadata.id);
      selectMetadataItem(metadata);
    },
    [readMetadata, selectMetadataItem]
  );

  const handleMouseDown = (event: ReactMouseEvent) => {
    if (event.button !== 0) return;
    setIsInteracting(true);
    dragging.current = { active: true, x: event.clientX, y: event.clientY };
  };

  const handleMouseMove = (event: ReactMouseEvent) => {
    const target = (event.target as Element).closest(viewerObjectSelector);
    setHoveredId(target?.id);
    if (!dragging.current.active) return;

    const dx = event.clientX - dragging.current.x;
    const dy = event.clientY - dragging.current.y;
    dragging.current = { active: true, x: event.clientX, y: event.clientY };

    setOffset((value) => {
      const next = { x: value.x + dx, y: value.y + dy };
      return clampOffset(next, scale);
    });
  };

  const handleMouseUp = () => {
    dragging.current.active = false;
    setIsInteracting(false);
  };

  const exportSvg = () => {
    downloadBlob(new Blob([svgMarkup], { type: 'image/svg+xml' }), 'factory-layout.svg');
  };

  const exportPng = () => {
    const svg = contentRef.current?.querySelector('svg');
    if (!(svg instanceof SVGSVGElement)) return;
    const serialized = new XMLSerializer().serializeToString(svg);
    const image = new Image();
    const url = URL.createObjectURL(new Blob([serialized], { type: 'image/svg+xml' }));
    image.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = Math.max(1, Math.ceil(image.width || 1600));
      canvas.height = Math.max(1, Math.ceil(image.height || 1000));
      canvas.getContext('2d')?.drawImage(image, 0, 0);
      canvas.toBlob((blob) => {
        if (blob) downloadBlob(blob, 'factory-layout.png');
        URL.revokeObjectURL(url);
      }, 'image/png');
    };
    image.src = url;
  };

  const handleWheel = (event: React.WheelEvent) => {
    event.preventDefault();
  };

  return (
    <Paper elevation={0} sx={{ height: '100%', border: 1, borderColor: 'divider', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
      <Box sx={{ p: 1.5, borderBottom: 1, borderColor: 'divider', display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
        <Typography variant="h6" sx={{ mr: 1 }}>
          Factory Layout
        </Typography>

        {/* 2D / 3D Mode Toggle Group */}
        <ToggleButtonGroup
          size="small"
          value={viewMode}
          exclusive
          onChange={(_, nextMode) => {
            if (nextMode) setViewMode(nextMode);
          }}
          sx={{ mr: 1 }}
        >
          <ToggleButton value="2D">2D Plan</ToggleButton>
          <ToggleButton value="3D">
            <ViewInArIcon fontSize="small" sx={{ mr: 0.5 }} />
            3D View
          </ToggleButton>
        </ToggleButtonGroup>

        {/* View Direction Dropdown (matching ShareCAD CAD views) */}
        <FormControl size="small" sx={{ minWidth: 130 }}>
          <Select
            value={viewDirection}
            onChange={(e) => setViewDirection(e.target.value as ViewDirection)}
            displayEmpty
            size="small"
          >
            <MenuItem value="Top View">Top View</MenuItem>
            <MenuItem value="SW Isometric">SW Isometric</MenuItem>
            <MenuItem value="SE Isometric">SE Isometric</MenuItem>
            <MenuItem value="NE Isometric">NE Isometric</MenuItem>
            <MenuItem value="NW Isometric">NW Isometric</MenuItem>
            <MenuItem value="Front View">Front View</MenuItem>
            <MenuItem value="Back View">Back View</MenuItem>
            <MenuItem value="Left View">Left View</MenuItem>
            <MenuItem value="Right View">Right View</MenuItem>
          </Select>
        </FormControl>

        {/* Render Shading Dropdown (matching ShareCAD 3D modes) */}
        <FormControl size="small" sx={{ minWidth: 150 }}>
          <Select
            value={renderStyle}
            onChange={(e) => setRenderStyle(e.target.value as RenderStyle)}
            displayEmpty
            size="small"
          >
            <MenuItem value="3D Smooth Shading">3D Smooth Shading</MenuItem>
            <MenuItem value="3D Flat Shading">3D Flat Shading</MenuItem>
            <MenuItem value="3D Wireframe">3D Wireframe</MenuItem>
            <MenuItem value="3D Hidden Lines">3D Hidden Lines</MenuItem>
          </Select>
        </FormControl>

        <TextField
          size="small"
          label="Search"
          value={globalSearch}
          onChange={(event) => setGlobalSearch(event.target.value)}
          InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon fontSize="small" /></InputAdornment> }}
          inputProps={{ 'aria-label': 'Search factory layout' }}
          sx={{ minWidth: 180, ml: 'auto' }}
        />
        <Tooltip title="Zoom in">
          <IconButton aria-label="Zoom in" onClick={() => { if (viewMode === '3D') { viewer3DRef.current?.zoomIn(); } else { setScale((value) => Math.min(8, value * 1.15)); } }}>
            <ZoomInIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Zoom out">
          <IconButton aria-label="Zoom out" onClick={() => { if (viewMode === '3D') { viewer3DRef.current?.zoomOut(); } else { setScale((value) => Math.max(minScaleRef.current, value / 1.15)); } }}>
            <ZoomOutIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Reset view">
          <IconButton aria-label="Reset view" onClick={() => { if (viewMode === '3D') { viewer3DRef.current?.resetView(); } else { fitToScreen(); } }}>
            <RestartAltIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Fit to screen">
          <IconButton aria-label="Fit to screen" onClick={() => { if (viewMode === '3D') { viewer3DRef.current?.resetView(); } else { fitToScreen(); } }}>
            <FitScreenIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Fullscreen">
          <IconButton aria-label="Fullscreen" onClick={() => viewportRef.current?.requestFullscreen()}>
            <FullscreenIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Layers">
          <IconButton aria-label="Layer toggle" onClick={(event) => setLayerAnchor(event.currentTarget)}>
            <LayersIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Export SVG">
          <IconButton aria-label="Export SVG" onClick={exportSvg}>
            <DownloadIcon />
          </IconButton>
        </Tooltip>
        <Tooltip title="Export PNG">
          <ToggleButton size="small" value="png" aria-label="Export PNG" onClick={exportPng}>
            PNG
          </ToggleButton>
        </Tooltip>
      </Box>

      <Menu anchorEl={layerAnchor} open={Boolean(layerAnchor)} onClose={() => setLayerAnchor(null)}>
        {(Object.keys(layerLabels) as LayerKey[]).map((key) => (
          <MenuItem key={key}>
            <FormControlLabel
              control={<Checkbox checked={layers[key]} onChange={(event) => setLayers((value) => ({ ...value, [key]: event.target.checked }))} />}
              label={layerLabels[key]}
            />
          </MenuItem>
        ))}
      </Menu>

      <Box sx={{ position: 'relative', flex: 1, minHeight: 360, overflow: 'hidden' }}>
        {loading && (
          <Stack sx={{ p: 2 }} spacing={1}>
            <Skeleton height={40} />
            <Skeleton variant="rectangular" height={300} />
          </Stack>
        )}
        {error && <Alert severity="error" sx={{ m: 2 }}>{error}</Alert>}
        {metadataWarning && !error && (
          <Alert severity="info" sx={{ position: 'absolute', top: 12, left: 12, right: 12, zIndex: 2 }}>
            {metadataWarning}
          </Alert>
        )}
        {!loading && !error && !svgMarkup && <Alert severity="warning" sx={{ m: 2 }}>Factory layout SVG is missing.</Alert>}

        {/* 3D WebGL Scene Container */}
        {viewMode === '3D' && !loading && !error && (
          <Box sx={{ width: '100%', height: '100%', position: 'absolute', inset: 0, zIndex: 1 }}>
            <FactoryLayout3DViewer
              ref={viewer3DRef}
              metadata={layoutMetadata}
              viewDirection={viewDirection}
              renderStyle={renderStyle}
              selectedId={selectedSvgId}
            />
          </Box>
        )}

        {/* 2D Plan View Container */}
        <Box
          ref={viewportRef}
          role="application"
          aria-label="Interactive factory layout viewer"
          tabIndex={0}
          onWheel={handleWheel}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={() => {
            handleMouseUp();
            setHoveredId(undefined);
          }}
          onClick={(event) => selectSvgElement(event.target as Element)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' || event.key === ' ') selectSvgElement(event.target as Element);
          }}
          sx={{
            height: '100%',
            minHeight: 360,
            overflow: 'hidden',
            cursor: dragging.current.active ? 'grabbing' : 'grab',
            bgcolor: '#FAFAFA',
            userSelect: 'none',
            visibility: viewMode === '2D' ? 'visible' : 'hidden',
          }}
        >
          {loading && <CircularProgress size={28} sx={{ position: 'absolute', right: 20, bottom: 20 }} />}
          <Box
            ref={contentRef}
            className="factory-layout-svg"
            sx={{
              transform,
              transformOrigin: '0 0',
              width: 841,
              height: 594,
              transition: isInteracting ? 'none' : 'transform 100ms ease-out',
              '& > svg': {
                width: '841px !important',
                height: '594px !important',
                display: 'block',
              },
            }}
            dangerouslySetInnerHTML={{ __html: svgMarkup }}
          />
        </Box>
      </Box>
    </Paper>
  );
}
