---
name: repositories-management
description: Download and manage git repositories in an AOSP source tree. Use when running repo init or sync, adding or removing projects, local manifests, roomservice, or resetting checkouts.
---

# Repositories management

An AOSP source tree is a forest of git repositories driven by Google's `repo` tool (`https://gerrit.googlesource.com/git-repo`). After `repo init`, the tool lives in `.repo/repo`. Use `repo help` and `.repo/repo/docs/` (especially `manifest-format.md`) for commands and XML not covered here.

Not every directory is a `repo` project: some paths are `linkfile`s from another project, and some git clones were added by hand.

## Do not search .repo/projects or edit manifest.xml

Do not recursively search `.repo/projects` or `.repo/project-objects`. They are huge. Do not edit `.repo/manifest.xml`; repo regenerates it.

## Where the manifests live

| Path | Role |
|------|------|
| `.repo/manifests/` | Clone of the distro manifest git (`default.xml`, `snippets/`, README) |
| `.repo/manifest.xml` | Generated wrapper; usually `<include name="default.xml" />` |
| `.repo/local_manifests/*.xml` | Local overlay, merged on every sync |

The distro's manifest URL and branch are in `.repo/manifests/` README and in `<remote>` / `<default>` of `default.xml`.

## Download a tree

Need on the order of a few hundred GB free. Install the `repo` launcher, set `git` `user.name` / `user.email`, and run `git lfs install`.

Manifest URL and branch come from the distro wiki or README.
AOSP: `https://android.googlesource.com/platform/manifest`.
LineageOS 24.0: `https://github.com/LineageOS/android.git` branch `lineage-24.0`.
If behind an internet firewall, follow the `work-behind-internet-firewall` skill.

```
repo init -u <manifest URL> -b <branch> --git-lfs --no-clone-bundle
repo sync
```

`--git-lfs` is required for projects that use Git LFS (WebView). `--no-clone-bundle` skips broken HTTP clone bundles.

Many manifests already set `sync-c` and `sync-j` on `<default>`. Do not add extra `repo sync` flags unless the distro README says to.

Later updates are the same `repo sync`. That can discard uncommitted work; confirm with the user first.

Rerun `repo init -u <URL>` to change the manifest URL. Some remotes use `fetch=".."` and follow that URL; read `<remote fetch=` in `.repo/manifests/default.xml`. Keep local commits on `.repo/manifests`.

Sync only some projects with `repo sync <path> [<path>...]`.

`--force-sync` overwrites a git directory that must point somewhere else. Destructive; ask first.

`--groups` on `repo init` includes or excludes project groups. `--mirror`, `--reference`, `--partial-clone`, and `--no-tags` exist; use them only when the distro or the user asks. Behind a firewall, `--reference` is in `work-behind-internet-firewall`.

## Add or replace a project

Put a file in `.repo/local_manifests/`. Every `*.xml` there is merged.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<manifest>
  <project path="device/foo/bar" name="<git name on the remote>" />
</manifest>
```

`path` is the tree path. `name` is the git name on the remote. `remote` and `revision` inherit `<default>` unless set. Extra remotes go in the same file as `<remote name="..." fetch="..." />`.

To drop a main-manifest project and optionally put another at that path:

```xml
<remove-project name="platform/foo" />
<project path="foo" name="myfork/foo" />
```

Then `repo sync <path>`.

Do not edit `.repo/manifests/` for a one-machine overlay; it is overwritten on sync.

## LineageOS roomservice

LineageOS adds `vendor/lineage/build/tools/roomservice.py`. Its `lunch` runs it to find the device repository, read `lineage.dependencies` next to it, write `.repo/local_manifests/roomservice.xml`, and `repo sync` those paths. The file's shape is in `device-tree-structure`.

Optional `branch`, `remote`, or `"type": "kernel"` (includes a kernel snippet from `snippets/`). Other distros have similar helpers; without one, write a local manifest by hand.

## Work inside one git repo

`git rev-parse --show-toplevel` is the project root. `.git` is often a symlink into `.repo/projects/`.

Use ordinary git from there. The `commit-msg` hook repo installs adds `Change-Id`. Follow `git-commit-style`.

`repo start <branch> [<path>]` creates a topic branch. `repo upload` pushes to the remote's `review` host (Gerrit). Distro-specific Gerrit setup belongs in that community skill.

## Do not reset a tree without asking

`repo sync -d` and `repo forall -c 'git reset --hard'` reset to the manifest revision. Destructive; ask first.

## repo status, list, and forall

- `repo status` / `repo diff` -- dirty projects
- `repo list` -- path <-> name
- `repo forall -c '<cmd>'` -- run a command in every project
- Hand-added git clones are invisible to `repo` until a local manifest lists them
