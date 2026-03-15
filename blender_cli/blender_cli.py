"""CLI entry point for Blender harness - Click-based CLI with REPL support."""

import cmd
import json
import shlex
import sys

import click

from blender_cli.utils.json_output import print_result
from blender_cli.utils.errors import BlenderCLIError


# Global state
_json_mode = False
_blender_path = None


def _get_opts():
    """Get current global options."""
    return {"json_mode": _json_mode, "blender_path": _blender_path}


def _output(data):
    """Print result using current output mode."""
    print_result(data, json_mode=_json_mode)


def _handle_error(e):
    """Handle an error and output it."""
    _output({"status": "error", "error": str(e), "type": type(e).__name__})
    if not _json_mode:
        sys.exit(1)


# ============================================================
# Main CLI Group
# ============================================================

@click.group()
@click.option("--json", "json_mode", is_flag=True, help="Output in JSON format.")
@click.option("--blender-path", envvar="BLENDER_CMD",
              help="Path to Blender executable.")
@click.version_option(package_name="blender-cli", prog_name="blender-cli")
def cli(json_mode, blender_path):
    """CLI harness for Blender - headless 3D modeling operations."""
    global _json_mode, _blender_path
    _json_mode = json_mode
    _blender_path = blender_path


# ============================================================
# Session Commands
# ============================================================

@cli.group()
def session():
    """Blender session management."""
    pass


@session.command()
def version():
    """Show Blender version."""
    from blender_cli.core.session import get_version
    try:
        result = get_version(blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@session.command()
def health():
    """Check Blender health status."""
    from blender_cli.core.session import check_health
    try:
        result = check_health(blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@session.command("addons")
def list_addons():
    """List available Blender addons."""
    from blender_cli.core.session import list_addons as _list_addons
    try:
        result = _list_addons(blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Document Commands
# ============================================================

@cli.group()
def document():
    """Document management (create, open, save, info)."""
    pass


@document.command()
@click.argument("filepath")
def new(filepath):
    """Create a new Blender document."""
    from blender_cli.core.project import new_document
    try:
        result = new_document(filepath, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@document.command()
@click.argument("filepath")
def info(filepath):
    """Show detailed document information."""
    from blender_cli.core.project import document_info
    try:
        result = document_info(filepath, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@document.command("save")
@click.argument("filepath")
@click.option("--as", "save_as", help="Save as a new file.")
def save_doc(filepath, save_as):
    """Save a document (optionally as a new file)."""
    from blender_cli.core.project import save_document
    try:
        result = save_document(filepath, save_as=save_as, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Object Commands
# ============================================================

@cli.group()
def object():
    """Object operations (list, info, delete)."""
    pass


@object.command("list")
@click.argument("filepath")
@click.option("--type", "type_filter", help="Filter by type (MESH, LIGHT, CAMERA, etc.).")
def list_objects(filepath, type_filter):
    """List objects in a document."""
    from blender_cli.core.project import list_objects as _list_objects
    try:
        result = _list_objects(filepath, type_filter=type_filter,
                               blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@object.command()
@click.argument("filepath")
@click.argument("name")
def info(filepath, name):
    """Inspect a specific object."""
    from blender_cli.core.inspect import inspect_object
    try:
        result = inspect_object(filepath, name, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@object.command()
@click.argument("filepath")
@click.argument("name")
def delete(filepath, name):
    """Delete an object from a document."""
    from blender_cli.core.project import delete_object
    try:
        result = delete_object(filepath, name, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@object.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--limit", type=int, default=100, help="Max vertices to show.")
def vertices(filepath, name, limit):
    """List vertices of a mesh object."""
    from blender_cli.core.inspect import list_vertices
    try:
        result = list_vertices(filepath, name, limit=limit,
                               blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@object.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--limit", type=int, default=100, help="Max faces to show.")
def faces(filepath, name, limit):
    """List faces of a mesh object."""
    from blender_cli.core.inspect import list_faces
    try:
        result = list_faces(filepath, name, limit=limit,
                            blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Mesh (Primitives) Commands
# ============================================================

@cli.group()
def mesh():
    """Create mesh primitives (cube, sphere, cylinder, etc.)."""
    pass


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--size", "-s", type=float, default=2, help="Cube edge length.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def cube(filepath, name, size, x, y, z):
    """Add a cube primitive."""
    from blender_cli.core.primitives import add_cube
    try:
        result = add_cube(filepath, name, size=size, x=x, y=y, z=z,
                          blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--radius", "-r", type=float, default=1, help="Sphere radius.")
@click.option("--segments", type=int, default=32, help="Longitude segments.")
@click.option("--rings", type=int, default=16, help="Latitude rings.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def sphere(filepath, name, radius, segments, rings, x, y, z):
    """Add a UV sphere primitive."""
    from blender_cli.core.primitives import add_sphere
    try:
        result = add_sphere(filepath, name, radius=radius, segments=segments,
                            ring_count=rings, x=x, y=y, z=z,
                            blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--radius", "-r", type=float, default=1, help="Sphere radius.")
@click.option("--subdivisions", type=int, default=2, help="Subdivision level.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def ico_sphere(filepath, name, radius, subdivisions, x, y, z):
    """Add an icosphere primitive."""
    from blender_cli.core.primitives import add_ico_sphere
    try:
        result = add_ico_sphere(filepath, name, radius=radius,
                                subdivisions=subdivisions, x=x, y=y, z=z,
                                blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--radius", "-r", type=float, default=1, help="Cylinder radius.")
@click.option("--depth", "-d", type=float, default=2, help="Cylinder depth/height.")
@click.option("--vertices", type=int, default=32, help="Number of vertices.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def cylinder(filepath, name, radius, depth, vertices, x, y, z):
    """Add a cylinder primitive."""
    from blender_cli.core.primitives import add_cylinder
    try:
        result = add_cylinder(filepath, name, radius=radius, depth=depth,
                              vertices=vertices, x=x, y=y, z=z,
                              blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--radius1", type=float, default=1, help="Bottom radius.")
@click.option("--radius2", type=float, default=0, help="Top radius.")
@click.option("--depth", "-d", type=float, default=2, help="Cone depth/height.")
@click.option("--vertices", type=int, default=32, help="Number of vertices.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def cone(filepath, name, radius1, radius2, depth, vertices, x, y, z):
    """Add a cone primitive."""
    from blender_cli.core.primitives import add_cone
    try:
        result = add_cone(filepath, name, radius1=radius1, radius2=radius2,
                          depth=depth, vertices=vertices, x=x, y=y, z=z,
                          blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--major-radius", type=float, default=1, help="Major radius.")
@click.option("--minor-radius", type=float, default=0.25, help="Minor radius.")
@click.option("--major-segments", type=int, default=48, help="Major segments.")
@click.option("--minor-segments", type=int, default=12, help="Minor segments.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def torus(filepath, name, major_radius, minor_radius, major_segments,
          minor_segments, x, y, z):
    """Add a torus primitive."""
    from blender_cli.core.primitives import add_torus
    try:
        result = add_torus(filepath, name, major_radius=major_radius,
                           minor_radius=minor_radius,
                           major_segments=major_segments,
                           minor_segments=minor_segments,
                           x=x, y=y, z=z, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--size", "-s", type=float, default=2, help="Plane size.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def plane(filepath, name, size, x, y, z):
    """Add a plane primitive."""
    from blender_cli.core.primitives import add_plane
    try:
        result = add_plane(filepath, name, size=size, x=x, y=y, z=z,
                           blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@mesh.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--size", "-s", type=float, default=2, help="Monkey head size.")
@click.option("--x", type=float, default=0, help="X position.")
@click.option("--y", type=float, default=0, help="Y position.")
@click.option("--z", type=float, default=0, help="Z position.")
def monkey(filepath, name, size, x, y, z):
    """Add a Suzanne (monkey head) primitive."""
    from blender_cli.core.primitives import add_monkey
    try:
        result = add_monkey(filepath, name, size=size, x=x, y=y, z=z,
                            blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Boolean Commands
# ============================================================

@cli.group()
def boolean():
    """Boolean operations (union, difference, intersect)."""
    pass


@boolean.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--base", required=True, help="Base object name.")
@click.option("--tool", required=True, help="Tool object name.")
def union(filepath, name, base, tool):
    """Union/fuse two objects."""
    from blender_cli.core.boolean import union as _union
    try:
        result = _union(filepath, name, base, tool, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@boolean.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--base", required=True, help="Base object name.")
@click.option("--tool", required=True, help="Tool object name.")
def difference(filepath, name, base, tool):
    """Subtract tool from base."""
    from blender_cli.core.boolean import difference as _difference
    try:
        result = _difference(filepath, name, base, tool,
                             blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@boolean.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--base", required=True, help="Base object name.")
@click.option("--tool", required=True, help="Tool object name.")
def intersect(filepath, name, base, tool):
    """Intersection of two objects."""
    from blender_cli.core.boolean import intersect as _intersect
    try:
        result = _intersect(filepath, name, base, tool,
                            blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Transform Commands
# ============================================================

@cli.group()
def transform():
    """Transform objects (move, rotate, scale, copy)."""
    pass


@transform.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--dx", type=float, default=0, help="X translation.")
@click.option("--dy", type=float, default=0, help="Y translation.")
@click.option("--dz", type=float, default=0, help="Z translation.")
@click.option("--absolute", is_flag=True, help="Set absolute position.")
def move(filepath, object_name, dx, dy, dz, absolute):
    """Move an object."""
    from blender_cli.core.transform import move as _move
    try:
        result = _move(filepath, object_name, dx=dx, dy=dy, dz=dz,
                       absolute=absolute, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@transform.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--rx", type=float, default=0, help="X rotation (degrees).")
@click.option("--ry", type=float, default=0, help="Y rotation (degrees).")
@click.option("--rz", type=float, default=0, help="Z rotation (degrees).")
def rotate(filepath, object_name, rx, ry, rz):
    """Rotate an object (in degrees)."""
    from blender_cli.core.transform import rotate as _rotate
    try:
        result = _rotate(filepath, object_name, rx=rx, ry=ry, rz=rz,
                         degrees=True, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@transform.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--sx", type=float, default=1, help="X scale factor.")
@click.option("--sy", type=float, default=1, help="Y scale factor.")
@click.option("--sz", type=float, default=1, help="Z scale factor.")
def scale(filepath, object_name, sx, sy, sz):
    """Scale an object."""
    from blender_cli.core.transform import scale as _scale
    try:
        result = _scale(filepath, object_name, sx=sx, sy=sy, sz=sz,
                        blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@transform.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--location/--no-location", default=True, help="Apply location.")
@click.option("--rotation/--no-rotation", default=True, help="Apply rotation.")
@click.option("--scale/--no-scale", "apply_scale", default=True, help="Apply scale.")
def apply(filepath, object_name, location, rotation, apply_scale):
    """Apply (freeze) transforms."""
    from blender_cli.core.transform import apply_transforms
    try:
        result = apply_transforms(filepath, object_name, location=location,
                                  rotation=rotation, scale=apply_scale,
                                  blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@transform.command()
@click.argument("filepath")
@click.argument("name")
@click.option("--source", required=True, help="Source object name.")
def copy(filepath, name, source):
    """Copy an object."""
    from blender_cli.core.transform import copy as _copy
    try:
        result = _copy(filepath, name, source, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Modifier Commands
# ============================================================

@cli.group()
def modifier():
    """Modifier operations (subdivision, mirror, array, bevel, etc.)."""
    pass


@modifier.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--levels", type=int, default=2, help="Viewport subdivision levels.")
@click.option("--render-levels", type=int, default=None, help="Render levels.")
@click.option("--name", default="Subdivision", help="Modifier name.")
def subdivision(filepath, object_name, levels, render_levels, name):
    """Add subdivision surface modifier."""
    from blender_cli.core.modifier import add_subdivision
    try:
        result = add_subdivision(filepath, object_name, levels=levels,
                                 render_levels=render_levels, name=name,
                                 blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--axis-x/--no-axis-x", default=True, help="Mirror on X axis.")
@click.option("--axis-y/--no-axis-y", default=False, help="Mirror on Y axis.")
@click.option("--axis-z/--no-axis-z", default=False, help="Mirror on Z axis.")
@click.option("--name", default="Mirror", help="Modifier name.")
def mirror(filepath, object_name, axis_x, axis_y, axis_z, name):
    """Add mirror modifier."""
    from blender_cli.core.modifier import add_mirror
    try:
        result = add_mirror(filepath, object_name, axis_x=axis_x,
                            axis_y=axis_y, axis_z=axis_z, name=name,
                            blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--count", type=int, default=2, help="Number of copies.")
@click.option("--offset-x", type=float, default=1.0, help="Relative offset X.")
@click.option("--offset-y", type=float, default=0.0, help="Relative offset Y.")
@click.option("--offset-z", type=float, default=0.0, help="Relative offset Z.")
@click.option("--name", default="Array", help="Modifier name.")
def array(filepath, object_name, count, offset_x, offset_y, offset_z, name):
    """Add array modifier."""
    from blender_cli.core.modifier import add_array
    try:
        result = add_array(filepath, object_name, count=count,
                           offset_x=offset_x, offset_y=offset_y,
                           offset_z=offset_z, name=name,
                           blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--thickness", type=float, default=0.1, help="Solidify thickness.")
@click.option("--offset", type=float, default=-1, help="Offset (-1=outward, 1=inward).")
@click.option("--name", default="Solidify", help="Modifier name.")
def solidify(filepath, object_name, thickness, offset, name):
    """Add solidify modifier."""
    from blender_cli.core.modifier import add_solidify
    try:
        result = add_solidify(filepath, object_name, thickness=thickness,
                              offset=offset, name=name,
                              blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--width", type=float, default=0.1, help="Bevel width.")
@click.option("--segments", type=int, default=3, help="Bevel segments.")
@click.option("--name", default="Bevel", help="Modifier name.")
def bevel(filepath, object_name, width, segments, name):
    """Add bevel modifier."""
    from blender_cli.core.modifier import add_bevel
    try:
        result = add_bevel(filepath, object_name, width=width,
                           segments=segments, name=name,
                           blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command("apply")
@click.argument("filepath")
@click.argument("object_name")
@click.argument("modifier_name")
def apply_mod(filepath, object_name, modifier_name):
    """Apply (bake) a modifier."""
    from blender_cli.core.modifier import apply_modifier
    try:
        result = apply_modifier(filepath, object_name, modifier_name,
                                blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@modifier.command("remove")
@click.argument("filepath")
@click.argument("object_name")
@click.argument("modifier_name")
def remove_mod(filepath, object_name, modifier_name):
    """Remove a modifier."""
    from blender_cli.core.modifier import remove_modifier
    try:
        result = remove_modifier(filepath, object_name, modifier_name,
                                 blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Material Commands
# ============================================================

@cli.group()
def material():
    """Material operations (assign, list, remove)."""
    pass


@material.command()
@click.argument("filepath")
@click.argument("object_name")
@click.option("--name", "mat_name", help="Material name.")
@click.option("--color", nargs=4, type=float, default=None,
              help="RGBA color (0-1), e.g. --color 1 0 0 1 for red.")
@click.option("--metallic", type=float, default=0.0, help="Metallic (0-1).")
@click.option("--roughness", type=float, default=0.5, help="Roughness (0-1).")
def assign(filepath, object_name, mat_name, color, metallic, roughness):
    """Assign a material to an object."""
    from blender_cli.core.material import assign_material
    try:
        result = assign_material(filepath, object_name, material_name=mat_name,
                                 color=tuple(color) if color else None,
                                 metallic=metallic, roughness=roughness,
                                 blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@material.command("list")
@click.argument("filepath")
def list_materials_cmd(filepath):
    """List all materials in a document."""
    from blender_cli.core.material import list_materials
    try:
        result = list_materials(filepath, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@material.command("remove")
@click.argument("filepath")
@click.argument("object_name")
def remove_material_cmd(filepath, object_name):
    """Remove all materials from an object."""
    from blender_cli.core.material import remove_material
    try:
        result = remove_material(filepath, object_name,
                                 blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Export/Import Commands
# ============================================================

@cli.group("export")
def export_group():
    """Export to various formats (STL, OBJ, FBX, glTF, etc.)."""
    pass


@export_group.command("file")
@click.argument("filepath")
@click.argument("output_path")
@click.option("--objects", help="Comma-separated object names (default: all).")
def export_file(filepath, output_path, objects):
    """Export objects to a file."""
    from blender_cli.core.export import export_object
    obj_names = [o.strip() for o in objects.split(",")] if objects else None
    try:
        result = export_object(filepath, output_path, object_names=obj_names,
                               blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@export_group.command("formats")
def export_formats():
    """List supported export formats."""
    from blender_cli.core.export import list_formats
    result = list_formats(blender_path=_blender_path)
    _output(result)


@cli.group("import")
def import_group():
    """Import from various formats."""
    pass


@import_group.command("file")
@click.argument("filepath")
@click.argument("input_path")
def import_file(filepath, input_path):
    """Import a file into a document."""
    from blender_cli.core.export import import_file as _import_file
    try:
        result = _import_file(filepath, input_path, blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# Measure Commands
# ============================================================

@cli.group()
def measure():
    """Measurement operations (dimensions, distance, bounds)."""
    pass


@measure.command("object")
@click.argument("filepath")
@click.argument("object_name")
def measure_object_cmd(filepath, object_name):
    """Measure an object's properties."""
    from blender_cli.core.measure import measure_object
    try:
        result = measure_object(filepath, object_name,
                                blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@measure.command()
@click.argument("filepath")
@click.argument("object1")
@click.argument("object2")
def distance(filepath, object1, object2):
    """Measure distance between two objects."""
    from blender_cli.core.measure import distance_between
    try:
        result = distance_between(filepath, object1, object2,
                                  blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


@measure.command()
@click.argument("filepath")
@click.option("--object", "object_name", help="Specific object (default: all).")
def bounds(filepath, object_name):
    """Get bounding box."""
    from blender_cli.core.measure import bounding_box
    try:
        result = bounding_box(filepath, object_name=object_name,
                              blender_path=_blender_path)
        _output(result)
    except BlenderCLIError as e:
        _handle_error(e)


# ============================================================
# REPL Mode
# ============================================================

class BlenderREPL(cmd.Cmd):
    """Interactive REPL for Blender CLI."""

    intro = "Blender CLI REPL. Type 'help' for commands, 'quit' to exit."
    prompt = "blender> "

    def __init__(self):
        super().__init__()
        self.current_file = None

    def do_open(self, arg):
        """Open a document: open <filepath>"""
        if not arg:
            print("Usage: open <filepath>")
            return
        self.current_file = arg.strip()
        try:
            from blender_cli.core.project import open_document
            result = open_document(self.current_file, blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_new(self, arg):
        """Create a new document: new <filepath>"""
        if not arg:
            print("Usage: new <filepath>")
            return
        self.current_file = arg.strip()
        try:
            from blender_cli.core.project import new_document
            result = new_document(self.current_file, blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_info(self, arg):
        """Show document info: info [filepath]"""
        fp = arg.strip() or self.current_file
        if not fp:
            print("No document open. Use 'open <filepath>' first.")
            return
        try:
            from blender_cli.core.project import document_info
            result = document_info(fp, blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_objects(self, arg):
        """List objects: objects [filepath]"""
        fp = arg.strip() or self.current_file
        if not fp:
            print("No document open.")
            return
        try:
            from blender_cli.core.project import list_objects
            result = list_objects(fp, blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_measure(self, arg):
        """Measure an object: measure <object_name> [filepath]"""
        parts = arg.strip().split()
        if not parts:
            print("Usage: measure <object_name> [filepath]")
            return
        obj_name = parts[0]
        fp = parts[1] if len(parts) > 1 else self.current_file
        if not fp:
            print("No document open.")
            return
        try:
            from blender_cli.core.measure import measure_object
            result = measure_object(fp, obj_name, blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_version(self, arg):
        """Show Blender version."""
        try:
            from blender_cli.core.session import get_version
            result = get_version(blender_path=_blender_path)
            _output(result)
        except Exception as e:
            print(f"Error: {e}")

    def do_run(self, arg):
        """Run a CLI command: run <command args...>"""
        if not arg:
            print("Usage: run <command args...>")
            return
        try:
            argv = shlex.split(arg)
            cli(argv, standalone_mode=False)
        except SystemExit:
            pass
        except Exception as e:
            print(f"Error: {e}")

    def do_quit(self, arg):
        """Exit the REPL."""
        return True

    def do_exit(self, arg):
        """Exit the REPL."""
        return True

    do_EOF = do_quit


@cli.command()
def repl():
    """Start interactive REPL mode."""
    BlenderREPL().cmdloop()


# ============================================================
# Entry Point
# ============================================================

def main():
    """Main entry point."""
    cli()


if __name__ == "__main__":
    main()
