"""Export/import operations for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


SUPPORTED_FORMATS = {
    "stl": {"extensions": [".stl"], "description": "3D printing (stereolithography)"},
    "obj": {"extensions": [".obj"], "description": "Wavefront OBJ"},
    "fbx": {"extensions": [".fbx"], "description": "Autodesk FBX"},
    "gltf": {"extensions": [".gltf", ".glb"], "description": "glTF 2.0"},
    "ply": {"extensions": [".ply"], "description": "Stanford PLY"},
    "blend": {"extensions": [".blend"], "description": "Blender native"},
}


def export_object(filepath, output_path, object_names=None, blender_path=None):
    """Export objects from a Blender document to a file format.

    Args:
        filepath: Path to .blend source document.
        output_path: Path for the exported file.
        object_names: List of object names to export (None = all mesh objects).

    Returns:
        Dict with export result.
    """
    filepath = os.path.abspath(filepath)
    output_path = os.path.abspath(output_path)
    ext = os.path.splitext(output_path)[1].lower()

    # Build selection code
    if object_names:
        select_code = f"""
import os as _os
_os.makedirs(_os.path.dirname({repr(output_path)}), exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for n in {repr(object_names)}:
    obj = bpy.data.objects.get(n)
    if obj is None:
        _output({{"status": "error", "error": "Object not found: " + repr(n)}})
        raise SystemExit(1)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
use_selection = True
"""
    else:
        select_code = f"""
import os as _os
_os.makedirs(_os.path.dirname({repr(output_path)}), exist_ok=True)
# Select all mesh objects
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
use_selection = True
"""

    # Build export code based on format
    if ext == ".stl":
        export_code = f"""
bpy.ops.wm.stl_export(
    filepath={repr(output_path)},
    export_selected_objects=use_selection,
)
"""
    elif ext == ".obj":
        export_code = f"""
bpy.ops.wm.obj_export(
    filepath={repr(output_path)},
    export_selected_objects=use_selection,
)
"""
    elif ext == ".fbx":
        export_code = f"""
bpy.ops.export_scene.fbx(
    filepath={repr(output_path)},
    use_selection=use_selection,
)
"""
    elif ext in (".gltf", ".glb"):
        export_format = "GLB" if ext == ".glb" else "GLTF_SEPARATE"
        export_code = f"""
bpy.ops.export_scene.gltf(
    filepath={repr(output_path)},
    use_selection=use_selection,
    export_format={repr(export_format)},
)
"""
    elif ext == ".ply":
        export_code = f"""
bpy.ops.wm.ply_export(
    filepath={repr(output_path)},
    export_selected_objects=use_selection,
)
"""
    else:
        export_code = f"""
_output({{"status": "error", "error": "Unsupported export format: {ext}"}})
raise SystemExit(1)
"""

    code = f"""
{select_code}
{export_code}
import os as _os
size = _os.path.getsize({repr(output_path)})
_output({{
    "status": "ok",
    "output": {repr(output_path)},
    "format": {repr(ext.lstrip('.'))},
    "file_size_bytes": size,
}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def list_formats(blender_path=None):
    """List supported export formats.

    Returns:
        Dict with format information.
    """
    return {
        "status": "ok",
        "formats": [
            {"name": name, "extensions": info["extensions"],
             "description": info["description"]}
            for name, info in SUPPORTED_FORMATS.items()
        ],
    }


def import_file(filepath, input_path, blender_path=None):
    """Import a file into a Blender document.

    Args:
        filepath: Path to .blend document to import into.
        input_path: Path to the file to import.

    Returns:
        Dict with import result.
    """
    filepath = os.path.abspath(filepath)
    input_path = os.path.abspath(input_path)
    ext = os.path.splitext(input_path)[1].lower()

    if ext == ".stl":
        import_code = f"bpy.ops.wm.stl_import(filepath={repr(input_path)})"
    elif ext == ".obj":
        import_code = f"bpy.ops.wm.obj_import(filepath={repr(input_path)})"
    elif ext == ".fbx":
        import_code = f"bpy.ops.import_scene.fbx(filepath={repr(input_path)})"
    elif ext in (".gltf", ".glb"):
        import_code = f"bpy.ops.import_scene.gltf(filepath={repr(input_path)})"
    elif ext == ".ply":
        import_code = f"bpy.ops.wm.ply_import(filepath={repr(input_path)})"
    else:
        return {"status": "error", "error": f"Unsupported import format: {ext}"}

    code = f"""
before = set(obj.name for obj in bpy.data.objects)
{import_code}
after = set(obj.name for obj in bpy.data.objects)
new_objects = list(after - before)

bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})

_output({{
    "status": "ok",
    "imported_from": {repr(input_path)},
    "new_objects": new_objects,
    "total_objects": len(bpy.data.objects),
    "filepath": {repr(filepath)},
}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
