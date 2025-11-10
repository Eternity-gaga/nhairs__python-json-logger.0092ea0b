"""JSON Formatter using [`msgspec`](https://github.com/jcrist/msgspec)"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
from typing import Any

## Installed

## Application
from . import core
from . import defaults as d
from .utils import package_is_available

# We import msgspec after checking it is available
package_is_available("msgspec", throw_error=True)
import msgspec.json  # pylint: disable=wrong-import-position,wrong-import-order


### FUNCTIONS
### ============================================================================
def msgspec_default(obj: Any) ->Any:
    """msgspec default encoder function for non-standard types"""
    """TODO: Implement this function"""
    if hasattr(obj, "isoformat"):  # Handles datetime, date, time
        return obj.isoformat()
    if hasattr(obj, "hex"):  # Handles UUID
        return obj.hex
    if hasattr(obj, "__dict__"):  # Handles custom objects
        return obj.__dict__
    if isinstance(obj, (set, frozenset)):  # Handles sets
        return list(obj)
    if hasattr(obj, "__str__"):  # Fallback to string representation
        return str(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


### CLASSES
### ============================================================================
class MsgspecFormatter(core.BaseJsonFormatter):
    """JSON formatter using [`msgspec.json.Encoder`](https://jcristharif.com/msgspec/api.html#msgspec.json.Encoder) for encoding."""

    def __init__(self, *args, json_default: core.OptionalCallableOrStr=
        msgspec_default, **kwargs) ->None:
        """
        Args:
            args: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
            json_default: a function for encoding non-standard objects
            kwargs: see [BaseJsonFormatter][pythonjsonlogger.core.BaseJsonFormatter]
        """
        super().__init__(*args, **kwargs)
        if isinstance(json_default, str):
            raise ValueError("String references for json_default are not supported with MsgspecFormatter")
        self._encoder = msgspec.json.Encoder(enc_hook=json_default)

    def jsonify_log_record(self, log_record: core.LogRecord) ->str:
        """Returns a json string of the log record."""
        return self._encoder.encode(log_record).decode('utf-8')
