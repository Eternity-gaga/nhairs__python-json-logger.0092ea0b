"""Utilities for Python JSON Logger"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
import importlib.util

## Installed

## Application
from .exception import MissingPackageError


### FUNCTIONS
### ============================================================================
def package_is_available(name: str, *, throw_error: bool=False, extras_name:
    (str | None)=None) ->bool:
    """Determine if the given package is available for import.

    Args:
        name: Import name of the package to check.
        throw_error: Throw an error if the package is unavailable.
        extras_name: Extra dependency name to use in `throw_error`'s message.

    Raises:
        MissingPackageError: When `throw_error` is `True` and the return value would be `False`

    Returns:
        If the package is available for import.
    """
    is_available = importlib.util.find_spec(name) is not None
    if not is_available and throw_error:
        message = f"Package '{name}' is required"
        if extras_name is not None:
            message += f" (install with extras '{extras_name}')"
        raise MissingPackageError(message)
    return is_available
