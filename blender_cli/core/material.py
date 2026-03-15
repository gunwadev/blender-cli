"""Material operations for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def assign_material(filepath, object_name, material_name=None,
                    color=None, metallic=0.0, roughness=0.5,
                    blender_path=None):
    """Create and assign a material to an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        material_name: Name for the material (default: <object>_Material).
        color: RGBA tuple (0-1 range), e.g. (1, 0, 0, 1) for red.
        metallic: Metallic value (0-1).
        roughness: Roughness value (0-1).
    """
    filepath = os.path.abspath(filepath)
    mat_name = material_name or f"{object_name}_Material"
    color = color or (0.8, 0.8, 0.8, 1.0)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    mat = bpy.data.materials.new(name={repr(mat_name)})
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = {repr(color)}
        bsdf.inputs['Metallic'].default_value = {metallic}
        bsdf.inputs['Roughness'].default_value = {roughness}

    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    _output({{
        "status": "ok",
        "material": {{
            "name": mat.name,
            "color": list({repr(color)}),
            "metallic": {metallic},
            "roughness": {roughness},
        }},
        "object": {repr(object_name)},
        "filepath": {repr(filepath)},
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def list_materials(filepath, blender_path=None):
    """List all materials in a document.

    Args:
        filepath: Path to .blend file.

    Returns:
        Dict with material list.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
materials = []
for mat in bpy.data.materials:
    info = {{"name": mat.name, "use_nodes": mat.use_nodes}}
    if mat.use_nodes:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            color = bsdf.inputs['Base Color'].default_value
            info["color"] = [round(color[0], 4), round(color[1], 4),
                             round(color[2], 4), round(color[3], 4)]
            info["metallic"] = round(bsdf.inputs['Metallic'].default_value, 4)
            info["roughness"] = round(bsdf.inputs['Roughness'].default_value, 4)
    materials.append(info)
_output({{"status": "ok", "materials": materials, "count": len(materials)}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def remove_material(filepath, object_name, blender_path=None):
    """Remove all materials from an object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    obj.data.materials.clear()
    bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
    _output({{"status": "ok", "object": {repr(object_name)}, "materials_removed": True}})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
