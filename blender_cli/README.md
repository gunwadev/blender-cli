# blender-cli

Command-line interface for Blender - headless 3D modeling and export.

## Installation

```bash
uv sync
uv run blender-cli --version
```

## Requirements

- Python 3.10+
- Blender installed (`brew install --cask blender`)

## Quick Start

```bash
# Create a new document
blender-cli document new my_project.blend

# Add a cube
blender-cli mesh cube my_project.blend MyCube --size 3

# Export to STL
blender-cli export file my_project.blend output.stl

# JSON mode for automation
blender-cli --json measure object my_project.blend MyCube
```

See CLAUDE.md for full documentation.
