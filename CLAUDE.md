# Blender CLI - AI-Powered 3D Modeling from the Command Line

## What This Project Is

A command-line tool (`blender-cli`) that lets you create 3D models, export them for 3D printing or rendering, and manipulate scene files -- all without opening a GUI. It wraps Blender's powerful 3D engine and makes it scriptable.

Built for use with Claude Code (or any AI assistant) to design and iterate on 3D models through conversation.

## Prerequisites

- **Blender** must be installed: `brew install --cask blender`
- **uv** for Python package management: `brew install uv`
- The CLI auto-detects Blender's location. If it can't find it, set `BLENDER_CMD=/path/to/blender`

## Installation

```bash
uv sync
uv run blender-cli --version
```

## How the CLI Works

Every command:
1. Generates a Python script using Blender's bpy API
2. Runs it headlessly via `blender --background --factory-startup --python script.py`
3. Returns structured results (human-readable or `--json`)

All state lives in `.blend` document files on disk. Each command is stateless.

## CLI Commands

| Group | Commands | Purpose |
|-------|----------|---------|
| `session` | `version`, `health`, `addons` | Check Blender status |
| `document` | `new`, `info`, `save` | Create/manage .blend files |
| `object` | `list`, `info`, `delete`, `vertices`, `faces` | Inspect/manage objects |
| `mesh` | `cube`, `sphere`, `ico-sphere`, `cylinder`, `cone`, `torus`, `plane`, `monkey` | Create primitive meshes |
| `boolean` | `union`, `difference`, `intersect` | Combine/subtract shapes |
| `transform` | `move`, `rotate`, `scale`, `apply`, `copy` | Position/transform objects |
| `modifier` | `subdivision`, `mirror`, `array`, `solidify`, `bevel`, `apply`, `remove` | Non-destructive modifiers |
| `material` | `assign`, `list`, `remove` | Materials and shading |
| `export` | `file`, `formats` | Export to STL, OBJ, FBX, glTF, etc. |
| `import` | `file` | Import external files |
| `measure` | `object`, `distance`, `bounds` | Measure geometry |
| `repl` | *(interactive)* | Interactive session mode |

### JSON Mode

Add `--json` before any command for machine-readable output:
```bash
blender-cli --json measure object myfile.blend MyCube
```

## Output Folder Convention

Each design gets its own folder under `output/`:

```
output/
├── lamp-shade/            # One folder per design project
│   ├── build_script.py    # Blender build script
│   ├── part_name.stl      # 3D-printable STL file(s)
│   └── source.blend       # Editable Blender source
├── phone-stand/
│   └── ...
└── cable-clip/
    └── ...
```

**Rules:**
- New design request = new folder under `output/`
- Revised version = update files in same folder, delete old versions
- Always clean up `.blend1`, `__pycache__`, and superseded files
- Keep only: final build script, final exports, and Blender source

## No Absolute Paths -- Ever

**This is a hard rule.** All files in this repo must be portable and work on any machine.

- **NEVER** use absolute paths like `/Users/someone/...` or `C:\Users\...` in any file
- **NEVER** include usernames, home directories, or machine-specific paths
- Build scripts must use **relative paths** from the script's own location:
  ```python
  import os
  script_dir = os.path.dirname(os.path.abspath(__file__))
  output_path = os.path.join(script_dir, 'my_part.stl')
  ```
- CLI commands should use **relative paths** from the working directory:
  ```bash
  blender-cli document new ./output/my-design/part.blend
  ```

## Building Complex Models

The CLI commands handle primitives and simple operations. For complex/organic models, write a Blender Python script directly:

```bash
# Execute a custom build script
blender --background --factory-startup --python output/my-design/build.py
```

Build scripts should:
- Use `bpy.ops.mesh.primitive_*` for primitives
- Use modifiers for complex operations (boolean, subdivision, array, etc.)
- Output JSON results with `__CLI_JSON__` markers (see `utils/json_output.py`)
- Save to `.blend` and export to `.stl`/`.obj`/`.fbx`/`.gltf` as needed
- **Use `os.path.dirname(os.path.abspath(__file__))` for all file paths**

## 3D Print Export Workflow

```bash
# 1. Create a document
blender-cli document new output/my-design/part.blend

# 2. Build the geometry
blender-cli mesh cube output/my-design/part.blend Body --size 4
blender-cli mesh cylinder output/my-design/part.blend Hole --radius 0.5 --depth 6

# 3. Boolean subtraction
blender-cli boolean difference output/my-design/part.blend BodyWithHole --base Body --tool Hole

# 4. Export STL for your slicer
blender-cli export file output/my-design/part.blend output/my-design/part.stl

# 5. JSON mode for agent consumption
blender-cli --json measure object output/my-design/part.blend BodyWithHole
```

## Running Tests

```bash
uv run pytest blender_cli/tests/ -v
```

- Unit tests run without Blender
- E2E tests require Blender installed

## Project Structure

```
Blender-cli/
├── CLAUDE.md                   # This file (AI assistant instructions)
├── BLENDER.md                  # Detailed SOP reference
├── pyproject.toml              # Project config (uv sync)
├── .gitignore
├── blender/                    # Blender source code (reference only)
├── blender_cli/                # The CLI package
│   ├── blender_cli.py          # CLI entry point (Click)
│   ├── core/                   # Document, shapes, booleans, export, etc.
│   ├── utils/                  # Runner, JSON output, errors
│   └── tests/                  # Unit + E2E tests
└── output/                     # Design projects (one folder each)
```

## Supported Export Formats

| Format | Extensions | Use Case |
|--------|------------|----------|
| STL | .stl | 3D printing (most slicers) |
| OBJ | .obj | 3D rendering/visualization |
| FBX | .fbx | Game engines, animation |
| glTF | .gltf, .glb | Web, modern 3D interchange |
| PLY | .ply | Point clouds, scanning |
