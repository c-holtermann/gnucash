"""Use GnuCash's native QOF logging from Python.

These functions affect the entire GnuCash process, not just Python code.
Use set_output before setting the desired log levels, for example::

    from gnucash import qoflog

    qoflog.set_output("stderr")
    qoflog.set_level("gnc.engine", qoflog.DEBUG)
    qoflog.set_level("gnc.backend.sql", "debug")
    qoflog.set_level("gnc.python", "debug")
    qoflog.debug("Python bindings initialized")
    qoflog.debug("Console initialized", domain="gnc.python.shell")

Messages and level checks use the "gnc.python" domain by default.
This controls native GnuCash logging, not Python's logging module.
"""

from enum import IntEnum
from os import fspath

from . import gnucash_core_c as _core


class LogLevel(IntEnum):
    """Native QOF log levels, not Python logging's numeric levels."""

    ERROR = _core.QOF_LOG_ERROR
    WARNING = _core.QOF_LOG_WARNING
    MESSAGE = _core.QOF_LOG_MESSAGE
    INFO = _core.QOF_LOG_INFO
    DEBUG = _core.QOF_LOG_DEBUG


ERROR = LogLevel.ERROR
WARNING = LogLevel.WARNING
MESSAGE = LogLevel.MESSAGE
INFO = LogLevel.INFO
DEBUG = LogLevel.DEBUG
DEFAULT_DOMAIN = "gnc.python"


def _normalize_level(level):
    if isinstance(level, str):
        try:
            return LogLevel[level.upper()]
        except KeyError:
            raise ValueError(f"Unknown QOF log level: {level!r}") from None
    if not isinstance(level, int) or isinstance(level, bool):
        raise TypeError("level must be a QOF log level or its name")
    return LogLevel(level)


def set_level(domain, level):
    """Set a domain's native log level (the empty string is the root)."""
    _core.qof_log_set_level(domain, int(_normalize_level(level)))


def is_enabled(level, *, domain=DEFAULT_DOMAIN):
    """Return whether the native logger enables this level for the domain."""
    return bool(_core.qof_log_check(domain, int(_normalize_level(level))))


def set_output(destination):
    """Set the native output to 'stderr', 'stdout', or a file path."""
    _core.qof_log_init_filename_special(fspath(destination))


def load_config(filename):
    """Load a native QOF log.conf file."""
    _core.qof_log_parse_log_config(fspath(filename))


def log(level, message, *args, domain=DEFAULT_DOMAIN):
    """Emit a native log message, formatting arguments only when enabled.

    Use a QOF level rather than a numeric level from Python's logging module.
    The message is used literally unless positional formatting arguments are
    provided. The domain can be overridden with the domain keyword argument.
    Fatal logging is not exposed by this interface.
    """
    level = _normalize_level(level)
    if not isinstance(domain, str) or not isinstance(message, str):
        raise TypeError("domain and message must be strings")
    if "\0" in domain or "\0" in message:
        raise ValueError("domain and message must not contain NUL characters")
    if is_enabled(level, domain=domain):
        text = message % args if args else message
        if "\0" in text:
            raise ValueError("formatted message must not contain NUL characters")
        _core.gnc_python_log(domain, int(level), text)


def debug(message, *args, domain=DEFAULT_DOMAIN):
    """Emit a native DEBUG log message."""
    log(DEBUG, message, *args, domain=domain)


def info(message, *args, domain=DEFAULT_DOMAIN):
    """Emit a native INFO log message."""
    log(INFO, message, *args, domain=domain)


def warning(message, *args, domain=DEFAULT_DOMAIN):
    """Emit a native WARNING log message."""
    log(WARNING, message, *args, domain=domain)


def error(message, *args, domain=DEFAULT_DOMAIN):
    """Emit a native QOF ERROR (GLib CRITICAL) log message."""
    log(ERROR, message, *args, domain=domain)
