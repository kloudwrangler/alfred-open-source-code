#!/usr/bin/env python3
"""Open a repository's web page from its git remote.

Takes the repository's path as the only argument. SSH host aliases (such as
gh-personal) are resolved with `ssh -G`, which reads ~/.ssh/config the same
way git does. Prints a message only when the page can't be opened; the
workflow shows it as a notification.

Works for hosts whose web page is https://<host>/<owner>/<repo>: GitHub,
GitHub Enterprise, GitLab and Bitbucket Cloud. Not for Bitbucket Server.
"""
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional

# SSH hosts whose website lives at another name
WEB_HOSTS = {
    "ssh.bitbucket.org": "bitbucket.org",
    "altssh.bitbucket.org": "bitbucket.org",
    "ssh.github.com": "github.com",
    "altssh.gitlab.com": "gitlab.com",
}

# ssh://[user@]host[:port]/path, or http(s)://[user[:pass]@]host[:port]/path
URL_REMOTE = re.compile(r"^(?P<scheme>ssh|git|https?)://(?:[^@/]+@)?(?P<host>[^:/]+)(?::\d+)?/(?P<path>.+)$")
# [user@]host:path, git's short SSH form
SCP_REMOTE = re.compile(r"^(?:[^@/]+@)?(?P<host>[^:/]+):(?P<path>[^/].*)$")


def run(*command: str) -> Optional[str]:
    """Run a command and return its output, or None if it fails."""
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def remote_url(repo: Path) -> Optional[str]:
    """The URL of the origin remote, or of the first remote if there's no origin."""
    url = run("git", "-C", str(repo), "remote", "get-url", "origin")
    if url:
        return url
    remotes = run("git", "-C", str(repo), "remote")
    if remotes:
        return run("git", "-C", str(repo), "remote", "get-url", remotes.splitlines()[0])
    return None


def ssh_hostname(alias: str) -> str:
    """The real host behind an SSH alias, from ~/.ssh/config."""
    for line in (run("ssh", "-G", alias) or "").splitlines():
        key, _, value = line.partition(" ")
        if key == "hostname" and value:
            return value
    return alias


def web_url(remote: str) -> Optional[str]:
    """The web page for a git remote URL, or None if it isn't recognised."""
    match = URL_REMOTE.match(remote)
    if match:
        host, path = match["host"], match["path"]
        if match["scheme"] in ("ssh", "git"):
            host = ssh_hostname(host)
    else:
        match = SCP_REMOTE.match(remote)
        if not match:
            return None
        host, path = ssh_hostname(match["host"]), match["path"]

    host = WEB_HOSTS.get(host.lower(), host)
    # Git hosts accept owner//repo in a remote; their websites don't
    path = re.sub(r"/{2,}", "/", path).strip("/")
    if path.endswith(".git"):
        path = path[: -len(".git")]
    return f"https://{host}/{path}" if path else None


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    remote = remote_url(repo)
    if not remote:
        print(f"No git remote in {repo.name}")
        return 0
    url = web_url(remote)
    if not url:
        print(f"Can't make a web address from {remote}")
        return 0
    if run("open", url) is None:
        print(f"Couldn't open {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
