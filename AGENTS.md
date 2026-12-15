# AGENTS.md - //agents

This file leads you to important agent-specific resources for working on AOSP.

You MUST normally load these before doing anything related to AOSP.

This file is part of the `agents` git repository.

## Location

The `agents` git repository should be relative to the AOSP source tree root.

If this file was accessed from outside of that git repository, it might be a symlink that points to that git repository.

If you cannot locate the AOSP source tree root, the user may be working only on the agent-specific resources on their workstation, which is fine.

## What does this repository have

AOSP project-wide agent skills in the `skills/` subdirectory.

## Which agent skills from this repository you MUST load

- Load in all cases: `general`.
- Load if they exist: every skill whose name begins with `user-`. Those hold the user's own preferences.
- Load every skill that is more or less relevant to the task, even if its description does not plainly say what to do, or does not directly match your current understanding of the task. For example, a skill mapping where components live in the tree is relevant to any task that involves finding code.

## Read skills as project documentation

If skills are not auto-invoked or you would only skim them, open the relevant `SKILL.md` files and read them in full as project documentation, the same way you read this file. Do not skim sections or cap the read.

## Maintaining the skills

Before modifying the agent skills, you MUST read the `AGENTS.md` file at the skills root directory first.
