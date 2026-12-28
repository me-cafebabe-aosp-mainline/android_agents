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

## Do NOT continue with the given task when these conditions are unmet

Do NOT continue with the given task until you fully read and aware of the skills, and until you follow the other instructions, said in the section "Which agent skills from this repository you MUST load" below.

## Which agent skills from this repository you MUST load

You MUST load these agent skills from this repository:

- Load in all cases: `general`. Read its "The agent skill series" section in all cases.
- Load if they exist: every skill whose name begins with `user-`. Those hold the user's own preferences.
- Load every skill that is more or less relevant to the task, even if it does not plainly say what to do, or does not directly match your current understanding of the task. For example, a skill mapping where components live in the tree is relevant to any task that involves finding code.
- Load every skill whose name or description contains important noun keywords from your task.

Gather the information you need from these skills first; prefer that over discovering it yourself.

If you would only skim these skills, open the relevant `SKILL.md` files and read them in full as project documentation, the same way you read this file. Do not skim sections or cap the read (for example, setting `limit:`).

There is no need to reload the skills which you already remember its full content.

## Maintaining the skills

Before modifying the agent skills, you MUST read the `AGENTS.md` file at the skills root directory first.
