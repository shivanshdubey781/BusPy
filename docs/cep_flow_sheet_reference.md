# CEP Flow Sheet Reference

Version: 1.0
Status: Working Reference

This document is a compact runtime and architecture flow sheet for the Crestview Engineering Platform (CEP).
It reflects the current code path used by the application and drawing pipeline.

## 1. Top-Level Architecture

Repository
  -> Validation
  -> Geometry
  -> Placement
  -> Process / Flow
  -> Routing
  -> Analysis
  -> Optimization
  -> Rendering
  -> Reporting
  -> Export

This is the core engineering chain used by the platform.

## 2. Runtime Entry Point

`build.py`
  -> `application.drawing_pipeline.DrawingPipeline.run()`
  -> `core.engine_manager.EngineManager.execute()`
  -> Rendering and export stages

## 3. Main Application Flow

Project bootstrap
  -> Load configuration
  -> Load repository data
  -> Load process steps
  -> Create project namespace
  -> Run engineering engines
  -> Render drawing
  -> Generate reports
  -> Export files
  -> Finish

## 4. Engineering Pipeline Flow

Repository
  -> ValidationEngine
  -> GeometryEngine
  -> PlacementEngine
  -> MachineLayoutEngine
  -> FlowEngine
  -> DistanceEngine
  -> TravelEngine
  -> CapacityEngine
  -> UtilizationEngine
  -> CostEngine
  -> OptimizationEngine
  -> ExecutiveDashboardEngine

Expected pipeline end state:

`READY FOR FACTORY INTELLIGENCE`

## 5. Drawing / Rendering Flow

DrawingPipeline
  -> SVGExporter
  -> RenderingEngine
  -> Canvas
  -> LayerEngine
  -> DrawingManager
  -> Drawing objects
  -> Renderers
  -> SVG output

### Drawing Manager Flow

DrawingManager
  -> General Arrangement drawing
  -> Machine drawing
  -> Flow drawing

### Renderer Flow

RenderingEngine
  -> SheetLayoutEngine
  -> BorderRenderer
  -> TitleBlockRenderer
  -> NorthArrowRenderer
  -> LegendRenderer
  -> ScaleBarRenderer
  -> BuildingRenderer
  -> DimensionRenderer
  -> MachineRenderer
  -> FlowRenderer
  -> ParkingRenderer
  -> UtilityRenderer
  -> LogisticsRenderer

## 6. Sheet Layout Flow

SheetLayoutEngine
  -> PaperSize
  -> PageRegion
  -> DrawingStandard
  -> SheetLayout

Allocated regions:

- `drawing_area`
- `legend_area`
- `titleblock_area`
- `scalebar_area`
- `north_area`
- `notes_area`
- `border_area`
- `frame_area`

Renderer contract:

- `titleblock.render(svg, sheet.titleblock_area)`
- `legend.render(svg, sheet.legend_area)`
- `scale_bar.render(svg, sheet.scalebar_area)`
- `north_arrow.render(svg, sheet.north_area)`

## 7. Report and Export Flow

Rendering complete
  -> ReportEngine
  -> ExcelExportEngine
  -> PdfReportEngine

Final artifacts:

- SVG drawing
- Excel report
- PDF report

## 8. Key Data Sources

- `repository/project.json`
- `repository/plot.json`
- `repository/buildings.json`
- `repository/departments.json`
- `repository/data/machines.json`
- `repository/utilities.json`
- `repository/roads.json`
- `repository/parking.json`
- `repository/logistics.json`
- `repository/data/process.json`
- `repository/data/production_flow.json`

## 9. Core Modules by Responsibility

### Platform Core

- `application/drawing_pipeline.py`
- `core/engine_manager.py`
- `core/validation_engine.py`
- `core/process_engine.py`
- `core/placement_engine.py`
- `core/flow_engine.py`
- `core/analysis/*`
- `core/optimization_engine.py`
- `core/executive_dashboard_engine.py`
- `core/report_engine.py`
- `core/excel_export_engine.py`
- `core/pdf_report_engine.py`

### Rendering Core

- `core/rendering/rendering_engine.py`
- `engine/svg_writer.py`
- `drawing/drawing_manager.py`
- `engine/layout/*`
- `engine/renderers/*`

## 10. Future Package Reuse

This same structure can be reused for:

- Electrical Layout
- Pneumatic Layout
- Hydraulic Layout
- Fire Fighting Layout
- Utility Master Plan
- Road Layout
- Drainage Layout
- HVAC Layout
- Piping and Instrumentation

## 11. Reference Rule

If a change affects any stage in the chain above, check:

1. Repository input
2. Engine order
3. Drawing region allocation
4. Renderer contract
5. Export output

That sequence keeps the platform stable and prevents regressions in the core pipeline.
