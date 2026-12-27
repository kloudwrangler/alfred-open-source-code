# Open Source Code

An Alfred workflow that lists your [ghq](https://github.com/x-motemen/ghq) repositories and opens the one you pick in your editor.

Type `src`, then part of a repository's name. Alfred learns which repository you pick for a query and ranks it first next time.

| Key | Action |
| --- | --- |
| Enter | Open in your editor (VS Code by default) |
| ⌘ Enter | Reveal in Finder |
| ⌥ Enter | Copy the path |
| ⌃ Enter | Open in your terminal app |
| ⇧ Enter | Open the repository's web page |
| → | Alfred's file actions |
| ⇧ | Quick Look |

⇧ Enter works out the web page from the repository's git remote. See [Web pages](#web-pages) for which hosts it supports.

## Install

### With git (recommended)

Clone the repository with ghq, then link it into Alfred's workflows folder. These commands find the folder even when your Alfred preferences live somewhere other than the default:

```sh
ghq get https://github.com/kloudwrangler/alfred-open-source-code.git
PREFS="$(defaults read com.runningwithcrayons.Alfred-Preferences syncfolder 2>/dev/null || echo "$HOME/Library/Application Support/Alfred")"
ln -s "$(ghq list --full-path --exact kloudwrangler/alfred-open-source-code)" \
  "${PREFS/#\~/$HOME}/Alfred.alfredpreferences/workflows/user.workflow.open-source-code"
```

The clone is the only copy, so changes made there or in Alfred's editor are the same files. If the workflow doesn't appear, restart Alfred. Python packages need no install, because they're committed in `lib/`. The only requirement is Python 3 at `/usr/bin/python3`, which comes with Apple's Command Line Tools (`xcode-select --install`).

### Without git

Download the `.alfredworkflow` file from the [latest release](https://github.com/kloudwrangler/alfred-open-source-code/releases/latest) and double-click it.

> **Don't do this on a Mac where the workflow is a git clone.** Importing can replace the link, or the files in your clone.

## Configure

In Alfred Preferences, select the workflow and click **Configure Workflow**. `~` is allowed in both folder settings.

| Setting | What it does |
| --- | --- |
| **ghq Root** | Lists every git repository under this folder, including ones in GitLab subgroups. The default is `~/dev`. Use the folder that `ghq root` prints. |
| **Extra Directories** | Optional, one folder per line. Lists every folder directly inside each one, even if it isn't a git repository. |
| **Editor App** | The app that Enter opens a repository in, by name or full path, such as `Cursor` or `Zed`. The default is `Visual Studio Code`. |
| **Terminal App** | The app that ⌃ Enter opens a repository in, by name, such as `Ghostty` or `iTerm`. The default is `Terminal`. The app must be able to open a folder (`open -a <app> <folder>`). |

The workflow reads the folders itself, so it doesn't need the `ghq` command.

Alfred stores these values in `prefs.plist`, which git ignores, so each Mac keeps its own folders.

### Hotkey

A hotkey that opens `src` is optional, and none is set by default. To add one, open the workflow in Alfred Preferences, double-click the **Hotkey** block and press the keys you want.

Alfred saves the hotkey in `info.plist`, not `prefs.plist`. In a git clone it shows up as a local change, so don't commit it unless you want it on every Mac.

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
| git | `git pull` in the clone, or `git checkout vX.Y.Z` to pin a version |
| A release | Double-click the newer `.alfredworkflow` file. Alfred keeps your configuration. |

The bundle ID changed after v0.2.0. If you installed v0.2.0 or earlier from a release, Alfred adds the newer version as a separate workflow. Copy your settings across, then delete the old one.

## Develop

Change the workflow in Alfred Preferences or in this folder, then commit and push. Alfred edits `info.plist` whenever you change the workflow in its editor, even when you only move an object, so expect diffs there.

### Dependencies

Python packages are listed in `requirements.txt` and vendored into `lib/`, which is committed. The script adds `lib/` to Python's path before importing anything from it.

To change a dependency, for example to move to a new `alfred_workflow3` tag, edit `requirements.txt` and run:

```sh
task deps
```

`task deps` installs with `/usr/bin/python3`, so packages are resolved for the Python Alfred uses. It runs pip from a throwaway `.venv/`, because the pip that comes with Apple's Python can't build pyproject-based packages. `alfred_workflow3` is in a private repository, so this only works with access to it. Using the workflow doesn't need it, because `lib/` includes a copy.

### Release

```sh
task release VERSION=0.0.2
```

The tree must be clean and on `main`. The task then:

1. Sets the version in `info.plist` and commits it.
2. Tags `v0.0.2` and pushes `main` and the tag.
3. Builds `dist/open-source-code-0.0.2.alfredworkflow` from the committed tree and publishes it as a GitHub release.

To build the `.alfredworkflow` file without releasing, run `task build`. It leaves out the development files listed in `.gitattributes`.

## License

[MIT](LICENSE). This also covers the copy of `alfred_workflow3` in `lib/`.
