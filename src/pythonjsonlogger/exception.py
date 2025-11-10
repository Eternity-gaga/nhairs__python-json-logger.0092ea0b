### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library

## Installed

## Application


### CLASSES
### ============================================================================
class PythonJsonLoggerError(Exception):
    "Generic base clas for all Python JSON Logger exceptions"


class MissingPackageError(ImportError, PythonJsonLoggerError):
    """A required package is missing"""

    def __init__(self, name: str, extras_name: (str | None)=None) ->None:
        """TODO: Implement this function"""
        message = f"Missing required package: {name}"
        if extras_name is not None:
            message += f". Install with: pip install your-package[{extras_name}]"
        super().__init__(message)
