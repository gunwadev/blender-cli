# Blender CLI Harness - Standard Operating Procedure

## Overview

The Blender CLI harness (`blender-cli`) provides a complete command-line interface for Blender 3D operations. It wraps Blender's Python API (bpy) via headless execution, enabling scriptable and agent-consumable 3D modeling workflows.

## Architecture

### Execution Model

Each CLI command:
1. Generates a self-contained Python script using Blender's bpy API
2. Executes it via `blender --background --factory-startup --python script.py`
3. Extracts JSON-encoded results from stdout using `__CLI_JSON__` markers
4. Presents results in human-readable or `--json` format

### State Model

- **File-based state**: All state persists in `.blend` documents on disk
- **No long-running process**: Each command is a standalone Blender invocation
- **Factory startup**: `--factory-startup` ensures no user preferences interfere
- **Atomic writes**: Document modifications save atomically via `bpy.ops.wm.save_as_mainfile()`

### Blender Discovery

Priority order:
1. `--blender-path` CLI option
2. `BLENDER_CMD` environment variable
3. System PATH (`which blender`)
4. Platform-specific search paths (macOS .app, Linux /usr/bin, snap, etc.)

## Command Groups

### session
- `version` - Blender version info
- `health` - Connectivity/health check
- `addons` - List available addons

### document
- `new <path>` - Create new .blend document (empty scene)
- `info <path>` - Document details, objects, collections
- `save <path> [--as <newpath>]` - Save document

### object
- `list <path> [--type <filter>]` - List objects (filter: MESH, LIGHT, CAMERA, etc.)
- `info <path> <name>` - Inspect object properties, modifiers, materials
- `delete <path> <name>` - Remove object
- `vertices <path> <name>` - List mesh vertices
- `faces <path> <name>` - List mesh faces

### mesh (primitives)
- `cube`, `sphere`, `ico-sphere`, `cylinder`, `cone`, `torus`, `plane`, `monkey`
- All support `--x/--y/--z` positioning

### boolean
- `union` - Combine two objects
- `difference` - Subtract tool from base
- `intersect` - Keep intersection only

### transform
- `move` - Translate (relative or absolute)
- `rotate` - Rotate in degrees
- `scale` - Scale by factors
- `apply` - Freeze transforms
- `copy` - Duplicate object

### modifier
- `subdivision` - Smooth subdivision surface
- `mirror` - Mirror across axes
- `array` - Linear array duplication
- `solidify` - Add thickness to surfaces
- `bevel` - Bevel edges
- `apply <modifier>` - Bake modifier to mesh
- `remove <modifier>` - Delete modifier

### material
- `assign` - Create and assign material (color, metallic, roughness)
- `list` - List all materials
- `remove` - Remove materials from object

### export
- `file <doc> <output> [--objects <names>]` - Export to STL/OBJ/FBX/glTF/PLY
- `formats` - List supported formats

### import
- `file <doc> <input>` - Import STL/OBJ/FBX/glTF/PLY into document

### measure
- `object <doc> <name>` - Volume, area, topology, bounds, center of mass
- `distance <doc> <obj1> <obj2>` - Distance between objects
- `bounds <doc> [--object <name>]` - Bounding box

### repl
- Interactive mode with `open`, `new`, `info`, `objects`, `measure`, `run` commands

## Output Modes

### Human-readable (default)
```
dimensions:
  x: 2.0
  y: 2.0
  z: 2.0
vertices: 8
faces: 6
```

### JSON (`--json`)
```json
{
  "status": "ok",
  "object": {
    "name": "Cube",
    "dimensions": {"x": 2.0, "y": 2.0, "z": 2.0},
    "vertices": 8,
    "faces": 6
  }
}
```

## Error Handling

All errors return structured output:
```json
{
  "status": "error",
  "error": "Object not found: MyCube",
  "type": "ScriptExecutionError"
}
```

## Prerequisites

- **Blender** installed with `blender` accessible
- **Python 3.10+**
- **click** package (installed automatically)

## Example Workflow

```bash
# Create document and add shapes
blender-cli document new project.blend
blender-cli mesh cube project.blend MainBody --size 4
blender-cli mesh cylinder project.blend Hole --radius 0.5 --depth 6 --x 1

# Boolean subtraction
blender-cli boolean difference project.blend BodyWithHole --base MainBody --tool Hole

# Add modifiers
blender-cli modifier bevel project.blend BodyWithHole --width 0.1 --segments 3
blender-cli modifier apply project.blend BodyWithHole Bevel

# Measure result
blender-cli measure object project.blend BodyWithHole

# Export to STL
blender-cli export file project.blend output.stl --objects BodyWithHole

# JSON mode for agent consumption
blender-cli --json measure object project.blend BodyWithHole
```
