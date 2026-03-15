"""Primitive mesh creation for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def _obj_result_code(filepath):
    """Generate code to output object info after creation."""
    return f"""
obj = bpy.context.active_object
mesh = obj.data
dims = obj.dimensions
_output({{
    "status": "ok",
    "object": {{
        "name": obj.name,
        "type": obj.type,
        "vertices": len(mesh.vertices),
        "edges": len(mesh.edges),
        "faces": len(mesh.polygons),
        "dimensions": {{
            "x": round(dims.x, 6),
            "y": round(dims.y, 6),
            "z": round(dims.z, 6),
        }},
        "location": [round(obj.location.x, 6), round(obj.location.y, 6), round(obj.location.z, 6)],
    }},
    "filepath": {repr(filepath)},
}})
"""


def _add_primitive(filepath, create_code, name=None, blender_path=None):
    """Common pattern: open doc, add primitive, rename, save, return info."""
    filepath = os.path.abspath(filepath)

    rename_code = ""
    if name:
        rename_code = f"bpy.context.active_object.name = {repr(name)}"

    code = f"""
{create_code}
{rename_code}
bpy.ops.wm.save_as_mainfile(filepath={repr(filepath)})
{_obj_result_code(filepath)}
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def add_cube(filepath, name, size=2, x=0, y=0, z=0, blender_path=None):
    """Add a cube primitive.

    Args:
        filepath: Path to .blend file.
        name: Object name.
        size: Cube size (edge length).
        x, y, z: Position.
    """
    create = f"bpy.ops.mesh.primitive_cube_add(size={size}, location=({x}, {y}, {z}))"
    return _add_primitive(filepath, create, name, blender_path)


def add_sphere(filepath, name, radius=1, segments=32, ring_count=16,
               x=0, y=0, z=0, blender_path=None):
    """Add a UV sphere primitive."""
    create = (
        f"bpy.ops.mesh.primitive_uv_sphere_add("
        f"radius={radius}, segments={segments}, ring_count={ring_count}, "
        f"location=({x}, {y}, {z}))"
    )
    return _add_primitive(filepath, create, name, blender_path)


def add_ico_sphere(filepath, name, radius=1, subdivisions=2,
                   x=0, y=0, z=0, blender_path=None):
    """Add an icosphere primitive."""
    create = (
        f"bpy.ops.mesh.primitive_ico_sphere_add("
        f"radius={radius}, subdivisions={subdivisions}, "
        f"location=({x}, {y}, {z}))"
    )
    return _add_primitive(filepath, create, name, blender_path)


def add_cylinder(filepath, name, radius=1, depth=2, vertices=32,
                 x=0, y=0, z=0, blender_path=None):
    """Add a cylinder primitive."""
    create = (
        f"bpy.ops.mesh.primitive_cylinder_add("
        f"radius={radius}, depth={depth}, vertices={vertices}, "
        f"location=({x}, {y}, {z}))"
    )
    return _add_primitive(filepath, create, name, blender_path)


def add_cone(filepath, name, radius1=1, radius2=0, depth=2, vertices=32,
             x=0, y=0, z=0, blender_path=None):
    """Add a cone primitive."""
    create = (
        f"bpy.ops.mesh.primitive_cone_add("
        f"radius1={radius1}, radius2={radius2}, depth={depth}, vertices={vertices}, "
        f"location=({x}, {y}, {z}))"
    )
    return _add_primitive(filepath, create, name, blender_path)


def add_torus(filepath, name, major_radius=1, minor_radius=0.25,
              major_segments=48, minor_segments=12,
              x=0, y=0, z=0, blender_path=None):
    """Add a torus primitive."""
    create = (
        f"bpy.ops.mesh.primitive_torus_add("
        f"major_radius={major_radius}, minor_radius={minor_radius}, "
        f"major_segments={major_segments}, minor_segments={minor_segments}, "
        f"location=({x}, {y}, {z}))"
    )
    return _add_primitive(filepath, create, name, blender_path)


def add_plane(filepath, name, size=2, x=0, y=0, z=0, blender_path=None):
    """Add a plane primitive."""
    create = f"bpy.ops.mesh.primitive_plane_add(size={size}, location=({x}, {y}, {z}))"
    return _add_primitive(filepath, create, name, blender_path)



def add_monkey(filepath, name, size=2, x=0, y=0, z=0, blender_path=None):
    """Add a Suzanne (monkey head) primitive."""
    create = f"bpy.ops.mesh.primitive_monkey_add(size={size}, location=({x}, {y}, {z}))"
    return _add_primitive(filepath, create, name, blender_path)
