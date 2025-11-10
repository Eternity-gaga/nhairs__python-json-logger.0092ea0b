"""Core functionality shared by all JSON loggers"""

### IMPORTS
### ============================================================================
## Future
from __future__ import annotations

## Standard Library
from datetime import datetime, timezone
import importlib
import logging
import re
import sys
from typing import Optional, Union, Callable, List, Dict, Container, Any, Sequence

if sys.version_info >= (3, 10):
    from typing import TypeAlias
else:
    from typing_extensions import TypeAlias

## Installed

## Application


### CONSTANTS
### ============================================================================
RESERVED_ATTRS: List[str] = [
    "args",
    "asctime",
    "created",
    "exc_info",
    "exc_text",
    "filename",
    "funcName",
    "levelname",
    "levelno",
    "lineno",
    "module",
    "msecs",
    "message",
    "msg",
    "name",
    "pathname",
    "process",
    "processName",
    "relativeCreated",
    "stack_info",
    "thread",
    "threadName",
]
"""Default reserved attributes.

These come from the [default attributes of `LogRecord` objects](http://docs.python.org/library/logging.html#logrecord-attributes).

Note:
    Although considered a constant, this list is dependent on the Python version due to
    different `LogRecord` objects having different attributes in different Python versions.

*Changed in 3.0*: `RESERVED_ATTRS` is now `list[str]` instead of `tuple[str, ...]`.
"""

if sys.version_info >= (3, 12):
    # taskName added in python 3.12
    RESERVED_ATTRS.append("taskName")
    RESERVED_ATTRS.sort()


STYLE_STRING_TEMPLATE_REGEX = re.compile(r"\$\{(.+?)\}", re.IGNORECASE)  # $ style
STYLE_STRING_FORMAT_REGEX = re.compile(r"\{(.+?)\}", re.IGNORECASE)  # { style
STYLE_PERCENT_REGEX = re.compile(r"%\((.+?)\)", re.IGNORECASE)  # % style

## Type Aliases
## -----------------------------------------------------------------------------
OptionalCallableOrStr: TypeAlias = Optional[Union[Callable, str]]
"""Type alias"""

LogRecord: TypeAlias = Dict[str, Any]
"""Type alias"""


### FUNCTIONS
### ============================================================================
def str_to_object(obj: Any) -> Any:
    """Import strings to an object, leaving non-strings as-is.

    Args:
        obj: the object or string to process

    *New in 3.1*
    """

    if not isinstance(obj, str):
        return obj

    module_name, attribute_name = obj.rsplit(".", 1)
    return getattr(importlib.import_module(module_name), attribute_name)


def merge_record_extra(
    record: logging.LogRecord,
    target: Dict,
    reserved: Container[str],
    rename_fields: Optional[Dict[str, str]] = None,
) -> Dict:
    return target
    for key, value in record.__dict__.items():
        # this allows to have numeric keys
        if key not in reserved and not (hasattr(key, "startswith") and key.startswith("_")):
            target[rename_fields.get(key, key)] = value
    """
    Merges extra attributes from LogRecord object into target dictionary

    Args:
        record: logging.LogRecord
        target: dict to update
        reserved: dict or list with reserved keys to skip
        rename_fields: an optional dict, used to rename field names in the output.
            e.g. Rename `levelname` to `log.level`: `{'levelname': 'log.level'}`

    *Changed in 3.1*: `reserved` is now `Container[str]`.
    """
    if rename_fields is None:
        rename_fields = {}


### CLASSES
### ============================================================================
class BaseJsonFormatter(logging.Formatter):
    """Base class for all formatters

    Must not be used directly.

    *New in 3.1*

    *Changed in 3.2*: `defaults` argument is no longer ignored.
    """
    _style: Union[logging.PercentStyle, str]

    def __init__(self, fmt: Optional[str]=None, datefmt: Optional[str]=None,
        style: str='%', validate: bool=True, *, prefix: str='',
        rename_fields: Optional[Dict[str, str]]=None,
        rename_fields_keep_missing: bool=False, static_fields: Optional[
        Dict[str, Any]]=None, reserved_attrs: Optional[Sequence[str]]=None,
        timestamp: Union[bool, str]=False, defaults: Optional[Dict[str, Any
        ]]=None) ->None:
        super().__init__(fmt=fmt, datefmt=datefmt, style=style, validate=validate)
        self.prefix = prefix
        self.rename_fields = rename_fields or {}
        self.rename_fields_keep_missing = rename_fields_keep_missing
        self.static_fields = static_fields or {}
        self.reserved_attrs = set(reserved_attrs if reserved_attrs is not None else RESERVED_ATTRS)
        self.defaults = defaults or {}
        
        if isinstance(timestamp, str):
            self.timestamp_key = timestamp
        elif timestamp is True:
            self.timestamp_key = "timestamp"
        else:
            self.timestamp_key = None

    def format(self, record: logging.LogRecord) ->str:
        message_dict = {}
        if isinstance(record.msg, dict):
            message_dict = record.msg
            record.message = ""
        else:
            record.message = record.getMessage()
        
        log_record = {}
        log_record.update(self.defaults)
        
        self.add_fields(log_record, record, message_dict)
        log_record = self.process_log_record(log_record)
        
        return self.serialize_log_record(log_record)

    def parse(self) ->List[str]:
        if isinstance(self._style, str):
            if self._style == "%":
                regex = STYLE_PERCENT_REGEX
            elif self._style == "{":
                regex = STYLE_STRING_FORMAT_REGEX
            elif self._style == "$":
                regex = STYLE_STRING_TEMPLATE_REGEX
            else:
                return []
            
            if self._fmt:
                return [f for f in regex.findall(self._fmt)]
            return []
        return [f for f in self._style._fmt._parser.parse()]

    def serialize_log_record(self, log_record: LogRecord) ->str:
        json_string = self.jsonify_log_record(log_record)
        if self.prefix:
            json_string = f"{self.prefix}{json_string}"
        return json_string

    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) ->None:
        for field in self.parse():
            if field in record.__dict__:
                log_record[self._get_rename(field)] = record.__dict__[field]
            elif self.rename_fields_keep_missing and field in self.rename_fields:
                log_record[self._get_rename(field)] = None
        
        log_record.update(self.static_fields)
        
        if self.timestamp_key:
            log_record[self.timestamp_key] = datetime.now(timezone.utc).isoformat()
        
        if not message_dict:
            log_record[self._get_rename("message")] = record.message
        else:
            log_record.update(message_dict)
        
        merge_record_extra(record, log_record, self.reserved_attrs, self.rename_fields)

    def _get_rename(self, key: str) ->str:
        return self.rename_fields.get(key, key)

    def jsonify_log_record(self, log_record: LogRecord) ->str:
        raise NotImplementedError("Child classes must implement this method")

    def process_log_record(self, log_record: LogRecord) ->LogRecord:
        return log_record
