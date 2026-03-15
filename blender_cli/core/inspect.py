"""Object inspection for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def inspect_object(filepath, object_name, blender_path=None):
    """Inspect a specific object's detailed properties.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.

    Returns:
        Dict with detailed object properties.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    props = {{
        "name": obj.name,
        "type": obj.type,
        "location": [round(obj.location.x, 6), round(obj.location.y, 6), round(obj.location.z, 6)],
        "rotation_euler": [round(r, 6) for r in obj.rotation_euler],
        "scale": [round(s, 6) for s in obj.scale],
        "dimensions": [round(d, 6) for d in obj.dimensions],
        "visible": obj.visible_get(),
        "parent": obj.parent.name if obj.parent else None,
    }}

    # Mesh-specific info
    if obj.type == 'MESH' and obj.data:
        mesh = obj.data
        props["mesh"] = {{
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "faces": len(mesh.polygons),
            "loops": len(mesh.loops),
            "has_uv": len(mesh.uv_layers) > 0,
            "has_vertex_colors": len(mesh.color_attributes) > 0,
        }}

    # Materials
    props["materials"] = [mat.name for mat in obj.data.materials if mat] if hasattr(obj.data, 'materials') else []

    # Modifiers
    props["modifiers"] = [{{
        "name": mod.name,
        "type": mod.type,
        "show_viewport": mod.show_viewport,
        "show_render": mod.show_render,
    }} for mod in obj.modifiers]

    # Constraints
    props["constraints"] = [{{
        "name": con.name,
        "type": con.type,
    }} for con in obj.constraints]

    # Collections
    props["collections"] = [col.name for col in obj.users_collection]

    _output({{
        "status": "ok",
        "object": props,
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def list_vertices(filepath, object_name, limit=100, blender_path=None):
    """List vertices of a mesh object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        limit: Maximum number of vertices to return.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
elif obj.type != 'MESH':
    _output({{"status": "error", "error": "Object is not a mesh: " + {repr(object_name)}}})
else:
    mesh = obj.data
    verts = []
    for i, v in enumerate(mesh.vertices):
        if i >= {limit}:
            break
        co = obj.matrix_world @ v.co
        verts.append({{
            "index": i,
            "co": [round(co.x, 6), round(co.y, 6), round(co.z, 6)],
        }})
    _output({{
        "status": "ok",
        "object": {repr(object_name)},
        "vertices": verts,
        "total": len(mesh.vertices),
        "shown": len(verts),
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def list_faces(filepath, object_name, limit=100, blender_path=None):
    """List faces of a mesh object.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.
        limit: Maximum number of faces to return.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
elif obj.type != 'MESH':
    _output({{"status": "error", "error": "Object is not a mesh: " + {repr(object_name)}}})
else:
    mesh = obj.data
    faces = []
    for i, f in enumerate(mesh.polygons):
        if i >= {limit}:
            break
        center = obj.matrix_world @ f.center
        normal = (obj.matrix_world.to_3x3() @ f.normal).normalized()
        faces.append({{
            "index": i,
            "vertices": list(f.vertices),
            "center": [round(center.x, 6), round(center.y, 6), round(center.z, 6)],
            "normal": [round(normal.x, 6), round(normal.y, 6), round(normal.z, 6)],
            "area": round(f.area, 6),
        }})
    _output({{
        "status": "ok",
        "object": {repr(object_name)},
        "faces": faces,
        "total": len(mesh.polygons),
        "shown": len(faces),
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
