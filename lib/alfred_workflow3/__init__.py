"""Alfred Workflow 3 - Modern Python 3 library for Alfred workflows.

Example:
    >>> from alfred_workflow3 import Workflow, Icon
    >>> wf = Workflow(empty="No projects found")
    >>> @wf.run
    ... def main(wf):
    ...     for path in wf.config.paths("PROJECT_DIRS"):
    ...         (wf.add_item(path.name, subtitle=path, arg=path, icon=Icon.of(path))
    ...            .add_mod("cmd", subtitle="Reveal in Finder"))

run() sends the JSON when main returns, and shows an error item if it raises.
For modifiers, anything not given stays the same as on the item.
"""

from .item import Item, Mod, normalize_modifier
from .config import Config
from .workflow import Workflow
from .environment import AlfredEnvironment
from .paths import WorkflowPaths
from .icons import (
    Icon,
    ICON_ROOT,
    ICON_ACCOUNT,
    ICON_BURN,
    ICON_CLOCK,
    ICON_COLOR,
    ICON_EJECT,
    ICON_ERROR,
    ICON_FAVORITE,
    ICON_FOLDER,
    ICON_GROUP,
    ICON_HELP,
    ICON_HOME,
    ICON_INFO,
    ICON_NETWORK,
    ICON_NOTE,
    ICON_SETTINGS,
    ICON_SWIRL,
    ICON_SWITCH,
    ICON_SYNC,
    ICON_TRASH,
    ICON_USER,
    ICON_WARNING,
    ICON_WEB,
)

__version__ = "0.2.0"
__all__ = [
    "Item",
    "Mod",
    "Icon",
    "Config",
    "normalize_modifier",
    "Workflow",
    "AlfredEnvironment",
    "WorkflowPaths",
    # Icon constants
    "ICON_ROOT",
    "ICON_ACCOUNT",
    "ICON_BURN",
    "ICON_CLOCK",
    "ICON_COLOR",
    "ICON_EJECT",
    "ICON_ERROR",
    "ICON_FAVORITE",
    "ICON_FOLDER",
    "ICON_GROUP",
    "ICON_HELP",
    "ICON_HOME",
    "ICON_INFO",
    "ICON_NETWORK",
    "ICON_NOTE",
    "ICON_SETTINGS",
    "ICON_SWIRL",
    "ICON_SWITCH",
    "ICON_SYNC",
    "ICON_TRASH",
    "ICON_USER",
    "ICON_WARNING",
    "ICON_WEB",
]
