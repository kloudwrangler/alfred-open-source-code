"""Item class for Alfred Script Filter results."""
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union

from .icons import Icon, IconLike, as_icon

# Text fields also accept a Path, which is turned into a string
Text = Union[str, "os.PathLike[str]"]
# Alfred accepts one argument or a list of them
Arg = Union[Text, List[Text]]

# Canonical modifier names, in the order they are joined for combinations
_MODIFIERS = ("cmd", "alt", "ctrl", "shift", "fn")
_MODIFIER_ALIASES = {"command": "cmd", "option": "alt", "opt": "alt", "control": "ctrl"}
_ITEM_TYPES = ("default", "file", "file:skipcheck")


def normalize_modifier(keys: Union[str, Iterable[str]]) -> str:
    """Turn a modifier key or combination into Alfred's spelling.

    Args:
        keys: "cmd", "cmd+shift" or ("cmd", "shift"). "command", "option",
            "opt" and "control" are accepted too.

    Raises:
        ValueError: If a key is not a modifier Alfred knows.

    Example:
        >>> normalize_modifier("Shift+Option")
        'alt+shift'
    """
    parts = keys.split("+") if isinstance(keys, str) else keys
    names = set()
    for part in parts:
        name = part.strip().lower()
        name = _MODIFIER_ALIASES.get(name, name)
        if name not in _MODIFIERS:
            raise ValueError(
                f"Unknown modifier {part!r}; expected one of {', '.join(_MODIFIERS)}"
            )
        names.add(name)
    if not names:
        raise ValueError("At least one modifier key is required")
    return "+".join(name for name in _MODIFIERS if name in names)


def _text(name: str, value: Optional[Text]) -> Optional[str]:
    """Return value as a str (None stays None), turning a Path into a string."""
    if value is None or isinstance(value, str):
        return value
    if isinstance(value, os.PathLike):
        return os.fspath(value)
    raise TypeError(f"{name} must be a str or Path, not {type(value).__name__}")


def _arg(value: Optional[Arg]) -> Union[str, List[str], None]:
    if isinstance(value, (list, tuple)):
        return [_text("arg", v) for v in value]
    return _text("arg", value)


@dataclass
class Mod:
    """What a result does while modifier keys are held.

    Every field defaults to None, meaning "same as the item", so only set
    what should change.

    Args:
        subtitle: Subtitle shown while the keys are held
        arg: Value (or list of values) passed to the next action
        valid: Whether the result is actionable
        icon: Icon, or a path to an image file
        variables: Workflow variables, replacing (not merging with) the
            item's. Pass {} to send none.
        extra: Other JSON keys to add to this modifier's output as is
    """

    subtitle: Optional[Text] = None
    arg: Optional[Arg] = None
    valid: Optional[bool] = None
    icon: Optional[IconLike] = None
    variables: Optional[Dict[str, str]] = None
    extra: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.subtitle = _text("subtitle", self.subtitle)
        self.arg = _arg(self.arg)
        self.icon = as_icon(self.icon)

    def to_dict(self, item: "Item") -> Dict[str, Any]:
        """Convert to Alfred JSON, filling unset fields from the item."""
        data: Dict[str, Any] = {
            "valid": item.valid if self.valid is None else self.valid
        }

        subtitle = item.subtitle if self.subtitle is None else self.subtitle
        # An explicit "" is kept, so a mod can blank out the item's value
        if self.subtitle is not None or subtitle:
            data["subtitle"] = subtitle

        arg = item.arg if self.arg is None else self.arg
        if self.arg is not None or arg:
            data["arg"] = arg

        icon = self.icon or item.icon
        if icon:
            data["icon"] = icon.to_dict()

        # Left out when None: Alfred then passes the item's variables
        if self.variables is not None:
            data["variables"] = self.variables

        data.update(self.extra)
        return data


@dataclass
class Item:
    """Represents a single Alfred Script Filter result.

    Text fields (subtitle, arg, quicklookurl, text_copy, text_largetype)
    accept a Path as well as a str.

    Args:
        title: Main display text (required)
        subtitle: Secondary text below title
        arg: Value passed to next action when Enter pressed, or a list of them
        uid: Unique identifier, which lets Alfred learn which result you pick
        valid: Whether item is actionable (default: True)
        autocomplete: Text for TAB key autocomplete
        icon: Icon, or a path to an image file
        type: "default", "file" or "file:skipcheck"
        match: Text to match against (for alternative matching)
        quicklookurl: URL or path for Quick Look preview (Shift or Cmd+Y)
        text_copy: Text copied to clipboard with Cmd+C
        text_largetype: Text shown in large type with Cmd+L
        variables: Workflow variables passed on when the item is actioned
        mods: Alternate behaviour per modifier key, see add_mod()
        extra: Other JSON keys to add to the item's output as is, for
            anything this class has no field for yet (e.g. "action")

    Example:
        >>> item = Item("My Title", subtitle="Details", arg="/path")
        >>> item.to_dict()
        {'title': 'My Title', 'subtitle': 'Details', 'arg': '/path', 'valid': True}
    """

    title: str
    subtitle: Text = ""
    arg: Arg = ""
    uid: str = ""
    valid: bool = True
    autocomplete: str = ""
    icon: Optional[IconLike] = None
    type: str = "default"
    match: str = ""
    quicklookurl: Text = ""
    text_copy: Text = ""
    text_largetype: Text = ""
    variables: Optional[Dict[str, str]] = None
    mods: Dict[str, Union[Mod, Dict[str, Any]]] = field(default_factory=dict)
    extra: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.title, str):
            raise TypeError(f"title must be a str, not {type(self.title).__name__}")
        for name in ("subtitle", "quicklookurl", "text_copy", "text_largetype"):
            setattr(self, name, _text(name, getattr(self, name)))
        self.arg = _arg(self.arg)
        self.icon = as_icon(self.icon)
        if self.type not in _ITEM_TYPES:
            raise ValueError(
                f"type must be one of {', '.join(_ITEM_TYPES)}, not {self.type!r}"
            )
        self.mods = {
            normalize_modifier(keys): Mod(**mod) if isinstance(mod, dict) else mod
            for keys, mod in self.mods.items()
        }

    def add_mod(
        self,
        keys: Union[str, Iterable[str]],
        *,
        subtitle: Optional[Text] = None,
        arg: Optional[Arg] = None,
        valid: Optional[bool] = None,
        icon: Optional[IconLike] = None,
        variables: Optional[Dict[str, str]] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> "Item":
        """Change what the item does while modifier keys are held.

        Anything not given stays the same as on the item. Adding the same
        keys again replaces the earlier entry.

        Args:
            keys: "cmd", "alt" (or "option"), "ctrl", "shift", "fn", or a
                combination such as "cmd+shift"
            subtitle, arg, valid, icon, variables, extra: See Mod

        Returns:
            This item, so calls can be chained

        Example:
            >>> item = Item("repo", arg="/src/repo")
            >>> item = item.add_mod("cmd", subtitle="Reveal in Finder")
            >>> item.to_dict()["mods"]
            {'cmd': {'valid': True, 'subtitle': 'Reveal in Finder', 'arg': '/src/repo'}}
        """
        self.mods[normalize_modifier(keys)] = Mod(
            subtitle=subtitle,
            arg=arg,
            valid=valid,
            icon=icon,
            variables=variables,
            extra=extra or {},
        )
        return self

    def to_dict(self) -> Dict[str, Any]:
        """Convert Item to Alfred JSON format.

        Returns:
            Dictionary compatible with Alfred's Script Filter JSON format.
            Only includes non-empty fields to keep output minimal.
        """
        data: Dict[str, Any] = {"title": self.title}

        # Optional fields, only if non-empty
        for name in ("subtitle", "arg", "uid", "autocomplete", "match", "quicklookurl"):
            value = getattr(self, name)
            if value:
                data[name] = value

        # Always included for clarity
        data["valid"] = self.valid

        if self.type != "default":
            data["type"] = self.type
        if self.icon:
            data["icon"] = self.icon.to_dict()

        text = {}
        if self.text_copy:
            text["copy"] = self.text_copy
        if self.text_largetype:
            text["largetype"] = self.text_largetype
        if text:
            data["text"] = text

        if self.variables is not None:
            data["variables"] = self.variables
        if self.mods:
            data["mods"] = {keys: mod.to_dict(self) for keys, mod in self.mods.items()}

        data.update(self.extra)
        return data

    @classmethod
    def from_path(cls, path: Text, title: Optional[str] = None, **kwargs: Any) -> "Item":
        """Create an Item for a file or folder, showing its own icon.

        Sets subtitle and arg to the path, icon to the file's icon and type
        to "file". Any of those can be overridden with keyword arguments.

        Example:
            >>> item = Item.from_path("/Users/me/project", subtitle="My project")
            >>> item.title, item.arg
            ('project', '/Users/me/project')
        """
        path = Path(path)
        fields: Dict[str, Any] = {
            "subtitle": path,
            "arg": path,
            "icon": Icon.of(path),
            "type": "file",
        }
        fields.update(kwargs)
        return cls(title=title or path.name, **fields)
