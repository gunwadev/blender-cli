"""Unit tests for Blender CLI harness - no Blender required."""

import json
import os
import tempfile

import pytest

from blender_cli.utils.json_output import (
    JSON_START,
    JSON_END,
    wrap_json,
    extract_json,
    format_output,
)
from blender_cli.utils.errors import (
    BlenderCLIError,
    BlenderNotFoundError,
    ScriptExecutionError,
    DocumentError,
    ExportError,
    GeometryError,
)
from blender_cli.utils.runner import build_script
from blender_cli.core.export import SUPPORTED_FORMATS, list_formats


# ============================================================
# JSON Output Tests
# ============================================================

class TestWrapJson:
    def test_wraps_dict(self):
        data = {"status": "ok", "value": 42}
        result = wrap_json(data)
        assert result.startswith(JSON_START)
        assert result.endswith(JSON_END)
        inner = result[len(JSON_START):-len(JSON_END)]
        assert json.loads(inner) == data

    def test_wraps_empty_dict(self):
        result = wrap_json({})
        inner = result[len(JSON_START):-len(JSON_END)]
        assert json.loads(inner) == {}


class TestExtractJson:
    def test_extracts_from_clean_output(self):
        data = {"status": "ok"}
        output = wrap_json(data)
        assert extract_json(output) == data

    def test_extracts_from_noisy_output(self):
        data = {"status": "ok", "version": "5.0"}
        output = f"Blender startup info...\n{wrap_json(data)}\nMore output..."
        assert extract_json(output) == data

    def test_returns_none_on_missing_markers(self):
        assert extract_json("no markers here") is None
        assert extract_json(f"{JSON_START}no end") is None
        assert extract_json(f"no start{JSON_END}") is None

    def test_handles_nested_json(self):
        data = {"status": "ok", "obj": {"name": "Cube", "dims": [1, 2, 3]}}
        output = wrap_json(data)
        assert extract_json(output) == data


class TestFormatOutput:
    def test_json_mode(self):
        data = {"status": "ok", "value": 42}
        result = format_output(data, json_mode=True)
        assert json.loads(result) == data

    def test_human_mode_ok(self):
        data = {"status": "ok", "name": "Cube", "faces": 6}
        result = format_output(data, json_mode=False)
        assert "name: Cube" in result
        assert "faces: 6" in result
        assert "status" not in result

    def test_human_mode_error(self):
        data = {"status": "error", "error": "Not found"}
        result = format_output(data, json_mode=False)
        assert "Error: Not found" in result

    def test_human_mode_list(self):
        data = {"status": "ok", "items": ["a", "b", "c"]}
        result = format_output(data, json_mode=False)
        assert "items:" in result
        assert "  - a" in result

    def test_human_mode_nested_dict(self):
        data = {"status": "ok", "bounds": {"xmin": 0, "xmax": 10}}
        result = format_output(data, json_mode=False)
        assert "bounds:" in result
        assert "xmin: 0" in result


# ============================================================
# Error Tests
# ============================================================

class TestErrors:
    def test_base_error(self):
        e = BlenderCLIError("test")
        assert str(e) == "test"
        assert isinstance(e, Exception)

    def test_not_found_error(self):
        e = BlenderNotFoundError("blender missing")
        assert isinstance(e, BlenderCLIError)

    def test_script_error_with_details(self):
        e = ScriptExecutionError("failed", stderr="traceback", returncode=1)
        assert str(e) == "failed"
        assert e.stderr == "traceback"
        assert e.returncode == 1

    def test_document_error(self):
        assert isinstance(DocumentError("doc err"), BlenderCLIError)

    def test_export_error(self):
        assert isinstance(ExportError("export err"), BlenderCLIError)

    def test_geometry_error(self):
        assert isinstance(GeometryError("geo err"), BlenderCLIError)


# ============================================================
# Script Builder Tests
# ============================================================

class TestBuildScript:
    def test_includes_bpy_import(self):
        script = build_script("x = 1")
        assert "import bpy" in script

    def test_includes_json_markers(self):
        script = build_script("x = 1")
        assert "__CLI_JSON__" in script
        assert "_output" in script

    def test_wraps_in_try_except(self):
        script = build_script("x = 1")
        assert "try:" in script
        assert "except Exception" in script

    def test_indents_user_code(self):
        script = build_script("x = 1\ny = 2")
        lines = script.split("\n")
        # User code should be indented inside try block
        user_lines = [l for l in lines if "x = 1" in l or "y = 2" in l]
        for line in user_lines:
            assert line.startswith("    ")

    def test_result_expr(self):
        script = build_script("x = 42", result_expr="{'value': x}")
        assert "_output({'value': x})" in script

    def test_no_result_expr(self):
        script = build_script("_output({'status': 'ok'})")
        # def _output, user _output call, and except _output = 3 total
        assert script.count("_output(") == 3


# ============================================================
# Export Format Tests
# ============================================================

class TestExportFormats:
    def test_supported_formats_exist(self):
        assert "stl" in SUPPORTED_FORMATS
        assert "obj" in SUPPORTED_FORMATS
        assert "fbx" in SUPPORTED_FORMATS
        assert "gltf" in SUPPORTED_FORMATS
        assert "ply" in SUPPORTED_FORMATS

    def test_format_extensions(self):
        assert ".stl" in SUPPORTED_FORMATS["stl"]["extensions"]
        assert ".obj" in SUPPORTED_FORMATS["obj"]["extensions"]
        assert ".fbx" in SUPPORTED_FORMATS["fbx"]["extensions"]
        assert ".gltf" in SUPPORTED_FORMATS["gltf"]["extensions"]
        assert ".glb" in SUPPORTED_FORMATS["gltf"]["extensions"]

    def test_list_formats_returns_all(self):
        result = list_formats()
        assert result["status"] == "ok"
        names = [f["name"] for f in result["formats"]]
        assert "stl" in names
        assert "fbx" in names
        assert "gltf" in names


# ============================================================
# Runner Discovery Tests (mocked)
# ============================================================

class TestBlenderDiscovery:
    def test_find_blender_with_invalid_custom_path(self):
        from blender_cli.utils.runner import find_blender_cmd
        with pytest.raises(BlenderNotFoundError):
            find_blender_cmd("/nonexistent/path/blender")

    def test_find_blender_env_var(self, monkeypatch, tmp_path):
        # Create a fake executable
        fake = tmp_path / "blender"
        fake.write_text("#!/bin/sh\n")
        fake.chmod(0o755)
        monkeypatch.setenv("BLENDER_CMD", str(fake))
        from blender_cli.utils.runner import find_blender_cmd
        result = find_blender_cmd()
        assert result == str(fake)


# ============================================================
# CLI Click Tests
# ============================================================

class TestCLIStructure:
    def test_cli_group_exists(self):
        from blender_cli.blender_cli import cli
        assert cli.name == "cli"

    def test_has_subcommands(self):
        from blender_cli.blender_cli import cli
        commands = list(cli.commands.keys())
        assert "session" in commands
        assert "document" in commands
        assert "object" in commands
        assert "mesh" in commands
        assert "boolean" in commands
        assert "transform" in commands
        assert "modifier" in commands
        assert "material" in commands
        assert "export" in commands
        assert "import" in commands
        assert "measure" in commands
        assert "repl" in commands

    def test_mesh_subcommands(self):
        from blender_cli.blender_cli import cli
        mesh_group = cli.commands["mesh"]
        mesh_commands = list(mesh_group.commands.keys())
        assert "cube" in mesh_commands
        assert "sphere" in mesh_commands
        assert "cylinder" in mesh_commands
        assert "cone" in mesh_commands
        assert "torus" in mesh_commands
        assert "plane" in mesh_commands
        assert "monkey" in mesh_commands

    def test_boolean_subcommands(self):
        from blender_cli.blender_cli import cli
        bool_group = cli.commands["boolean"]
        assert "union" in bool_group.commands
        assert "difference" in bool_group.commands
        assert "intersect" in bool_group.commands

    def test_modifier_subcommands(self):
        from blender_cli.blender_cli import cli
        mod_group = cli.commands["modifier"]
        mod_commands = list(mod_group.commands.keys())
        assert "subdivision" in mod_commands
        assert "mirror" in mod_commands
        assert "array" in mod_commands
        assert "solidify" in mod_commands
        assert "bevel" in mod_commands
        assert "apply" in mod_commands
        assert "remove" in mod_commands
