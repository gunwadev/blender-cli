"""Transform operations for Blender CLI harness."""

import os
import math

from blender_cli.utils.runner import run_script


def _transform_result_code(filepath, obj_name):
    """Generate code to output transform result."""
    return f"""
obj = bpy.data.objects.get({repr(obj_name)})
dims = obj.dimensions
_output({{
    "status": "ok",
    "object": {{
        "name": obj.name,
        "type": obj.type,
        "location": [round(obj.location.x, 6), round(obj.location.y, 6), round(obj.location.z, 6)],
        "rotation_euler": [round(r, 6) for r in obj.rotation_euler],
        "scale": [round(s, 6) for s in obj.scale],
        "dimensions": {{
            "x": round(dims.x, 6),
            "y": round(dims.y, 6),
            "z": round(dims.z, 6),
        }},
    }},
    "filepath": {repr(filepath)},
}})
"""


def move(filepath, object_name, dx=0, dy=0, dz=0, absolute=False, blender_path=None):
    """Move an object by a delta or to an absolute position.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        dx, dy, dz: Translation values.
        absolute: If True, set position absolutely instead of delta.
    """
    filepath = os.path.abspath(filepath)

    if absolute:
        move_code = f"obj.location = ({dx}, {dy}, {dz})"
    else:
        move_code = (
            f"obj.location.x += {dx}\n"
            f"    obj.location.y += {dy}\n"
            f"    obj.location.z += {dz}"
        )

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    {move_code}
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_transform_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def rotate(filepath, object_name, rx=0, ry=0, rz=0, degrees=True, blender_path=None):
    """Rotate an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        rx, ry, rz: Rotation values.
        degrees: If True, interpret values as degrees (converted to radians).
    """
    filepath = os.path.abspath(filepath)

    if degrees:
        rx_rad = math.radians(rx)
        ry_rad = math.radians(ry)
        rz_rad = math.radians(rz)
    else:
        rx_rad = rx
        ry_rad = ry
        rz_rad = rz

    code = f"""
import math
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    obj.rotation_euler.x += {rx_rad}
    obj.rotation_euler.y += {ry_rad}
    obj.rotation_euler.z += {rz_rad}
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_transform_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def scale(filepath, object_name, sx=1, sy=1, sz=1, blender_path=None):
    """Scale an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        sx, sy, sz: Scale factors.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    obj.scale = ({sx}, {sy}, {sz})
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_transform_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def apply_transforms(filepath, object_name, location=True, rotation=True,
                     scale=True, blender_path=None):
    """Apply transforms to an object (freeze transforms).

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        location, rotation, scale: Which transforms to apply.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(
        location={location}, rotation={rotation}, scale={scale}
    )
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_transform_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def copy(filepath, name, source_name, blender_path=None):
    """Copy an object within the same document.

    Args:
        filepath: Path to .blend file.
        name: Name for the copy.
        source_name: Name of the source object.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
source = bpy.data.objects.get({repr(source_name)})
if source is None:
    _output({{"status": "error", "error": "Source object not found: " + {repr(source_name)}}})
else:
    new_obj = source.copy()
    new_obj.data = source.data.copy()
    new_obj.name = {repr(name)}
    bpy.context.collection.objects.link(new_obj)
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})

    dims = new_obj.dimensions
    _output({{
        "status": "ok",
        "object": {{
            "name": new_obj.name,
            "type": new_obj.type,
            "location": [round(new_obj.location.x, 6), round(new_obj.location.y, 6), round(new_obj.location.z, 6)],
            "dimensions": {{
                "x": round(dims.x, 6),
                "y": round(dims.y, 6),
                "z": round(dims.z, 6),
            }},
        }},
        "filepath": {repr(filepath)},
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
