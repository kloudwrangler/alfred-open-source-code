# Source Code

An Alfred workflow that lists the repositories in your source code folders and opens the one you pick in VS Code.

Type `src`, then part of a repository's name. Alfred learns which repository you pick for a query and ranks it first next time.

| Key | Action |
| --- | --- |
| Enter | Open in VS Code |
| ⌘ Enter | Reveal in Finder |
| ⌥ Enter | Copy the path |
| ⌃ Enter | Open in Ghostty |
| ⇧ Enter | Open the repository's web page |
| → | Alfred's file actions |
| ⇧ | Quick Look |

⇧ Enter works out the web page from the repository's git remote. See [Web pages](#web-pages) for which hosts it supports.

## Install

### With git (recommended)

Clone the repository into Alfred's workflows folder. This command finds the folder even when your Alfred preferences live somewhere other than the default:

```sh
PREFS="$(defaults read com.runningwithcrayons.Alfred-Preferences syncfolder 2>/dev/null || echo "$HOME/Library/Application Support/Alfred")"
git clone git@gh-personal:kloudwrangler/alfred-source-code.git \
  "${PREFS/#\~/$HOME}/Alfred.alfredpreferences/workflows/user.workflow.source-code"
```

Alfred picks the workflow up straight away. Python packages need no install, because they're committed in `lib/`. The only requirement is Python 3 at `/usr/bin/python3`, which comes with Apple's Command Line Tools (`xcode-select --install`).

### Without git

Download the `.alfredworkflow` file from the [latest release](https://github.com/kloudwrangler/alfred-source-code/releases/latest) and double-click it.

> **Don't do this on a Mac where the workflow is a git clone.** Importing replaces the workflow's folder, including `.git`.

## Configure

In Alfred Preferences, select the workflow and click **Configure Workflow**. Set **Source Code Directories** to one folder per line; `~` is allowed.

Alfred stores this value in `prefs.plist`, which git ignores, so each Mac keeps its own folders.

## Web pages

⇧ Enter opens the repository's page in your default browser. It builds the address from the git remote named `origin`, or from the first remote if there's no `origin`. Nothing needs to be configured.

### Supported hosts

It works with any host whose web page is `https://<host>/<owner>/<repo>`:

- GitHub and GitHub Enterprise
- GitLab, including self-hosted GitLab
- Bitbucket Cloud
- Gitea, Forgejo and other hosts that follow the same pattern

It isn't supported for:

- **Azure DevOps remotes over SSH** (`git@ssh.dev.azure.com:v3/...`). HTTPS remotes from Azure DevOps work.
- **Bitbucket Server and Bitbucket Data Center**, whose pages are at `/projects/<KEY>/repos/<repo>`. You get an address that doesn't exist.
- **AWS CodeCommit**, whose pages are in the AWS console.

### Remote formats

These remote formats are all recognised:

| Format | Example |
| --- | --- |
| Short SSH | `git@github.com:owner/repo.git` |
| SSH URL | `ssh://git@github.com/owner/repo.git` (a port such as `:7999` is ignored) |
| HTTPS | `https://github.com/owner/repo.git` (a user name before `@` is dropped) |

The `.git` ending, a trailing slash and repeated slashes (`owner//repo`) are removed.

### SSH host aliases

If a remote uses a host alias from `~/.ssh/config`, such as `git@gh-work:owner/repo.git`, the alias is replaced by that entry's `HostName`. This is the same `ssh -G` lookup that git uses, so a separate alias for each account works without extra setup:

```
Host gh-work
  HostName github.com
  IdentityFile ~/.ssh/id_work
```

A few SSH-only hostnames are mapped to their website: `ssh.bitbucket.org` and `altssh.bitbucket.org` to `bitbucket.org`, `ssh.github.com` to `github.com`, and `altssh.gitlab.com` to `gitlab.com`.

### When it can't open a page

If the folder isn't a git repository, has no remote, or has a remote that isn't a recognised format, Alfred shows a notification instead.

## Upgrade

| Installed with | How to upgrade |
| --- | --- |
| git | `git pull` in the workflow's folder, or `git checkout vX.Y.Z` to pin a version |
| A release | Double-click the newer `.alfredworkflow` file. Alfred keeps your configuration. |

## Develop

Change the workflow in Alfred Preferences or in this folder, then commit and push. Alfred edits `info.plist` whenever you change the workflow in its editor, even when you only move an object, so expect diffs there.

### Dependencies

Python packages are listed in `requirements.txt` and vendored into `lib/`, which is committed. The script adds `lib/` to Python's path before importing anything from it.

To change a dependency, for example to move to a new `alfred_workflow3` tag, edit `requirements.txt` and run:

```sh
task deps
```

`task deps` installs with `/usr/bin/python3`, so packages are resolved for the Python Alfred uses. It runs pip from a throwaway `.venv/`, because the pip that comes with Apple's Python can't build pyproject-based packages.

### Release

```sh
task release VERSION=0.0.2
```

The tree must be clean and on `main`. The task then:

1. Sets the version in `info.plist` and commits it.
2. Tags `v0.0.2` and pushes `main` and the tag.
3. Builds `dist/source-code-0.0.2.alfredworkflow` from the committed tree and publishes it as a GitHub release.

To build the `.alfredworkflow` file without releasing, run `task build`. It leaves out the development files listed in `.gitattributes`.
