import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '../../..');
const page = readFileSync(resolve(root, 'src/pages/EngineeringPage.tsx'), 'utf8');
const api = readFileSync(resolve(root, 'src/engineering/services/engineeringApi.ts'), 'utf8');
const tree = readFileSync(resolve(root, 'src/engineering/components/EngineeringTree.tsx'), 'utf8');
const grid = readFileSync(resolve(root, 'src/engineering/components/EngineeringGrid.tsx'), 'utf8');
const details = readFileSync(resolve(root, 'src/engineering/components/DetailsPanel.tsx'), 'utf8');
const context = readFileSync(resolve(root, 'src/engineering/context/EngineeringWorkspaceContext.tsx'), 'utf8');
const viewer = readFileSync(resolve(root, 'src/engineering/components/FactoryLayoutViewer.tsx'), 'utf8');
const layoutApi = readFileSync(resolve(root, 'src/engineering/services/layoutApi.ts'), 'utf8');
const metadataService = readFileSync(resolve(root, 'src/engineering/metadata/metadataService.ts'), 'utf8');
const metadataTypes = readFileSync(resolve(root, 'src/engineering/metadata/metadataTypes.ts'), 'utf8');
const backendLayout = readFileSync(resolve(root, '../backend/app/api/layout.py'), 'utf8');

test('Engineering Workspace is mounted as a three-panel responsive layout', () => {
  assert.match(page, /EngineeringWorkspaceProvider/);
  assert.match(page, /EngineeringTree/);
  assert.match(page, /FactoryLayoutViewer/);
  assert.match(page, /DetailsPanel/);
});

test('Engineering API integration uses only approved REST endpoints', () => {
  assert.match(api, /\/api\/buildings/);
  assert.match(api, /\/api\/departments/);
  assert.match(api, /\/api\/equipment/);
  assert.doesNotMatch(api, /repository|assets\/.*json|\.json'/);
});

test('Engineering Tree supports search, icons, selection, and expand collapse', () => {
  assert.match(tree, /TextField/);
  assert.match(tree, /selected=/);
  assert.match(tree, /ExpandLessIcon/);
  assert.match(tree, /ExpandMoreIcon/);
  assert.match(tree, /PrecisionManufacturingIcon/);
});

test('AG Grid is configured for read-only enterprise workspace behavior', () => {
  assert.match(grid, /AgGridReact/);
  assert.match(grid, /CsvExportModule/);
  assert.match(grid, /exportDataAsCsv/);
  assert.match(grid, /pagination/);
  assert.match(grid, /filter: true/);
  assert.match(grid, /resizable: true/);
  assert.match(grid, /quickFilterText/);
  assert.match(grid, /suppressClickEdit/);
  assert.match(grid, /rowSelection="single"/);
});

test('Selection state and details panel expose required engineering fields', () => {
  assert.match(context, /selectedItem/);
  assert.match(context, /selectItem/);
  assert.match(context, /collapseTree/);
  assert.match(context, /expandTree/);
  assert.match(page, /onClick=\{exportGrid\}/);
  for (const label of ['Connected Load', 'Air Consumption', 'Water Consumption', 'Lifecycle', 'Replacement Value']) {
    assert.match(details, new RegExp(label));
  }
});

test('SVG viewer is placeholder only', () => {
  assert.doesNotMatch(page, /SvgViewerPlaceholder/);
  assert.match(viewer, /Factory Layout/);
  assert.doesNotMatch(viewer, /SVG Viewer Coming Soon/);
});

test('SVG-001 loads layout SVG through the approved REST endpoint', () => {
  assert.match(layoutApi, /\/api\/layout/);
  assert.match(backendLayout, /image\/svg\+xml/);
  assert.match(backendLayout, /ga001\.svg/);
});

test('SVG-001 uses metadata-only object identity and synchronizes selection', () => {
  assert.match(viewer, /data-type/);
  assert.match(viewer, /data-code/);
  assert.match(viewer, /data-name/);
  assert.match(viewer, /getLayoutMetadata/);
  assert.match(viewer, /metadataBySvgId/);
  assert.match(viewer, /selectMetadataItem/);
  assert.match(context, /selectMetadataItem/);
  assert.doesNotMatch(viewer, /fill=|stroke=/);
});

test('SVG-002 frontend loads external metadata JSON by svg_id', () => {
  assert.match(metadataService, /\/api\/layout\/metadata/);
  assert.match(metadataTypes, /svg_id/);
  assert.match(metadataTypes, /guid/);
  assert.match(metadataTypes, /building/);
  assert.match(metadataTypes, /department/);
  assert.match(viewer, /embeddedMetadata/);
  assert.match(viewer, /metadataFromJson/);
});

test('SVG-001 supports zoom, pan, search, layers, highlighting, and export', () => {
  for (const token of ['Zoom in', 'Zoom out', 'Fit to screen', 'Fullscreen', 'Layer toggle', 'Export SVG', 'Export PNG']) {
    assert.match(viewer, new RegExp(token));
  }
  assert.match(viewer, /onWheel/);
  assert.match(viewer, /onMouseDown/);
  assert.match(viewer, /onMouseMove/);
  assert.match(viewer, /svg-selected/);
  assert.match(viewer, /svg-hover/);
  assert.match(viewer, /svg-search-match/);
  assert.match(viewer, /svg-layer-hidden/);
});
