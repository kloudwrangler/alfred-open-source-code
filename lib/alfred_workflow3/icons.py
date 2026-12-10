"""macOS system icon constants for Alfred workflows.

This module provides convenient constants for common macOS system icons
that can be used in Alfred workflow items.

Example:
    >>> from alfred_workflow3 import Workflow, ICON_ERROR, ICON_WARNING
    >>> wf = Workflow()
    >>> wf.add_item("Error occurred", icon=ICON_ERROR)
    >>> wf.add_item("Warning", icon=ICON_WARNING)
    >>> wf.send_feedback()

All icons are located in:
    /System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/

Note:
    These constants provide file paths only. No validation is performed
    to check if icon files exist on the system.
"""
import os
from dataclasses import dataclass
from typing import ClassVar, Optional, Union

# Root directory for macOS system icons
ICON_ROOT = '/System/Library/CoreServices/CoreTypes.bundle/Contents/Resources'

# Icon constants (alphabetically ordered)
ICON_ACCOUNT = f'{ICON_ROOT}/Accounts.icns'
ICON_BURN = f'{ICON_ROOT}/BurningIcon.icns'
ICON_CLOCK = f'{ICON_ROOT}/Clock.icns'
ICON_COLOR = f'{ICON_ROOT}/ProfileBackgroundColor.icns'
ICON_EJECT = f'{ICON_ROOT}/EjectMediaIcon.icns'
ICON_ERROR = f'{ICON_ROOT}/AlertStopIcon.icns'
ICON_FAVORITE = f'{ICON_ROOT}/ToolbarFavoritesIcon.icns'
ICON_FOLDER = f'{ICON_ROOT}/GenericFolderIcon.icns'
ICON_GROUP = f'{ICON_ROOT}/GroupIcon.icns'
ICON_HELP = f'{ICON_ROOT}/HelpIcon.icns'
ICON_HOME = f'{ICON_ROOT}/HomeFolderIcon.icns'
ICON_INFO = f'{ICON_ROOT}/ToolbarInfo.icns'
ICON_NETWORK = f'{ICON_ROOT}/GenericNetworkIcon.icns'
ICON_NOTE = f'{ICON_ROOT}/AlertNoteIcon.icns'
ICON_SETTINGS = f'{ICON_ROOT}/ToolbarAdvanced.icns'
ICON_SWIRL = f'{ICON_ROOT}/ErasingIcon.icns'
ICON_SWITCH = f'{ICON_ROOT}/General.icns'
ICON_SYNC = f'{ICON_ROOT}/Sync.icns'
ICON_TRASH = f'{ICON_ROOT}/TrashIcon.icns'
ICON_USER = f'{ICON_ROOT}/UserIcon.icns'
ICON_WARNING = f'{ICON_ROOT}/AlertCautionIcon.icns'
ICON_WEB = f'{ICON_ROOT}/BookmarkIcon.icns'


@dataclass(frozen=True)
class Icon:
    """An icon for an item or modifier.

    Anywhere an icon is accepted you can also pass a plain path (str or
    Path) to an image file, which is the same as Icon(path).

    Args:
        path: Image file, file whose icon to use, or file type (UTI)
        type: None for an image file, "fileicon" or "filetype"

    Example:
        >>> Icon("/path/to/icon.png")      # an image file
        >>> Icon.of("/Applications/Safari.app")  # that file's own icon
        >>> Icon.filetype("public.folder")       # the icon for a file type
        >>> Icon.FOLDER                          # a macOS system icon
    """

    path: str
    type: Optional[str] = None

    # System icons, set below from the ICON_* constants
    ACCOUNT: ClassVar["Icon"]
    BURN: ClassVar["Icon"]
    CLOCK: ClassVar["Icon"]
    COLOR: ClassVar["Icon"]
    EJECT: ClassVar["Icon"]
    ERROR: ClassVar["Icon"]
    FAVORITE: ClassVar["Icon"]
    FOLDER: ClassVar["Icon"]
    GROUP: ClassVar["Icon"]
    HELP: ClassVar["Icon"]
    HOME: ClassVar["Icon"]
    INFO: ClassVar["Icon"]
    NETWORK: ClassVar["Icon"]
    NOTE: ClassVar["Icon"]
    SETTINGS: ClassVar["Icon"]
    SWIRL: ClassVar["Icon"]
    SWITCH: ClassVar["Icon"]
    SYNC: ClassVar["Icon"]
    TRASH: ClassVar["Icon"]
    USER: ClassVar["Icon"]
    WARNING: ClassVar["Icon"]
    WEB: ClassVar["Icon"]

    def __post_init__(self) -> None:
        object.__setattr__(self, "path", os.fspath(self.path))
        if self.type not in (None, "fileicon", "filetype"):
            raise ValueError(
                f"Icon type must be None, 'fileicon' or 'filetype', not {self.type!r}"
            )

    @classmethod
    def of(cls, path: Union[str, "os.PathLike[str]"]) -> "Icon":
        """The icon Finder shows for the file or folder at path."""
        return cls(path, "fileicon")

    @classmethod
    def filetype(cls, uti: str) -> "Icon":
        """The icon for a file type, e.g. "public.folder" or "com.adobe.pdf"."""
        return cls(uti, "filetype")

    def to_dict(self) -> dict:
        data = {"path": self.path}
        if self.type:
            data["type"] = self.type
        return data


IconLike = Union[Icon, str, "os.PathLike[str]"]


def as_icon(value: Optional[IconLike]) -> Optional[Icon]:
    """Turn an icon argument (Icon, path or None) into an Icon or None."""
    if value is None or isinstance(value, Icon):
        return value
    if isinstance(value, (str, os.PathLike)):
        return Icon(value) if os.fspath(value) else None
    raise TypeError(f"icon must be an Icon, str or Path, not {type(value).__name__}")


for _name, _value in list(globals().items()):
    if _name.startswith("ICON_") and _name != "ICON_ROOT":
        setattr(Icon, _name[len("ICON_"):], Icon(_value))
del _name, _value

# Export all icon constants
__all__ = [
    'Icon',
    'ICON_ROOT',
    'ICON_ACCOUNT',
    'ICON_BURN',
    'ICON_CLOCK',
    'ICON_COLOR',
    'ICON_EJECT',
    'ICON_ERROR',
    'ICON_FAVORITE',
    'ICON_FOLDER',
    'ICON_GROUP',
    'ICON_HELP',
    'ICON_HOME',
    'ICON_INFO',
    'ICON_NETWORK',
    'ICON_NOTE',
    'ICON_SETTINGS',
    'ICON_SWIRL',
    'ICON_SWITCH',
    'ICON_SYNC',
    'ICON_TRASH',
    'ICON_USER',
    'ICON_WARNING',
    'ICON_WEB',
]
