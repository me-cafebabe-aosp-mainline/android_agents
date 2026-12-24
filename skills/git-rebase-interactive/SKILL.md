---
name: git-rebase-interactive
description: >-
  Drive `git rebase -i` without a TTY editor: rewrite the todo list,
  stop on `edit`, amend with a prepared message, and continue or abort.
  Use when the user asks to modify commit history, amend an older
  commit, squash, drop, reorder, split, or reword commits.
---

# Interactive git rebase

Rewrite local commit history with `git rebase -i`.
`general` allows that when the user wants the history modified.
Commit messages stay under `git-commit-style`.
Do not rewrite a commit that is already pushed unless the user asks.
Do not force-push unless the user asks.

## Drive the rebase without a TTY editor

An agent session usually cannot answer an interactive editor.
Start the rebase with `GIT_SEQUENCE_EDITOR` set to a command that
rewrites the todo file, and with `GIT_EDITOR=true` so a later
`reword` or `continue` does not open an editor.

`GIT_SEQUENCE_EDITOR` is invoked with the todo file path.
Rewrite that file, then let git read it.

Keep a note of the original `HEAD` before starting, so a failed
rebase can be recovered from the reflog.

The working tree must be clean, or the rebase refuses to start.

## Todo commands

Each todo line is a command, a commit, and the subject.

- `pick`: keep the commit
- `reword`: keep the tree, replace the message
- `edit`: stop so the commit can be changed
- `squash`: fold into the previous commit and edit the combined message
- `fixup`: fold into the previous commit and keep that message
- `drop`: omit the commit
- reorder lines to reorder commits

Use `edit` only for a commit whose tree or message you will change
in that stop. Use `fixup` when a later commit exists only to correct
an earlier one. Use `drop` when the user asked to remove a commit.

The upstream argument is the parent of the oldest commit to rewrite:
`git rebase -i <parent>`.

## When the rebase stops on edit

Change the files, then amend with a prepared message:

```
git add <paths>
git commit --amend -F - <<'EOF'
<subject>

<body>
EOF
```

Then `GIT_EDITOR=true git rebase --continue`.

If the amend needs no file change and only a new message, amend
and continue the same way.

## Conflicts, abort, and the finished history

On a conflict, resolve it, `git add` the paths, and continue.
`git rebase --skip` drops the current commit.
`git rebase --abort` restores the branch to the state before the rebase.

When the rebase finishes, check `git status` and `git log`.
Do not leave a rebase in progress.
