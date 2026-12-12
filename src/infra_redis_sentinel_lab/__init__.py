"""Redis Sentinel lab validation."""

from .core import (
    FAILOVER_SCRIPT,
    load_compose,
    validate_compose,
    validate_files,
    validate_sentinel_conf,
)

__version__ = "0.1.0"
__all__ = [
    "FAILOVER_SCRIPT",
    "load_compose",
    "validate_compose",
    "validate_files",
    "validate_sentinel_conf",
]
