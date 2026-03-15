"""Modifier operations for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def _modifier_result_code(filepath, obj_name):
    """Generate code to output modifier result."""
    return f"""
obj = bpy.data.objects.get({repr(obj_name)})
mods = [{{
    "name": m.name,
    "type": m.type,
}} for m in obj.modifiers]
_output({{
    "status": "ok",
    "object": {{
        "name": obj.name,
        "modifiers": mods,
        "modifier_count": len(mods),
    }},
    "filepath": {repr(filepath)},
}})
"""


def add_modifier(filepath, object_name, modifier_type, name=None,
                 blender_path=None, **kwargs):
    """Add a modifier to an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        modifier_type: Modifier type (e.g., 'ARRAY', 'MIRROR', 'SUBSURF', 'SOLIDIFY', 'BEVEL').
        name: Optional modifier name.
        **kwargs: Modifier-specific properties.
    """
    filepath = os.path.abspath(filepath)
    mod_name = name or modifier_type.title()

    # Build property assignment code
    prop_lines = []
    for key, value in kwargs.items():
        prop_lines.append(f"    mod.{key} = {repr(value)}")
    prop_code = "\n".join(prop_lines)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    mod = obj.modifiers.new(name={repr(mod_name)}, type={repr(modifier_type)})
{prop_code}
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_modifier_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def apply_modifier(filepath, object_name, modifier_name, blender_path=None):
    """Apply (bake) a modifier on an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        modifier_name: Name of the modifier to apply.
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

    mod = obj.modifiers.get({repr(modifier_name)})
    if mod is None:
        _output({{"status": "error", "error": "Modifier not found: " + {repr(modifier_name)}}})
    else:
        bpy.ops.object.modifier_apply(modifier={repr(modifier_name)})
        bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
        mesh = obj.data
        _output({{
            "status": "ok",
            "object": {{
                "name": obj.name,
                "vertices": len(mesh.vertices),
                "edges": len(mesh.edges),
                "faces": len(mesh.polygons),
            }},
            "filepath": {repr(filepath)},
        }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def remove_modifier(filepath, object_name, modifier_name, blender_path=None):
    """Remove a modifier from an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        modifier_name: Name of the modifier to remove.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    mod = obj.modifiers.get({repr(modifier_name)})
    if mod is None:
        _output({{"status": "error", "error": "Modifier not found: " + {repr(modifier_name)}}})
    else:
        obj.modifiers.remove(mod)
        bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
        {_modifier_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def add_subdivision(filepath, object_name, levels=2, render_levels=None,
                    name="Subdivision", blender_path=None):
    """Add subdivision surface modifier."""
    kwargs = {"levels": levels}
    if render_levels is not None:
        kwargs["render_levels"] = render_levels
    return add_modifier(filepath, object_name, "SUBSURF", name=name,
                        blender_path=blender_path, **kwargs)


def add_mirror(filepath, object_name, axis_x=True, axis_y=False, axis_z=False,
               name="Mirror", blender_path=None):
    """Add mirror modifier."""
    kwargs = {"use_axis": (axis_x, axis_y, axis_z)}
    return add_modifier(filepath, object_name, "MIRROR", name=name,
                        blender_path=blender_path, **kwargs)


def add_array(filepath, object_name, count=2, offset_x=1.0, offset_y=0.0,
              offset_z=0.0, name="Array", blender_path=None):
    """Add array modifier."""
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    mod = obj.modifiers.new(name={repr(name)}, type='ARRAY')
    mod.count = {count}
    mod.use_relative_offset = True
    mod.relative_offset_displace[0] = {offset_x}
    mod.relative_offset_displace[1] = {offset_y}
    mod.relative_offset_displace[2] = {offset_z}
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    {_modifier_result_code(filepath, object_name)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def add_solidify(filepath, object_name, thickness=0.1, offset=-1,
                 name="Solidify", blender_path=None):
    """Add solidify modifier."""
    return add_modifier(filepath, object_name, "SOLIDIFY", name=name,
                        blender_path=blender_path, thickness=thickness, offset=offset)


def add_bevel(filepath, object_name, width=0.1, segments=3,
              name="Bevel", blender_path=None):
    """Add bevel modifier."""
    return add_modifier(filepath, object_name, "BEVEL", name=name,
                        blender_path=blender_path, width=width, segments=segments)
