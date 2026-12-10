"""Workflow class for building Alfred Script Filter output."""
import json
import logging
import sys
import traceback
from typing import Any, Callable, Dict, List, Optional, Union

from .cache import Cache
from .config import Config
from .environment import AlfredEnvironment
from .icons import ICON_ERROR, ICON_WARNING, IconLike
from .item import Arg, Item, Mod, Text


class Workflow:
    """Build and output Alfred Script Filter JSON.

    Add items with add_item() inside a function run by run(): it sends the
    results to Alfred when the function returns, and shows an error item
    instead of a blank list if it raises.

    Args:
        query: The user's input; defaults to the script's first argument
        empty: Shown when there are no items: a title, or an Item
        uid_from_arg: Give items without a uid their arg as uid, so Alfred
            learns which result you pick for a query
        variables: Workflow variables passed on whichever item is actioned
        rerun: Run the script again every this many seconds (0.1 to 5.0)
        skipknowledge: Keep the items in your order instead of Alfred
            ranking results you pick often first
        cache_seconds: Let Alfred cache the results this long (5 to 86400);
            Alfred 5.5 or later
        loose_reload: With cache_seconds, show stale results while the
            script runs again
        bundleid: Bundle ID override (for testing outside Alfred)

    Example:
        >>> wf = Workflow(empty="No projects found")
        >>> @wf.run
        ... def main(wf):
        ...     for path in wf.config.paths("PROJECT_DIRS"):
        ...         wf.add_item(path.name, subtitle=path, arg=path)

    Attributes:
        items: Items added so far
        query: The user's input
        config: Typed access to workflow configuration, see Config
        log: Logger whose output shows in Alfred's debugger
        env: Alfred environment details, see AlfredEnvironment
        cache: File cache for your own data, see cached_data()
    """

    def __init__(
        self,
        *,
        query: Optional[str] = None,
        empty: Union[str, Item, None] = None,
        uid_from_arg: bool = False,
        variables: Optional[Dict[str, str]] = None,
        rerun: Optional[float] = None,
        skipknowledge: bool = False,
        cache_seconds: Optional[int] = None,
        loose_reload: bool = False,
        bundleid: Optional[str] = None,
    ) -> None:
        self.items: List[Item] = []
        self.query = query if query is not None else (sys.argv[1] if len(sys.argv) > 1 else "")
        self.empty = empty
        self.uid_from_arg = uid_from_arg
        self.variables = variables
        self.rerun = rerun
        self.skipknowledge = skipknowledge
        self.cache_seconds = cache_seconds
        self.loose_reload = loose_reload

        self.env = AlfredEnvironment.from_env(bundleid=bundleid)
        self.cache = Cache(self.env.workflow_cache)
        self.config = Config()
        self.log = _logger(self.env)

        # Where the JSON goes, kept in case run() redirects sys.stdout
        self._stdout = sys.stdout
        self._sent = False

    def add_item(
        self,
        title: str,
        *,
        subtitle: Text = "",
        arg: Arg = "",
        uid: str = "",
        valid: bool = True,
        autocomplete: str = "",
        icon: Optional[IconLike] = None,
        type: str = "default",
        match: str = "",
        quicklookurl: Text = "",
        text_copy: Text = "",
        text_largetype: Text = "",
        variables: Optional[Dict[str, str]] = None,
        mods: Optional[Dict[str, Union[Mod, Dict[str, Any]]]] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Item:
        """Add a result. The arguments are the same as Item's.

        Returns:
            The created Item, e.g. to chain add_mod() calls

        Example:
            >>> (wf.add_item("Project", subtitle=path, arg=path, icon=Icon.of(path))
            ...    .add_mod("cmd", subtitle="Reveal in Finder"))
        """
        return self.add(Item(
            title=title,
            subtitle=subtitle,
            arg=arg,
            uid=uid,
            valid=valid,
            autocomplete=autocomplete,
            icon=icon,
            type=type,
            match=match,
            quicklookurl=quicklookurl,
            text_copy=text_copy,
            text_largetype=text_largetype,
            variables=variables,
            mods=mods or {},
            extra=extra or {},
        ))

    def add(self, item: Item) -> Item:
        """Add an Item you built yourself, e.g. with Item.from_path()."""
        self.items.append(item)
        return item

    def run(self, func: Callable[["Workflow"], Any]) -> Callable[["Workflow"], Any]:
        """Call func(self), then send the results to Alfred.

        Use it as a decorator, which calls the function straight away, or
        call wf.run(main) yourself.

        While func runs, anything printed goes to the debugger instead of
        breaking the JSON. If func raises, Alfred shows the error as the
        only result, with the traceback in large type (Cmd+L) and copied
        by Cmd+C.

        Returns:
            func, unchanged
        """
        real_stdout, sys.stdout = sys.stdout, sys.stderr
        try:
            func(self)
        except Exception as error:
            self._fail(error)
        finally:
            sys.stdout = real_stdout
        self.send_feedback()
        return func

    def cached_data(
        self,
        key: str,
        func: Callable[[], Any],
        max_age: int = 60
    ) -> Any:
        """Get cached data or regenerate and cache.

        For caching part of the work, such as one slow API call. To cache
        the whole result list, cache_seconds lets Alfred do it instead.

        Args:
            key: Cache key (unique identifier for this data)
            func: Function to call if cache is stale (no arguments)
            max_age: Maximum age in seconds (default: 60)

        Returns:
            Cached data if fresh, otherwise calls func() and caches result
        """
        data = self.cache.get(key, max_age)
        if data is not None:
            return data
        data = func()
        self.cache.set(key, data)
        return data

    def to_dict(self) -> Dict[str, Any]:
        """The Script Filter JSON as a dict, without sending it."""
        items = self.items
        if not items and self.empty is not None:
            empty = self.empty
            if isinstance(empty, str):
                empty = Item(empty, valid=False, icon=ICON_WARNING)
            items = [empty]

        output_items = []
        for item in items:
            data = item.to_dict()
            if self.uid_from_arg and not item.uid and isinstance(item.arg, str) and item.arg:
                data["uid"] = item.arg
            output_items.append(data)

        output: Dict[str, Any] = {"items": output_items}
        if self.variables is not None:
            output["variables"] = self.variables
        if self.rerun is not None:
            if not 0.1 <= self.rerun <= 5.0:
                raise ValueError(f"rerun must be between 0.1 and 5.0 seconds, not {self.rerun}")
            output["rerun"] = self.rerun
        if self.skipknowledge:
            output["skipknowledge"] = True
        if self.cache_seconds is not None:
            if not 5 <= self.cache_seconds <= 86400:
                raise ValueError(
                    f"cache_seconds must be between 5 and 86400, not {self.cache_seconds}"
                )
            output["cache"] = {"seconds": self.cache_seconds}
            if self.loose_reload:
                output["cache"]["loosereload"] = True
        return output

    def to_json(self) -> str:
        """The Script Filter JSON as a string, without sending it."""
        return json.dumps(self.to_dict(), ensure_ascii=False)

    def send_feedback(self) -> None:
        """Send the results to Alfred. Only the first call sends anything.

        run() calls this for you.
        """
        if self._sent:
            self.log.warning("send_feedback() called again; ignored")
            return
        try:
            text = self.to_json()
        except Exception as error:
            # e.g. a value JSON can't hold, or an invalid rerun
            self._fail(error)
            text = json.dumps({"items": [item.to_dict() for item in self.items]})
        self._stdout.write(text)
        self._stdout.flush()
        self._sent = True

    def warn_empty(
        self,
        title: str,
        subtitle: str = "",
        icon: Optional[IconLike] = None
    ) -> Optional[Item]:
        """Add a warning item if no items have been added yet.

        Passing empty= to Workflow does the same without having to call
        this at the end.

        Returns:
            The created Item if no items existed, None otherwise
        """
        if self.items:
            return None
        return self.add_item(title, subtitle=subtitle, icon=icon or ICON_WARNING, valid=False)

    def _fail(self, error: Exception) -> None:
        """Replace the results with one item describing error."""
        details = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        self.log.error(details.rstrip())
        message = str(error) or type(error).__name__
        self.items = [Item(
            f"Error: {message}",
            subtitle=f"{type(error).__name__} · ⌘L for details, ⌘C to copy",
            valid=False,
            icon=ICON_ERROR,
            text_copy=details,
            text_largetype=details,
        )]


def _logger(env: AlfredEnvironment) -> logging.Logger:
    """A logger writing to stderr, which Alfred's debugger shows."""
    log = logging.getLogger(f"alfred_workflow3.{env.workflow_bundleid}")
    if not log.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        log.addHandler(handler)
        log.propagate = False
    log.setLevel(logging.DEBUG if env.debug else logging.INFO)
    return log
