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
    "A required package is missing"

    def __init__(self, name: str, extras_name: (str | None)=None) ->None:
        """TODO: Implement this function"""
        self.name = name
        self.extras_name = extras_name
    
        message = f"Missing required package: {name}"
        if extras_name:
            message += f" (install with extras: {extras_name})"
    
        super().__init__(message)
