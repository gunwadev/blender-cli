"""Blender script runner - executes Python scripts via Blender --background."""

import os
import shutil
import subprocess
import tempfile

from blender_cli.utils.errors import (
    BlenderNotFoundError,
    ScriptExecutionError,
)
from blender_cli.utils.json_output import extract_json


# Common search paths for Blender on different platforms
_BLENDER_SEARCH_PATHS = [
    # macOS
    "/Applications/Blender.app/Contents/MacOS/Blender",
    os.path.expanduser("~/Applications/Blender.app/Contents/MacOS/Blender"),
    # Linux
    "/usr/bin/blender",
    "/usr/local/bin/blender",
    "/snap/bin/blender",
    # Flatpak
    "/var/lib/flatpak/exports/bin/org.blender.Blender",
]


def find_blender_cmd(custom_path=None):
    """Find the Blender executable.

    Args:
        custom_path: Optional explicit path to Blender.

    Returns:
        Absolute path to Blender executable.

    Raises:
        BlenderNotFoundError: If Blender cannot be found.
    """
    if custom_path:
        if os.path.isfile(custom_path) and os.access(custom_path, os.X_OK):
            return os.path.abspath(custom_path)
        raise BlenderNotFoundError(f"Blender not found at: {custom_path}")

    # Check BLENDER_CMD env var first
    env_path = os.environ.get("BLENDER_CMD")
    if env_path and os.path.isfile(env_path):
        return env_path

    # Check PATH
    which = shutil.which("blender")
    if which:
        return which

    # Search common locations
    for path in _BLENDER_SEARCH_PATHS:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path

    raise BlenderNotFoundError(
        "Blender not found. Install Blender or set BLENDER_CMD environment variable."
    )


def build_script(code, result_expr=None):
    """Build a complete Blender script with JSON output wrapper.

    Args:
        code: Python code to execute within Blender.
        result_expr: Optional expression whose value becomes the JSON result.
                     If None, the code should call _output() itself.

    Returns:
        Complete script string.
    """
    lines = [
        "import sys",
        "import json",
        "import bpy",
        "",
        "JSON_START = '__CLI_JSON__'",
        "JSON_END = '__CLI_JSON_END__'",
        "",
        "def _output(data):",
        "    print(JSON_START + json.dumps(data) + JSON_END)",
        "",
        "try:",
    ]
    # Indent the user code
    for line in code.strip().split("\n"):
        lines.append(f"    {line}")

    if result_expr:
        lines.append(f"    _output({result_expr})")

    lines.extend([
        "except Exception as _e:",
        '    _output({"status": "error", "error": str(_e), "type": type(_e).__name__})',
    ])

    return "\n".join(lines) + "\n"


def run_script(code, result_expr=None, blender_path=None, timeout=120,
               blend_file=None):
    """Execute a Blender Python script and return the JSON result.

    Args:
        code: Python code to execute.
        result_expr: Optional expression for the result.
        blender_path: Optional path to Blender executable.
        timeout: Timeout in seconds.
        blend_file: Optional .blend file to open before running the script.

    Returns:
        Dict with the script's JSON output.

    Raises:
        ScriptExecutionError: If the script fails.
        BlenderNotFoundError: If Blender is not found.
    """
    blender_cmd = find_blender_cmd(blender_path)
    script = build_script(code, result_expr)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", prefix="blender_cli_", delete=False
    ) as f:
        f.write(script)
        script_path = f.name

    try:
        cmd = [blender_cmd, "--background", "--factory-startup"]
        if blend_file and os.path.isfile(blend_file):
            cmd.append(blend_file)
        cmd.extend(["--python", script_path])

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        # Extract JSON from stdout
        data = extract_json(result.stdout)
        if data is not None:
            if data.get("status") == "error":
                raise ScriptExecutionError(
                    data.get("error", "Unknown error"),
                    stderr=result.stderr,
                    returncode=result.returncode,
                )
            return data

        # No JSON output found - check for errors
        if result.returncode != 0:
            raise ScriptExecutionError(
                f"Blender exited with code {result.returncode}",
                stderr=result.stderr,
                returncode=result.returncode,
            )

        raise ScriptExecutionError(
            "No JSON output from Blender script",
            stderr=result.stderr,
            returncode=result.returncode,
        )

    except subprocess.TimeoutExpired:
        raise ScriptExecutionError(f"Script timed out after {timeout}s")

    finally:
        os.unlink(script_path)


def run_script_raw(code, blender_path=None, timeout=120, blend_file=None):
    """Execute a Blender Python script and return raw stdout/stderr.

    Args:
        code: Python code to execute.
        blender_path: Optional path to Blender executable.
        timeout: Timeout in seconds.
        blend_file: Optional .blend file to open first.

    Returns:
        Tuple of (stdout, stderr, returncode).
    """
    blender_cmd = find_blender_cmd(blender_path)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", prefix="blender_cli_", delete=False
    ) as f:
        f.write(code)
        script_path = f.name

    try:
        cmd = [blender_cmd, "--background", "--factory-startup"]
        if blend_file and os.path.isfile(blend_file):
            cmd.append(blend_file)
        cmd.extend(["--python", script_path])

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        raise ScriptExecutionError(f"Script timed out after {timeout}s")
    finally:
        os.unlink(script_path)
