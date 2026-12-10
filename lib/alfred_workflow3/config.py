"""Typed access to workflow configuration.

Alfred passes the values from the workflow's "Configure Workflow" screen
(and any workflow variables) to scripts as environment variables, always
as strings. Config turns them into the types you want.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import List, Mapping, Optional

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


class Config:
    """Read workflow configuration values.

    Values are stripped of surrounding whitespace, and an empty value counts
    as unset, so the default is returned.

    Example:
        >>> wf.config.paths("SOURCE_CODE_DIR")   # one path per line
        [PosixPath('/Users/me/src'), PosixPath('/Users/me/work')]
        >>> wf.config.bool("SHOW_HIDDEN")        # Alfred checkboxes give "1"/"0"
        False
    """

    def __init__(self, environ: Optional[Mapping[str, str]] = None) -> None:
        self._environ = os.environ if environ is None else environ

    def get(self, name: str, default: str = "") -> str:
        """The value as a string."""
        value = self._environ.get(name, "").strip()
        return value or default

    def list(self, name: str, sep: str = "\n") -> List[str]:
        """The value split on sep (one per line by default), blanks dropped."""
        return [part.strip() for part in self.get(name).split(sep) if part.strip()]

    def path(self, name: str, default: Optional[str] = None) -> Optional[Path]:
        """The value as a Path with ~ expanded, or None if unset and no default."""
        value = self.get(name, default or "")
        return Path(value).expanduser() if value else None

    def paths(self, name: str, sep: str = "\n") -> List[Path]:
        """The value as a list of Paths (one per line by default), ~ expanded."""
        return [Path(part).expanduser() for part in self.list(name, sep)]

    def bool(self, name: str, default: bool = False) -> bool:
        """The value as a bool: 1/true/yes/on or 0/false/no/off, any case."""
        value = self.get(name).lower()
        if not value:
            return default
        if value in _TRUE:
            return True
        if value in _FALSE:
            return False
        raise ValueError(f"{name} must be true or false, not {value!r}")

    def int(self, name: str, default: int = 0) -> int:
        """The value as an int."""
        value = self.get(name)
        if not value:
            return default
        try:
            return int(value)
        except ValueError:
            raise ValueError(f"{name} must be a whole number, not {value!r}") from None
