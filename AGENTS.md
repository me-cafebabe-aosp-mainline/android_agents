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

You MUST load the skill named `general` from there, in all cases of working in the AOSP source tree containing this repository.

## Read skills as project documentation

If skills are not auto-invoked or you would only skim them, open the relevant `SKILL.md` files and read them in full as project documentation, the same way you read this file. Do not skim sections or cap the read.

## Maintaining the skills

Before modifying the agent skills, you MUST read the `AGENTS.md` file at the skills root directory first.
