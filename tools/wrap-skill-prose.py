#!/usr/bin/env python3
"""Wrap skill prose at 100 characters.

Rules live in skills/AGENTS.md, under "Wrap skill prose at 100 characters".
Headings, table rows, fenced code, URLs, and backtick spans stay on one line.
A backtick span longer than 100 characters is left unbroken.
"""

import argparse
import re
import sys
from pathlib import Path

WIDTH = 100
ATOM = re.compile(r'"[^"]+"|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]*`|https?://\S+|\S+')
ABBREV_END = ("e.g.", "i.e.", "etc.")
CONJ = {"and", "or", "so", "then", "but"}
LIST_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s+")
GLUE = re.compile(r"^[,.;:!?)\]]+")


def is_sentence_end(tok: str) -> bool:
    core = tok.rstrip("\"'`*)")
    if any(core.endswith(abbrev) for abbrev in ABBREV_END):
        return False
    if core.endswith("!") or core.endswith("?"):
        return True
    if not core.endswith("."):
        return False
    prev = core[-2] if len(core) > 1 else ""
    return prev.isalpha()


def is_semi(tok: str) -> bool:
    return tok.rstrip("\"'`*)").endswith(";")


def is_comma(tok: str) -> bool:
    return tok.rstrip("\"'`*)").endswith(",")


def is_conj(tok: str) -> bool:
    return tok.lower().strip(".,;:") in CONJ


def join_tokens(toks: list[str]) -> str:
    if not toks:
        return ""
    parts = [toks[0]]
    for tok in toks[1:]:
        if GLUE.match(tok):
            parts.append(tok)
        else:
            parts.append(" " + tok)
    return "".join(parts)


def wrap_tokens(toks: list[str], width: int) -> list[str]:
    lines = []
    i = 0
    n = len(toks)
    while i < n:
        if len(toks[i]) > width:
            lines.append(toks[i])
            i += 1
            continue
        acc = 0
        last_any = None
        j = i
        while j < n:
            piece = toks[j] if j == i or GLUE.match(toks[j]) else " " + toks[j]
            if acc + len(piece) > width:
                break
            acc += len(piece)
            last_any = j
            j += 1
        if j == n:
            lines.append(join_tokens(toks[i:]))
            break
        if last_any is None:
            lines.append(toks[i])
            i += 1
            continue
        end = clause_end(toks, i, last_any, width)
        lines.append(join_tokens(toks[i:end + 1]))
        i = end + 1
    return lines


def clause_end(toks: list[str], start: int, last_any: int, width: int) -> int:
    """Rightmost sentence end, else a clause break in the second half of the line."""
    sentence = None
    for k in range(last_any, start - 1, -1):
        if is_sentence_end(toks[k]):
            sentence = k
            break
    if sentence is not None:
        return sentence

    clause = None
    for k in range(last_any, start - 1, -1):
        if is_semi(toks[k]) or is_comma(toks[k]):
            clause = k
            break
        if is_conj(toks[k]) and k > start:
            clause = k - 1
            break
    if clause is None:
        return last_any
    if len(join_tokens(toks[start:clause + 1])) < width // 2:
        return last_any
    return clause


def wrap_line(line: str) -> list[str]:
    if len(line) <= WIDTH:
        return [line]
    if line.startswith("#") or line.startswith("|") or line.startswith("```"):
        return [line]
    match = LIST_RE.match(line)
    if match:
        prefix = match.group(0)
        body = line[len(prefix):]
        indent = " " * len(prefix)
        text_width = WIDTH - len(prefix)
    else:
        prefix = ""
        indent = ""
        body = line
        text_width = WIDTH
    if text_width < 20:
        text_width = WIDTH
        indent = ""
    parts = wrap_tokens(ATOM.findall(body), text_width)
    if not parts:
        return [line]
    out = [prefix + parts[0]]
    out.extend(indent + part for part in parts[1:])
    return out


def wrap_text(text: str) -> str:
    lines = text.splitlines()
    out = []
    i = 0
    if lines and lines[0].strip() == "---":
        out.append(lines[0])
        i = 1
        while i < len(lines):
            out.append(lines[i])
            if lines[i].strip() == "---":
                i += 1
                break
            i += 1
    in_fence = False
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            in_fence = not in_fence
            out.append(line)
            i += 1
            continue
        if in_fence:
            out.append(line)
            i += 1
            continue
        out.extend(wrap_line(line))
        i += 1
    return "\n".join(out) + "\n"


def wrap_file(path: Path) -> bool:
    original = path.read_text()
    wrapped = wrap_text(original)
    if wrapped == original:
        return False
    path.write_text(wrapped)
    return True


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="Markdown files to wrap")
    args = parser.parse_args(argv)
    changed = 0
    for path in args.paths:
        if wrap_file(path):
            changed += 1
            print(path)
    return 0 if changed or args.paths else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
