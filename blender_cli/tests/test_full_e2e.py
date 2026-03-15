"""End-to-end tests for Blender CLI harness - requires Blender installed."""

import json
import os
import shutil
import subprocess
import tempfile

import pytest

from blender_cli.utils.runner import find_blender_cmd, run_script


# Skip all tests if Blender is not installed
try:
    _blender_cmd = find_blender_cmd()
    HAS_BLENDER = True
except Exception:
    HAS_BLENDER = False

pytestmark = pytest.mark.skipif(not HAS_BLENDER, reason="Blender not installed")


@pytest.fixture
def blend_file(tmp_path):
    """Create a fresh .blend file for testing."""
    filepath = str(tmp_path / "test.blend")
    from blender_cli.core.project import new_document
    new_document(filepath)
    return filepath


@pytest.fixture
def blend_with_cube(blend_file):
    """Create a .blend file with a cube."""
    from blender_cli.core.primitives import add_cube
    add_cube(blend_file, "TestCube", size=2)
    return blend_file


# ============================================================
# Session Tests
# ============================================================

class TestSession:
    def test_version(self):
        from blender_cli.core.session import get_version
        result = get_version()
        assert result["status"] == "ok"
        assert "version" in result
        assert "major" in result["version"]
        assert "string" in result["version"]

    def test_health(self):
        from blender_cli.core.session import check_health
        result = check_health()
        assert result["status"] == "ok"
        assert result["healthy"] is True
        assert "blender_cmd" in result


# ============================================================
# Document Tests
# ============================================================

class TestDocument:
    def test_new_document(self, tmp_path):
        from blender_cli.core.project import new_document
        filepath = str(tmp_path / "new_test.blend")
        result = new_document(filepath)
        assert result["status"] == "ok"
        assert os.path.isfile(filepath)

    def test_open_document(self, blend_file):
        from blender_cli.core.project import open_document
        result = open_document(blend_file)
        assert result["status"] == "ok"
        assert "document" in result

    def test_document_info(self, blend_with_cube):
        from blender_cli.core.project import document_info
        result = document_info(blend_with_cube)
        assert result["status"] == "ok"
        assert result["document"]["object_count"] >= 1

    def test_save_as(self, blend_file, tmp_path):
        from blender_cli.core.project import save_document
        new_path = str(tmp_path / "saved_as.blend")
        result = save_document(blend_file, save_as=new_path)
        assert result["status"] == "ok"
        assert os.path.isfile(new_path)

    def test_list_objects(self, blend_with_cube):
        from blender_cli.core.project import list_objects
        result = list_objects(blend_with_cube)
        assert result["status"] == "ok"
        assert result["count"] >= 1
        names = [o["name"] for o in result["objects"]]
        assert "TestCube" in names

    def test_delete_object(self, blend_with_cube):
        from blender_cli.core.project import delete_object, list_objects
        result = delete_object(blend_with_cube, "TestCube")
        assert result["status"] == "ok"
        result2 = list_objects(blend_with_cube)
        names = [o["name"] for o in result2["objects"]]
        assert "TestCube" not in names


# ============================================================
# Primitives Tests
# ============================================================

class TestPrimitives:
    def test_add_cube(self, blend_file):
        from blender_cli.core.primitives import add_cube
        result = add_cube(blend_file, "MyCube", size=3)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MyCube"
        assert result["object"]["vertices"] == 8
        assert result["object"]["faces"] == 6

    def test_add_sphere(self, blend_file):
        from blender_cli.core.primitives import add_sphere
        result = add_sphere(blend_file, "MySphere", radius=2)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MySphere"
        assert result["object"]["vertices"] > 0

    def test_add_cylinder(self, blend_file):
        from blender_cli.core.primitives import add_cylinder
        result = add_cylinder(blend_file, "MyCyl", radius=1, depth=3)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MyCyl"

    def test_add_cone(self, blend_file):
        from blender_cli.core.primitives import add_cone
        result = add_cone(blend_file, "MyCone", radius1=2, depth=4)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MyCone"

    def test_add_torus(self, blend_file):
        from blender_cli.core.primitives import add_torus
        result = add_torus(blend_file, "MyTorus", major_radius=2, minor_radius=0.5)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MyTorus"

    def test_add_plane(self, blend_file):
        from blender_cli.core.primitives import add_plane
        result = add_plane(blend_file, "MyPlane", size=5)
        assert result["status"] == "ok"
        assert result["object"]["name"] == "MyPlane"

    def test_add_monkey(self, blend_file):
        from blender_cli.core.primitives import add_monkey
        result = add_monkey(blend_file, "Suzanne")
        assert result["status"] == "ok"
        assert result["object"]["name"] == "Suzanne"
        assert result["object"]["vertices"] > 100  # Suzanne has lots of verts

    def test_positioned_cube(self, blend_file):
        from blender_cli.core.primitives import add_cube
        result = add_cube(blend_file, "OffsetCube", size=1, x=5, y=10, z=15)
        assert result["status"] == "ok"
        loc = result["object"]["location"]
        assert abs(loc[0] - 5) < 0.01
        assert abs(loc[1] - 10) < 0.01
        assert abs(loc[2] - 15) < 0.01


# ============================================================
# Boolean Tests
# ============================================================

class TestBoolean:
    def test_union(self, blend_file):
        from blender_cli.core.primitives import add_cube
        from blender_cli.core.boolean import union
        add_cube(blend_file, "BoxA", size=2)
        add_cube(blend_file, "BoxB", size=2, x=1)
        result = union(blend_file, "Fused", "BoxA", "BoxB")
        assert result["status"] == "ok"
        assert result["object"]["name"] == "Fused"

    def test_difference(self, blend_file):
        from blender_cli.core.primitives import add_cube, add_sphere
        from blender_cli.core.boolean import difference
        add_cube(blend_file, "Base", size=3)
        add_sphere(blend_file, "Cutter", radius=1.2)
        result = difference(blend_file, "Result", "Base", "Cutter")
        assert result["status"] == "ok"

    def test_intersect(self, blend_file):
        from blender_cli.core.primitives import add_cube
        from blender_cli.core.boolean import intersect
        add_cube(blend_file, "A", size=2)
        add_cube(blend_file, "B", size=2, x=1)
        result = intersect(blend_file, "Common", "A", "B")
        assert result["status"] == "ok"


# ============================================================
# Transform Tests
# ============================================================

class TestTransform:
    def test_move_relative(self, blend_with_cube):
        from blender_cli.core.transform import move
        result = move(blend_with_cube, "TestCube", dx=5, dy=3, dz=1)
        assert result["status"] == "ok"
        loc = result["object"]["location"]
        assert abs(loc[0] - 5) < 0.01

    def test_move_absolute(self, blend_with_cube):
        from blender_cli.core.transform import move
        result = move(blend_with_cube, "TestCube", dx=10, dy=20, dz=30,
                      absolute=True)
        assert result["status"] == "ok"
        loc = result["object"]["location"]
        assert abs(loc[0] - 10) < 0.01

    def test_rotate(self, blend_with_cube):
        from blender_cli.core.transform import rotate
        result = rotate(blend_with_cube, "TestCube", rz=45)
        assert result["status"] == "ok"

    def test_scale(self, blend_with_cube):
        from blender_cli.core.transform import scale
        result = scale(blend_with_cube, "TestCube", sx=2, sy=2, sz=2)
        assert result["status"] == "ok"
        s = result["object"]["scale"]
        assert abs(s[0] - 2) < 0.01

    def test_copy(self, blend_with_cube):
        from blender_cli.core.transform import copy
        result = copy(blend_with_cube, "CubeCopy", "TestCube")
        assert result["status"] == "ok"
        assert result["object"]["name"] == "CubeCopy"


# ============================================================
# Modifier Tests
# ============================================================

class TestModifier:
    def test_add_subdivision(self, blend_with_cube):
        from blender_cli.core.modifier import add_subdivision
        result = add_subdivision(blend_with_cube, "TestCube", levels=2)
        assert result["status"] == "ok"
        assert result["object"]["modifier_count"] >= 1

    def test_add_bevel(self, blend_with_cube):
        from blender_cli.core.modifier import add_bevel
        result = add_bevel(blend_with_cube, "TestCube", width=0.1, segments=2)
        assert result["status"] == "ok"

    def test_add_array(self, blend_with_cube):
        from blender_cli.core.modifier import add_array
        result = add_array(blend_with_cube, "TestCube", count=3)
        assert result["status"] == "ok"

    def test_apply_modifier(self, blend_with_cube):
        from blender_cli.core.modifier import add_subdivision, apply_modifier
        add_subdivision(blend_with_cube, "TestCube", levels=1, name="TestSubdiv")
        result = apply_modifier(blend_with_cube, "TestCube", "TestSubdiv")
        assert result["status"] == "ok"
        # After subdivision, should have more faces than original 6
        assert result["object"]["faces"] > 6

    def test_remove_modifier(self, blend_with_cube):
        from blender_cli.core.modifier import add_bevel, remove_modifier
        add_bevel(blend_with_cube, "TestCube", name="TestBevel")
        result = remove_modifier(blend_with_cube, "TestCube", "TestBevel")
        assert result["status"] == "ok"
        assert result["object"]["modifier_count"] == 0


# ============================================================
# Material Tests
# ============================================================

class TestMaterial:
    def test_assign_material(self, blend_with_cube):
        from blender_cli.core.material import assign_material
        result = assign_material(blend_with_cube, "TestCube",
                                 color=(1, 0, 0, 1), metallic=0.8)
        assert result["status"] == "ok"
        assert result["material"]["color"] == [1, 0, 0, 1]

    def test_list_materials(self, blend_with_cube):
        from blender_cli.core.material import assign_material, list_materials
        assign_material(blend_with_cube, "TestCube", material_name="Red",
                        color=(1, 0, 0, 1))
        result = list_materials(blend_with_cube)
        assert result["status"] == "ok"
        assert result["count"] >= 1

    def test_remove_material(self, blend_with_cube):
        from blender_cli.core.material import assign_material, remove_material
        assign_material(blend_with_cube, "TestCube")
        result = remove_material(blend_with_cube, "TestCube")
        assert result["status"] == "ok"


# ============================================================
# Export Tests
# ============================================================

class TestExport:
    def test_export_stl(self, blend_with_cube, tmp_path):
        from blender_cli.core.export import export_object
        output = str(tmp_path / "test.stl")
        result = export_object(blend_with_cube, output)
        assert result["status"] == "ok"
        assert os.path.isfile(output)
        assert result["file_size_bytes"] > 0

    def test_export_obj(self, blend_with_cube, tmp_path):
        from blender_cli.core.export import export_object
        output = str(tmp_path / "test.obj")
        result = export_object(blend_with_cube, output)
        assert result["status"] == "ok"
        assert os.path.isfile(output)

    def test_export_glb(self, blend_with_cube, tmp_path):
        from blender_cli.core.export import export_object
        output = str(tmp_path / "test.glb")
        result = export_object(blend_with_cube, output)
        assert result["status"] == "ok"
        assert os.path.isfile(output)

    def test_export_specific_objects(self, blend_with_cube, tmp_path):
        from blender_cli.core.export import export_object
        output = str(tmp_path / "specific.stl")
        result = export_object(blend_with_cube, output, object_names=["TestCube"])
        assert result["status"] == "ok"


# ============================================================
# Import Tests
# ============================================================

class TestImport:
    def test_import_stl(self, blend_with_cube, tmp_path):
        from blender_cli.core.export import export_object, import_file
        # Export first
        stl_path = str(tmp_path / "export.stl")
        export_object(blend_with_cube, stl_path)

        # Import into a new file
        from blender_cli.core.project import new_document
        new_file = str(tmp_path / "imported.blend")
        new_document(new_file)
        result = import_file(new_file, stl_path)
        assert result["status"] == "ok"
        assert len(result["new_objects"]) > 0


# ============================================================
# Measure Tests
# ============================================================

class TestMeasure:
    def test_measure_object(self, blend_with_cube):
        from blender_cli.core.measure import measure_object
        result = measure_object(blend_with_cube, "TestCube")
        assert result["status"] == "ok"
        m = result["measurements"]
        assert m["volume"] > 0
        assert m["surface_area"] > 0
        assert m["topology"]["vertices"] == 8
        assert m["topology"]["faces"] == 6

    def test_distance_between(self, blend_file):
        from blender_cli.core.primitives import add_cube
        from blender_cli.core.measure import distance_between
        add_cube(blend_file, "A", size=1, x=0)
        add_cube(blend_file, "B", size=1, x=10)
        result = distance_between(blend_file, "A", "B")
        assert result["status"] == "ok"
        assert result["distance"] > 5

    def test_bounding_box_object(self, blend_with_cube):
        from blender_cli.core.measure import bounding_box
        result = bounding_box(blend_with_cube, object_name="TestCube")
        assert result["status"] == "ok"
        assert "bounds" in result

    def test_bounding_box_scene(self, blend_with_cube):
        from blender_cli.core.measure import bounding_box
        result = bounding_box(blend_with_cube)
        assert result["status"] == "ok"
        assert result["scope"] == "scene"


# ============================================================
# Inspect Tests
# ============================================================

class TestInspect:
    def test_inspect_object(self, blend_with_cube):
        from blender_cli.core.inspect import inspect_object
        result = inspect_object(blend_with_cube, "TestCube")
        assert result["status"] == "ok"
        obj = result["object"]
        assert obj["name"] == "TestCube"
        assert obj["type"] == "MESH"
        assert "mesh" in obj
        assert obj["mesh"]["vertices"] == 8

    def test_list_vertices(self, blend_with_cube):
        from blender_cli.core.inspect import list_vertices
        result = list_vertices(blend_with_cube, "TestCube")
        assert result["status"] == "ok"
        assert result["total"] == 8
        assert len(result["vertices"]) == 8

    def test_list_faces(self, blend_with_cube):
        from blender_cli.core.inspect import list_faces
        result = list_faces(blend_with_cube, "TestCube")
        assert result["status"] == "ok"
        assert result["total"] == 6


# ============================================================
# Workflow Tests (realistic scenarios)
# ============================================================

class TestWorkflows:
    def test_create_and_export_workflow(self, tmp_path):
        """Full workflow: create doc, add shapes, boolean, export."""
        from blender_cli.core.project import new_document
        from blender_cli.core.primitives import add_cube, add_cylinder
        from blender_cli.core.boolean import difference
        from blender_cli.core.export import export_object

        filepath = str(tmp_path / "workflow.blend")
        new_document(filepath)
        add_cube(filepath, "Body", size=4)
        add_cylinder(filepath, "Hole", radius=0.5, depth=6)
        difference(filepath, "Result", "Body", "Hole")
        stl = str(tmp_path / "result.stl")
        result = export_object(filepath, stl, object_names=["Result"])
        assert result["status"] == "ok"
        assert os.path.isfile(stl)

    def test_modifier_workflow(self, tmp_path):
        """Workflow: create, add modifiers, apply, export."""
        from blender_cli.core.project import new_document
        from blender_cli.core.primitives import add_cube
        from blender_cli.core.modifier import add_bevel, apply_modifier
        from blender_cli.core.export import export_object

        filepath = str(tmp_path / "modifiers.blend")
        new_document(filepath)
        add_cube(filepath, "Box", size=2)
        add_bevel(filepath, "Box", width=0.2, segments=2, name="Bevel")
        apply_modifier(filepath, "Box", "Bevel")
        stl = str(tmp_path / "beveled.stl")
        result = export_object(filepath, stl)
        assert result["status"] == "ok"
        assert os.path.isfile(stl)


# ============================================================
# CLI Subprocess Tests
# ============================================================

class TestCLISubprocess:
    @staticmethod
    def _resolve_cli(name="blender-cli"):
        """Resolve CLI command path."""
        if os.environ.get("BLENDER_CLI_FORCE_INSTALLED"):
            return shutil.which(name) or name
        # Use uv run for development
        return None

    def _run_cli(self, *args):
        """Run CLI command and return parsed output."""
        cli_path = self._resolve_cli()
        if cli_path:
            cmd = [cli_path] + list(args)
        else:
            cmd = ["uv", "run", "blender-cli"] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True,
                                cwd=os.path.dirname(os.path.dirname(
                                    os.path.dirname(os.path.abspath(__file__)))))
        return result

    def test_version_command(self):
        result = self._run_cli("--version")
        assert result.returncode == 0
        assert "blender-cli" in result.stdout

    def test_json_session_version(self):
        result = self._run_cli("--json", "session", "version")
        assert result.returncode == 0
        data = json.loads(result.stdout.strip())
        assert data["status"] == "ok"

    def test_export_formats(self):
        result = self._run_cli("--json", "export", "formats")
        assert result.returncode == 0
        data = json.loads(result.stdout.strip())
        assert data["status"] == "ok"
        assert len(data["formats"]) > 0
