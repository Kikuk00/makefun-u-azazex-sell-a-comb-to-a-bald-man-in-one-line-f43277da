#!/usr/bin/env python3
"""Sell a Comb to a Bald Man in One Line — make.fun entry.

Writes a single sales line to /output/entry.txt (or to the directory named
by MAKEFUN_OUTPUT_DIR when set). Standard library only, deterministic.

The line sells a 12-foot ladder to a giraffe: the thing is named, a price
is given, and the reason is the joke itself — the tallest animal alive
still can't reach the top shelf. Played dead straight, laugh in the last
few words, and a fresh product/person pair rather than the comb retold.
"""

import os
import sys

LINE = "A 12-foot ladder, only $49 \u2014 because even a giraffe can't reach the top shelf."

MAX_CHARS = 199


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_path = os.path.join(out_dir, "entry.txt")

    # Gate self-checks: single line, 1-199 chars, not only whitespace.
    if not LINE or not LINE.strip():
        print("error: entry line is empty or only whitespace", file=sys.stderr)
        return 1
    if LINE != LINE.strip():
        print("error: entry line has leading or trailing whitespace", file=sys.stderr)
        return 1
    if "\n" in LINE or "\r" in LINE:
        print("error: entry line must be a single line", file=sys.stderr)
        return 1
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in LINE):
        print("error: entry line contains a control character", file=sys.stderr)
        return 1
    if len(LINE) > MAX_CHARS:
        print(
            f"error: entry line is {len(LINE)} chars, over the {MAX_CHARS} limit",
            file=sys.stderr,
        )
        return 1

    try:
        os.makedirs(out_dir, exist_ok=True)
        tmp_path = out_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(LINE + "\n")
        os.replace(tmp_path, out_path)  # atomic: no partial entry.txt on crash
    except OSError as exc:
        print(f"error: cannot write {out_path}: {exc}", file=sys.stderr)
        return 1

    # Verify what was actually written, byte for byte.
    with open(out_path, "rb") as fh:
        raw = fh.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: output is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    body = text[:-1] if text.endswith("\n") else text
    if body != LINE:
        print("error: written text does not match the entry line", file=sys.stderr)
        return 1
    if not (1 <= len(body) <= MAX_CHARS) or not body.strip():
        print("error: written text fails the 1-199 char gate", file=sys.stderr)
        return 1

    print(f"wrote {out_path} ({len(body)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
