"""Error types for Blender CLI harness."""


class BlenderCLIError(Exception):
    """Base error for Blender CLI operations."""


class BlenderNotFoundError(BlenderCLIError):
    """Blender executable not found."""


class ScriptExecutionError(BlenderCLIError):
    """Error executing a Blender script."""

    def __init__(self, message, stderr="", returncode=None):
        super().__init__(message)
        self.stderr = stderr
        self.returncode = returncode


class DocumentError(BlenderCLIError):
    """Error related to document operations."""


class ExportError(BlenderCLIError):
    """Error during export operations."""


class GeometryError(BlenderCLIError):
    """Error creating or modifying geometry."""
