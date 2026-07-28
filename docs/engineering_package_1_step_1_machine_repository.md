# Engineering Package-1 Step-1: Machine Repository

Status: Complete

## Architecture

Machines are engineering assets, not inventory rows.

A machine stores its building assignment and local building offsets only. It does not know page coordinates. Page-space placement belongs to the future Layout Engine, and drawing belongs to the Machine Renderer.

## Data Model

The machine model now stores:

- Code and name
- Machine type
- Building code
- Physical size
- Offset inside the building
- Rotation
- Electrical load
- Air and foundation requirements
- Operator count
- Safety clearance

## Implementation

Updated files:

- `models/machine.py`
- `repository/machines.py`
- `engine/repository.py`
- `application/drawing_pipeline.py`

## Integration

`Repository.load_machines()` now loads the Python machine repository from `repository.machines`.

The drawing pipeline prints the machine collection during repository loading. This step intentionally stops before SVG rendering.

## Testing

Verified with:

```powershell
python -m compileall models repository application
python build.py
```

Expected result:

- Configuration loads
- Repository loads
- Machines print one entry: `M001 CNC Plasma Cutting Machine`
- `output/ga001.svg` is regenerated

## Freeze

Engineering Package-1 Step-1: Machine Repository is complete.

Next step: Machine Renderer.
