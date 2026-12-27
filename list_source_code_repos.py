#!/usr/bin/env python3
"""List the git repositories under the ghq root, plus any extra directories.

GHQ_ROOT is searched for git repositories at any depth, up to MAX_DEPTH.
SOURCE_CODE_DIR is optional and holds one directory per line. Every folder
directly inside each one is listed, whether or not it's a git repository.
"""
import os
import sys
from pathlib import Path

# Vendored dependencies (see requirements.txt and `task deps`)
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

from alfred_workflow3 import Icon, Workflow  # noqa: E402

# uid_from_arg lets Alfred learn which repo you pick for a query
wf = Workflow(uid_from_arg=True, empty="No repositories found")

# ghq uses host/owner/repo (3), and GitLab subgroups add more levels
MAX_DEPTH = 6


def find_repos(root):
    """Yield each git repository under root, without looking inside it."""
    for folder, subfolders, files in os.walk(root):
        path = Path(folder)
        depth = len(path.relative_to(root).parts)
        # .git is a file in worktrees and submodules
        if depth and (".git" in subfolders or ".git" in files):
            yield path
            subfolders.clear()
        elif depth >= MAX_DEPTH:
            subfolders.clear()
        else:
            subfolders[:] = [name for name in subfolders if not name.startswith(".")]


@wf.run
def main(wf):
    ghq_root = wf.config.path("GHQ_ROOT")
    source_dirs = wf.config.paths("SOURCE_CODE_DIR")
    terminal = wf.config.get("TERMINAL_APP", "Terminal")
    wf.log.debug("ghq root: %s, extra directories: %s", ghq_root, source_dirs)
    if not ghq_root and not source_dirs:
        wf.add_item(
            "No source code directories configured",
            subtitle="Set the ghq root in the workflow configuration",
            valid=False,
        )
        return

    # A set, so a directory listed twice doesn't show its repos twice
    repos = set()
    if ghq_root:
        if ghq_root.is_dir():
            repos.update(find_repos(ghq_root))
        else:
            wf.add_item(
                "ghq root not found",
                subtitle=f"Expected at: {ghq_root}",
                valid=False,
            )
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
            .add_mod("ctrl", subtitle=f"Open in {terminal}")
            .add_mod("shift", subtitle="Open the repository's web page")
        )
