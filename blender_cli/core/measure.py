"""Measurement operations for Blender CLI harness."""

import os

from blender_cli.utils.runner import run_script


def measure_object(filepath, object_name, blender_path=None):
    """Measure an object's geometric properties.

    Args:
        filepath: Path to .blend file.
        object_name: Name of the object.

    Returns:
        Dict with measurements (dimensions, vertex/face counts, bounds).
    """
    filepath = os.path.abspath(filepath)

    code = f"""
import mathutils

obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
elif obj.type != 'MESH':
    _output({{"status": "error", "error": "Object is not a mesh: " + {repr(object_name)}}})
else:
    mesh = obj.data
    dims = obj.dimensions

    # Calculate volume using bmesh
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(obj.matrix_world)
    volume = bm.calc_volume()

    # Calculate surface area
    area = sum(f.calc_area() for f in bm.faces)

    # Calculate center of mass (centroid)
    if len(bm.verts) > 0:
        center = mathutils.Vector((0, 0, 0))
        for v in bm.verts:
            center += v.co
        center /= len(bm.verts)
    else:
        center = mathutils.Vector((0, 0, 0))

    bm.free()

    # Bounding box in world space
    bbox_corners = [obj.matrix_world @ mathutils.Vector(corner)
                    for corner in obj.bound_box]
    xs = [c.x for c in bbox_corners]
    ys = [c.y for c in bbox_corners]
    zs = [c.z for c in bbox_corners]

    measurements = {{
        "volume": round(abs(volume), 6),
        "surface_area": round(area, 6),
        "dimensions": {{
            "x": round(dims.x, 6),
            "y": round(dims.y, 6),
            "z": round(dims.z, 6),
        }},
        "bounds": {{
            "xmin": round(min(xs), 6), "xmax": round(max(xs), 6),
            "ymin": round(min(ys), 6), "ymax": round(max(ys), 6),
            "zmin": round(min(zs), 6), "zmax": round(max(zs), 6),
        }},
        "center_of_mass": {{
            "x": round(center.x, 6),
            "y": round(center.y, 6),
            "z": round(center.z, 6),
        }},
        "topology": {{
            "vertices": len(mesh.vertices),
            "edges": len(mesh.edges),
            "faces": len(mesh.polygons),
        }},
    }}

    _output({{
        "status": "ok",
        "object": {repr(object_name)},
        "measurements": measurements,
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def distance_between(filepath, object1, object2, blender_path=None):
    """Measure distance between two objects (center to center).

    Args:
        filepath: Path to .blend file.
        object1: Name of first object.
        object2: Name of second object.

    Returns:
        Dict with distance measurement.
    """
    filepath = os.path.abspath(filepath)

    code = f"""
import mathutils

obj1 = bpy.data.objects.get({repr(object1)})
obj2 = bpy.data.objects.get({repr(object2)})
if obj1 is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object1)}}})
elif obj2 is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object2)}}})
else:
    loc1 = obj1.matrix_world.translation
    loc2 = obj2.matrix_world.translation
    dist = (loc1 - loc2).length

    _output({{
        "status": "ok",
        "object1": {repr(object1)},
        "object2": {repr(object2)},
        "distance": round(dist, 6),
        "point1": {{"x": round(loc1.x, 6), "y": round(loc1.y, 6), "z": round(loc1.z, 6)}},
        "point2": {{"x": round(loc2.x, 6), "y": round(loc2.y, 6), "z": round(loc2.z, 6)}},
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)


def bounding_box(filepath, object_name=None, blender_path=None):
    """Get bounding box for an object or the entire scene.

    Args:
        filepath: Path to .blend file.
        object_name: Optional object name (None = entire scene).

    Returns:
        Dict with bounding box info.
    """
    filepath = os.path.abspath(filepath)

    if object_name:
        code = f"""
import mathutils

obj = bpy.data.objects.get({repr(object_name)})
if obj is None:
    _output({{"status": "error", "error": "Object not found: " + {repr(object_name)}}})
else:
    bbox_corners = [obj.matrix_world @ mathutils.Vector(corner)
                    for corner in obj.bound_box]
    xs = [c.x for c in bbox_corners]
    ys = [c.y for c in bbox_corners]
    zs = [c.z for c in bbox_corners]

    import math
    diag = math.sqrt((max(xs)-min(xs))**2 + (max(ys)-min(ys))**2 + (max(zs)-min(zs))**2)
    _output({{
        "status": "ok",
        "scope": "object",
        "object": {repr(object_name)},
        "bounds": {{
            "xmin": round(min(xs), 6), "xmax": round(max(xs), 6),
            "ymin": round(min(ys), 6), "ymax": round(max(ys), 6),
            "zmin": round(min(zs), 6), "zmax": round(max(zs), 6),
            "diagonal": round(diag, 6),
        }},
        "dimensions": {{
            "x": round(max(xs) - min(xs), 6),
            "y": round(max(ys) - min(ys), 6),
            "z": round(max(zs) - min(zs), 6),
        }},
    }})
"""
    else:
        code = f"""
import mathutils
import math

xmin = ymin = zmin = float('inf')
xmax = ymax = zmax = float('-inf')
count = 0
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        bbox_corners = [obj.matrix_world @ mathutils.Vector(corner)
                        for corner in obj.bound_box]
        for c in bbox_corners:
            xmin = min(xmin, c.x)
            ymin = min(ymin, c.y)
            zmin = min(zmin, c.z)
            xmax = max(xmax, c.x)
            ymax = max(ymax, c.y)
            zmax = max(zmax, c.z)
        count += 1

if count == 0:
    _output({{"status": "error", "error": "No mesh objects in scene"}})
else:
    diag = math.sqrt((xmax-xmin)**2 + (ymax-ymin)**2 + (zmax-zmin)**2)
    _output({{
        "status": "ok",
        "scope": "scene",
        "mesh_count": count,
        "bounds": {{
            "xmin": round(xmin, 6), "xmax": round(xmax, 6),
            "ymin": round(ymin, 6), "ymax": round(ymax, 6),
            "zmin": round(zmin, 6), "zmax": round(zmax, 6),
            "diagonal": round(diag, 6),
        }},
        "dimensions": {{
            "x": round(xmax - xmin, 6),
            "y": round(ymax - ymin, 6),
            "z": round(zmax - zmin, 6),
        }},
    }})
"""
    return run_script(code, blender_path=blender_path, blend_file=filepath)
