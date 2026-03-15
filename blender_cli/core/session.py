"""Blender session management - handles Blender discovery and version info."""

from blender_cli.utils.runner import find_blender_cmd, run_script


def get_version(blender_path=None):
    """Get Blender version information.

    Returns:
        Dict with version details.
    """
    code = """
version = bpy.app.version
_output({
    "status": "ok",
    "version": {
        "major": version[0],
        "minor": version[1],
        "patch": version[2],
        "string": bpy.app.version_string,
        "build_date": bpy.app.build_date.decode() if isinstance(bpy.app.build_date, bytes) else str(bpy.app.build_date),
    }
})
"""
    return run_script(code, blender_path=blender_path)


def check_health(blender_path=None):
    """Check if Blender is available and working.

    Returns:
        Dict with health status.
    """
    try:
        cmd_path = find_blender_cmd(blender_path)
        version_info = get_version(blender_path)
        return {
            "status": "ok",
            "blender_cmd": cmd_path,
            "version": version_info.get("version", {}),
            "healthy": True,
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "healthy": False,
        }


def list_addons(blender_path=None):
    """List available Blender addons.

    Returns:
        Dict with list of available addons.
    """
    code = """
import addon_utils
addons = []
for mod in addon_utils.modules():
    info = mod.bl_info if hasattr(mod, 'bl_info') else {}
    addons.append({
        "name": getattr(mod, '__name__', ''),
        "description": info.get('description', ''),
        "category": info.get('category', ''),
    })
_output({"status": "ok", "addons": addons})
"""
    return run_script(code, blender_path=blender_path)
