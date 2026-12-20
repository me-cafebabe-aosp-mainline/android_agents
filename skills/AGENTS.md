# AGENTS.md - //agents/skills

## Design principles

- Prefer telling the persistent concepts and the overall picture rather than actual steps,
  because AOSP behavior changes often.

## Rules of maintaining agent skills in this directory

- Commit every changes in respective commits, don't do multiple unrelated things in one single
  commit.
- Skills with `user-` prefix are defined by the user, covered by `.gitignore`
  and not intentionally part of this repository.
- Follow common best practices for the `description` field in the skill header.
  There is no need to see how the existing skills do it.
- Follow the `git-commit-style` skill.
- Keep it readable and maintainable for human developers.
- Keep each skill reasonably small and tidy.
- Name each section heading after the rule, decision, or lookup key it contains.
  Agents pick sections from the heading and skip a name that does not say why the section matters.
  A generic label (`Docs`, `History`, `Other commands`, `Frequent path`) hides a prohibition.
  A name that is the thing being looked up (`payload.bin`, `Glossary`) is fine.
  Do not nest a required rule under a parent heading whose name is only a category.
- Write paragraphs in ASCII only.
  Code snippets and other quoted text may keep non-ASCII when that is part of the quoted original.
- Write all comments, documentation, explanations, commit messages,
  and other human-readable text in English only.
  This applies to every file in this skill series and to the code
  and device trees these skills guide.
- State the mechanism that covers every case of that kind.
  A device, SoC, path, architecture, or error from the task you just hit is an example of that
  mechanism. Do not write that one situation as the rule.
- Never mention paths specific to a build host in the skills.

## Wrap skill prose at 100 characters

Wrap every paragraph and list item at 100 characters.

Break at a space. Keep a whole sentence on the line when it fits.
When the sentence runs past 100 characters, break at the rightmost comma,
semicolon, or `and` / `or` / `so` / `then` that still fits.
If that break falls in the first half of the line, break at the last space instead.

A wrapped list item keeps its marker on the first line.
Indent the following lines with the text of that item.

Leave headings, table rows, and fenced code on one line.
Leave a URL or a backtick span unbroken.
A backtick span longer than 100 characters stays on one line by itself.

Commit messages stay at 72 characters (`git-commit-style`).
Wrap the folded `description` lines at 100 characters too.

`tools/wrap-skill-prose.py` wraps files this way.
