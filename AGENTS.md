# AGENTS.md - //agents

This file leads you to important agent-specific resources for working on AOSP.

You MUST normally load these before doing anything related with AOSP.

This file is part of the `agents` git repository.

## Location

The `agents` git repository should be relative to AOSP source tree root.

If this file was accessed from outside of that git repository, it might be a symlink which points to that git repository.

If you cannot locate AOSP source tree root, then it could be the user working on only the agent-specific resources on their workstation, which is fine.

## What does this repository have

AOSP project wide agent skills in `skills/` subdirectory.

You MUST load the skill named `general` from there, in all cases of working in the AOSP source tree containing this repository.

Before modifying the agent skills, you MUST read the `AGENTS.md` file at the skills root directory first.
