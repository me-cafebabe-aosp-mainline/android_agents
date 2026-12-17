---
name: git-commit-style
description: Git commit message style for AOSP source tree. Use when creating, amending, splitting, or reviewing commits, or when writing a commit message.
---

# Git commit style

The component's agent instructions and the majority of `git log` in that repo win over this skill.

Write the subject, body, and trailers in English only.

Wrap every paragraph at 72 characters. Do not wrap code snippets, URLs, or other text that must stay one line.

## Subject

```
<repository short name>: <area>: <imperative summary>
```

`<repository short name>` is the shortest path that still names the repository, for example `mainline/common`, `<platform>-common`, or `<device>`. Use this field for device-tree repositories, and for other repositories whose commits already include it. Omit it otherwise.

`<area>` is the shortest path that still names the component. Take the prefix from that directory's agent instructions and from the majority of commits in the same repo. Do not invent abbreviations.

One logical change per commit. Split unrelated edits.

## Body

Why first, then what. Every sentence should tell the reader something the diff does not.

- Start with the problem or constraint, not a walkthrough of the patch.
- Keep history and consequences when they explain the change.
- Tell the state of testing or verification if it's a behavioral change affecting multiple users.
- One idea per sentence. Short paragraphs, blank line between topics.
- Lists for parallel items.
- Do not justify obvious choices at length.
- Stay well under ~38 lines, excluding code snippets and trailers.

The message matches the diff: no extra claims, no missing behavior.

No host paths, user names, device serials, or other personal information in the message.

## Assisted-by

For every AI-assisted commit (not for cherry-picking), end with both, in this order:

```
Assisted-by: LLM
Assisted-by: <Agent>:<Model ID>
```

## Change-Id

Leave `Change-Id:` to the repo `commit-msg` hook.

Keep an existing `Change-Id` when amending and cherry-picking.

Do not invent one.

## Writing the commit

Write subject, body, and trailers as one block:

```
git commit -F - <<'EOF'
<area>: <imperative summary>

<body>

Assisted-by: LLM
Assisted-by: <Agent>:<Model ID>
EOF
```

Quote the heredoc delimiter (`<<'EOF'`) so backticks, `$`, and `!` stay literal. Then check `git log -1`.

## Do not amend a pushed commit

- Unpushed commit you authored: `git commit --amend -F -` is fine, same heredoc rule.
- Already pushed or merged: do not amend, rebase past it, or force-push. Land a new commit on top, and say in the body what the earlier commit missed.
- `fixup!` is only for local squash-before-push, not for merged history.
