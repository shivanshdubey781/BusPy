# CEP Architecture v0.1.0

Status: Architecture Frozen

CEP v0.1.0 establishes the long-term layered structure for factory engineering drawings.

## Layers

1. Application Layer
2. Repository Layer
3. Geometry Layer
4. Configuration
5. Layout Engine
6. Rendering Engine
7. Exporters

## Application Entry Point

`build.py` is intentionally small. It creates `DrawingPipeline` and runs it.

The drawing pipeline owns the application flow:

1. Load configuration
2. Load repository
3. Initialize geometry
4. Initialize canvas
5. Initialize layers
6. Render
7. Export
8. Finish

## Frozen Rendering Sequence

1. Border
2. Title Block
3. North Arrow
4. Plot
5. Roads
6. Buildings
7. Parking
8. Utilities
9. Logistics
10. Machines
11. Dimensions
12. Legends

## Engineering Rule

Renderers draw only. Engineering decisions belong in the repository, geometry, or layout layers.

The current v0.1.0 implementation keeps a transitional layout adapter in `DrawingPipeline` for existing building coordinates. Future layout work should replace this with explicit page-space properties before renderer execution.

## Milestone

CEP Version: 0.1.0

Architecture Frozen:

- Repository Layer: OK
- Geometry Layer: OK
- Rendering Layer: OK
- Application Layer: OK

Ready for Factory Engineering.
