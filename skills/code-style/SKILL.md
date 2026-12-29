---
name: code-style
description: Code style for AOSP source tree. Use when writing, editing, formatting, or reviewing code, comments, license headers, Android.bp, Makefiles, SELinux policy, or resource overlays (static or RRO).
---

# Code style

The component's agent instructions and the surrounding file win over this skill.

## Match the file

- Copy naming, indent, braces, and include order from the file you are editing.
- On files that already keep lines and sections in alphabetical order, keep that order.
- Change only what the task needs. Do not reformat unrelated files or lines.
- For an imported/upstream file, run the formatter on it unmodified first. If that already diffs, match the existing style by hand.

## Languages

C++:

- Google C++ Style Guide names: `CamelCase` types and functions, `snake_case_` members, `kCamelCase` constants.
- No exceptions. Report errors with the API's type (`ndk::ScopedAStatus`, `status_t`, `std::optional`, ...).
- Prefer the C++ standard library and `libbase` (`android-base`) over raw C for logging, properties, parsing, and fds (`unique_fd`).

Rust: `Result`/`Option`; no `panic!()` on recoverable errors.

Apps: Kotlin for new app code. User-visible text is a string resource (whole sentence, `xliff:g`, plurals), never assembled in code.

## Language

Write all comments, documentation, commit messages, and other human-readable text in English only.

## Comments

Comment why, not what. Skip anything the names and types already say.

Longer comments are for quirks, locking or ordering, invariants, and workarounds.

Public-API doc comments only when the signature is not the contract. Design that spans a component goes in `AGENTS.md` or `README.md`.

Section labels are short noun phrases (`# Audio`). Put the explanation in comments under the label.

## Comments above overlaid resources come from the original file

In a resource overlay, static or RRO, copy the comment above each resource from the file that
defines that resource. This applies to every resource type, such as `bool`, `integer`, `string`,
`dimen`, and arrays.

Copy it verbatim. Do not shorten it, reword it, or replace it with the reason for the new value.
If the original has no comment, do not make one up.

The original is in the `res/values*/` of the package that the overlay targets,
for example `frameworks/base/core/res/res/values/config.xml` for `android`.

## Headers

Don't modify the copyright/license header for imported source files, even if it has none.

Copy the copyright/license header from an existing file in the same directory.

If this is the first file, use SPDX with this project's copyright holder:

```
SPDX-FileCopyrightText: <copyright holder>
SPDX-License-Identifier: Apache-2.0
```

`<copyright holder>` should not contain copyright year.

Wrap those two lines in the file's comment syntax: `//` for `Android.bp`, `/* */` for source, `<!-- -->` for XML (after the XML declaration if any).

Keep one empty comment line before and after the copyright text. Lines with only the opening and closing comment tags count as empty lines for spacing purposes.

If siblings use the long `Copyright (C)` Apache-2.0 header, copy that form instead.

## Formatters

Run on the files you touched:

- C++: `clang-format -i --style=file <files>` uses the project's `.clang-format`. Canonical styles are `build/soong/scripts/system-clang-format` (4-space, most platform and HAL code) and `build/soong/scripts/system-clang-format-2` (2-space). If there is no project file, pass `--style=file:<one of those>` matching nearby indent. Use `prebuilts/clang/host/linux-x86/clang-r*/bin/clang-format` when the host binary is missing or too old.
- Rust: `rustfmt <files>` with the project's `rustfmt.toml` if present
- Kotlin: `java -jar prebuilts/build-tools/common/framework/ktfmt.jar --kotlinlang-style <files>`
- `Android.bp`: `out/host/linux-x86/bin/bpfmt -w <files>` (host build output; if it is missing, skip and say so)

Do not search the tree for other formatters.

## Update README and AGENTS.md in the same change

If behavior, properties, ABI, or invariants change, update the relevant `README.md` and `AGENTS.md` in the same change.

Committed files contain no host paths, user names, or local `lunch`/`breakfast` targets.
