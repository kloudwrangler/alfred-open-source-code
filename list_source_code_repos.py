#!/usr/bin/env python3
"""List the directories found in each of the configured source code directories.

SOURCE_CODE_DIR holds one directory per line.
"""
import sys
from pathlib import Path

# Vendored dependencies (see requirements.txt and `task deps`)
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

from alfred_workflow3 import Icon, Workflow  # noqa: E402

# uid_from_arg lets Alfred learn which repo you pick for a query
wf = Workflow(uid_from_arg=True, empty="No repositories found")


@wf.run
def main(wf):
    source_dirs = wf.config.paths("SOURCE_CODE_DIR")
    wf.log.debug("Source code directories: %s", source_dirs)
    if not source_dirs:
        wf.add_item(
            "No source code directories configured",
            subtitle="Add one per line in the workflow configuration",
            valid=False,
        )
        return

    # A set, so a directory listed twice doesn't show its repos twice
    repos = set()
    for source_dir in source_dirs:
        if source_dir.is_dir():
            repos.update(path for path in source_dir.iterdir() if path.is_dir())
        else:
            wf.add_item(
                "Source code directory not found",
                subtitle=f"Expected at: {source_dir}",
                valid=False,
            )

    # Sorted by name across all sources, then by path for same-named repos
    # Each modifier also needs a connection in info.plist to its action.
    # type "file" gives Alfred's file actions (→); skipcheck because these
    # were just listed. quicklookurl previews the folder with Shift.
    for repo in sorted(repos, key=lambda path: (path.name.lower(), str(path))):
        (
            wf.add_item(
                repo.name,
                subtitle=repo,
                arg=repo,
                icon=Icon.FOLDER,
                type="file:skipcheck",
                quicklookurl=repo,
            )
            .add_mod("cmd", subtitle="Reveal in Finder")
            .add_mod("alt", subtitle="Copy path")
            .add_mod("ctrl", subtitle="Open in Ghostty")
            .add_mod("shift", subtitle="Open the repository's web page")
        )
