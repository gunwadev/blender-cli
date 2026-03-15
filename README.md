# blender-cli

Command-line interface for Blender -- headless 3D modeling, export, and automation.

Built for use with AI assistants (Claude Code, etc.) to design and iterate on 3D models through conversation, without ever opening the Blender GUI.

## How It Works

Every command:
1. Generates a Python script using Blender's `bpy` API
2. Runs it headlessly via `blender --background --factory-startup --python script.py`
3. Returns structured results (human-readable or `--json`)

All state lives in `.blend` files on disk. Each command is stateless.

## Requirements

- **Blender** installed: `brew install --cask blender` (macOS) or [blender.org](https://www.blender.org/download/)
- **Python 3.10+**
- **uv** for package management: `brew install uv`

## Installation

```bash
git clone https://github.com/gunwamusic/blender-cli.git
cd blender-cli
uv sync
uv run blender-cli --version
```

## Quick Start

```bash
# Create a new document
blender-cli document new my_project.blend

# Add shapes
blender-cli mesh cube my_project.blend Body --size 4
blender-cli mesh cylinder my_project.blend Hole --radius 0.5 --depth 6

# Boolean subtraction
blender-cli boolean difference my_project.blend Result --base Body --tool Hole

# Add modifiers
blender-cli modifier bevel my_project.blend Result --width 0.2 --segments 3

# Measure
blender-cli measure object my_project.blend Result

# Export for 3D printing
blender-cli export file my_project.blend result.stl
```

## Commands

| Group | Commands | Purpose |
|-------|----------|---------|
| `session` | `version`, `health`, `addons` | Check Blender status |
| `document` | `new`, `info`, `save` | Create/manage .blend files |
| `object` | `list`, `info`, `delete`, `vertices`, `faces` | Inspect/manage objects |
| `mesh` | `cube`, `sphere`, `ico-sphere`, `cylinder`, `cone`, `torus`, `plane`, `monkey` | Create mesh primitives |
| `boolean` | `union`, `difference`, `intersect` | Combine/subtract shapes |
| `transform` | `move`, `rotate`, `scale`, `apply`, `copy` | Position objects |
| `modifier` | `subdivision`, `mirror`, `array`, `solidify`, `bevel`, `apply`, `remove` | Non-destructive modifiers |
| `material` | `assign`, `list`, `remove` | Materials and shading |
| `export` | `file`, `formats` | Export to STL, OBJ, FBX, glTF, PLY |
| `import` | `file` | Import external files |
| `measure` | `object`, `distance`, `bounds` | Measure geometry |
| `repl` | *(interactive)* | Interactive session mode |

### JSON Mode

Add `--json` before any command for machine-readable output:

```bash
blender-cli --json measure object my_project.blend MyCube
```

## Export Formats

| Format | Extensions | Use Case |
|--------|------------|----------|
| STL | .stl | 3D printing |
| OBJ | .obj | 3D rendering/visualization |
| FBX | .fbx | Game engines, animation |
| glTF | .gltf, .glb | Web, modern 3D interchange |
| PLY | .ply | Point clouds, scanning |

## Running Tests

```bash
# Unit tests (no Blender required)
uv run pytest blender_cli/tests/test_core.py -v

# E2E tests (requires Blender installed)
uv run pytest blender_cli/tests/test_full_e2e.py -v

# All tests
uv run pytest blender_cli/tests/ -v
```

## License

MIT
