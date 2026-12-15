#!/usr/bin/env python3
"""Emit the spreadsheet-formula entry and guard its shape.

The judged text lives in entry.txt beside this script: one
copy-paste formula, a worked example, when to reach for it and
an error checklist, all inside 1000 characters counting line
breaks. This script reads that file, refuses anything that
breaks the bounty shape, writes the text verbatim to the
output folder and prints it. It never edits the entry.

Standard library only, no network, no randomness, no clock:
two runs always produce exactly the same bytes.
"""

import os
import sys
from pathlib import Path

# Bounty limit: at most 1000 characters including line breaks.
# The single newline ending entry.txt is a file convention, not
# part of the entry, so it is not counted.
MAX_CHARS = 1000

# The four parts the brief demands, checked by their anchors:
# a formula line, the example table, the usage sentence and
# the checklist heading.
REQUIRED = ("=FILTER(", "A invoice | C paid", "Paste in E2", "Checklist:")


def load_entry() -> str:
    """Read entry.txt next to this script and return the entry.

    Resolving from __file__ rather than the working directory
    keeps behaviour identical wherever the runner invokes it.
    Exactly one trailing newline is dropped; anything beyond
    that stays in the entry and is caught by the checks.
    """
    here = Path(__file__).resolve().parent
    raw = (here / "entry.txt").read_text(encoding="utf-8")
    return raw[:-1] if raw.endswith("\n") else raw


def main() -> int:
    entry = load_entry()

    if not entry.strip():
        print("entry.txt is empty", file=sys.stderr)
        return 1

    # Carriage returns or padding would change what is judged,
    # so refuse them instead of tidying the text into a
    # different entry.
    if "\r" in entry or entry != entry.strip():
        print("entry has carriage returns or padding", file=sys.stderr)
        return 1

    # Fail with both numbers shown: cutting the text to fit
    # would amputate the checklist at the end.
    if len(entry) > MAX_CHARS:
        print(
            f"entry has {len(entry)} characters, limit is {MAX_CHARS}",
            file=sys.stderr,
        )
        return 1

    # Each required part must be present; a missing anchor
    # means the entry no longer answers the whole brief.
    for anchor in REQUIRED:
        if anchor not in entry:
            print(f"entry is missing {anchor!r}", file=sys.stderr)
            return 1

    # The runner points MAKEFUN_OUTPUT_DIR at its collection
    # folder; local runs fall back to /output.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"

    # Write the entry exactly as read, restoring the single
    # trailing newline, so output bytes match entry.txt bytes.
    out_path.write_text(entry + "\n", encoding="utf-8")
    os.chmod(out_path, 0o644)
    # Character count goes to stderr so stdout stays exactly
    # the entry, byte for byte, for anything capturing it.
    print(f"entry: {len(entry)}/{MAX_CHARS} characters", file=sys.stderr)
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
