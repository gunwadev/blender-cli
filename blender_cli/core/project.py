"""Document/project management for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def new_document(filepath, blender_path=None):
    """Create a new Blender document and save it.

    Args:
        filepath: Path to save the .blend file.

    Returns:
        Dict with document info.
    """
    filepath = os.path.abspath(filepath)
    dirpath = os.path.dirname(filepath)

    code = f"""
import os
os.makedirs({repr(dirpath)}, exist_ok=True)

# Start with an empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Create a default scene with a collection
scene = bpy.context.scene

bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})

_output({{
    "status": "ok",
    "document": {{
        "filepath": {repr(filepath)},
        "scene": scene.name,
        "objects": 0,
    }}
}})
"""
    return run_script(code, blender_path=blender_path)


def open_document(filepath, blender_path=None):
    """Open an existing Blender document.

    Args:
        filepath: Path to .blend file.

    Returns:
        Dict with document info.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
objs = []
for obj in bpy.data.objects:
    objs.append({{
        "name": obj.name,
        "type": obj.type,
        "location": [obj.location.x, obj.location.y, obj.location.z],
    }})
_output({{
    "status": "ok",
    "document": {{
        "filepath": bpy.data.filepath,
        "scene": bpy.context.scene.name,
        "objects": len(objs),
        "object_list": objs,
    }}
}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def document_info(filepath, blender_path=None):
    """Get detailed info about a Blender document.

    Args:
        filepath: Path to .blend file.

    Returns:
        Dict with detailed document info.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
objs = []
for obj in bpy.data.objects:
    props = {{
        "type": obj.type,
        "location": [round(obj.location.x, 6), round(obj.location.y, 6), round(obj.location.z, 6)],
        "rotation": [round(r, 6) for r in obj.rotation_euler],
        "scale": [round(s, 6) for s in obj.scale],
        "visible": obj.visible_get(),
    }}
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        props["vertices"] = len(mesh.vertices)
        props["edges"] = len(mesh.edges)
        props["faces"] = len(mesh.polygons)
    if obj.active_material:
        props["material"] = obj.active_material.name
    objs.append({{
        "name": obj.name,
        "type": obj.type,
        "properties": props,
    }})

collections = []
for col in bpy.data.collections:
    collections.append({{
        "name": col.name,
        "objects": [o.name for o in col.objects],
    }})

_output({{
    "status": "ok",
    "document": {{
        "filepath": bpy.data.filepath,
        "scene": bpy.context.scene.name,
        "object_count": len(objs),
        "objects": objs,
        "collections": collections,
    }}
}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def save_document(filepath, save_as=None, blender_path=None):
    """Save a Blender document.

    Args:
        filepath: Path to the .blend file to open.
        save_as: Optional new path (save-as).

    Returns:
        Dict with save result.
    """
    filepath = os.path.abspath(filepath)
    target = os.path.abspath(save_as) if save_as else filepath

    code = f"""
import os
os.makedirs(os.path.dirname({repr(target)}), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath={repr(target)})
_output({{"status": "ok", "filepath": {repr(target)}}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def list_objects(filepath, type_filter=None, blender_path=None):
    """List objects in a Blender document.

    Args:
        filepath: Path to .blend file.
        type_filter: Optional type filter (e.g., "MESH", "LIGHT", "CAMERA").

    Returns:
        Dict with object list.
    """
    filepath = os.path.abspath(filepath)
    filter_code = ""
    if type_filter:
        filter_code = f"""
    if obj.type != {repr(type_filter)}:
        continue"""

    code = f"""
objs = []
for obj in bpy.data.objects:{filter_code}
    objs.append({{
        "name": obj.name,
        "type": obj.type,
        "location": [round(obj.location.x, 4), round(obj.location.y, 4), round(obj.location.z, 4)],
    }})
_output({{"status": "ok", "objects": objs, "count": len(objs)}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def delete_object(filepath, object_name, blender_path=None):
    """Delete an object from a Blender document.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object to delete.

    Returns:
        Dict with result.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    _output({{"status": "ok", "deleted": {repr(object_name)}, "filepath": {repr(filepath)}}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
