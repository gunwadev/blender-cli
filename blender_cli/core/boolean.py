"""Boolean operations for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def _boolean_op(filepath, operation, name, base_name, tool_name, blender_path=None):
    """Execute a boolean operation on two objects.

    Args:
        filepath: Path to .blend file.
        operation: Boolean operation type ('UNION', 'DIFFERENCE', 'INTERSECT').
        name: Name for the result object.
        base_name: Name of the base object.
        tool_name: Name of the tool object.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
base = bpy.data.objects.get({repr(base_name)})
tool = bpy.data.objects.get({repr(tool_name)})
if base is None:
    _output({{"status": "error", "error": "Base object not found: " + {repr(base_name)}}})
elif tool is None:
    _output({{"status": "error", "error": "Tool object not found: " + {repr(tool_name)}}})
else:
    # Select and set active
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = base
    base.select_set(True)

    # Add boolean modifier
    mod = base.modifiers.new(name="Boolean", type='BOOLEAN')
    mod.operation = {repr(operation)}
    mod.object = tool

    # Apply modifier
    bpy.ops.object.modifier_apply(modifier=mod.name)

    # Remove tool object
    bpy.data.objects.remove(tool, do_unlink=True)

    # Rename result
    base.name = {repr(name)}

    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})

    mesh = base.data
    dims = base.dimensions
    _output({{
        "status": "ok",
        "object": {{
            "name": base.name,
            "type": base.type,
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "faces": len(mesh.polygons),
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


def union(filepath, name, base_name, tool_name, blender_path=None):
    """Union/fuse two objects."""
    return _boolean_op(filepath, "UNION", name, base_name, tool_name, blender_path)


def difference(filepath, name, base_name, tool_name, blender_path=None):
    """Subtract tool from base."""
    return _boolean_op(filepath, "DIFFERENCE", name, base_name, tool_name, blender_path)


def intersect(filepath, name, base_name, tool_name, blender_path=None):
    """Intersection of two objects."""
    return _boolean_op(filepath, "INTERSECT", name, base_name, tool_name, blender_path)
