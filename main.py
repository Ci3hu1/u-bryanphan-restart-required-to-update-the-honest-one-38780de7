#!/usr/bin/env python3
"""Restart Required one-liner entry (make.fun).

Writes exactly one line — a brutally honest 'Restart Required to
Install Updates' popup that interrupts an AI agent mid-work — to
/output/entry.txt. Pure standard library, no network, no input files,
deterministic: the same bytes on every run.

Gate (house template judged-artifact): /output/entry.txt must be
UTF-8 text of 1 to 199 characters, not only white space. This entry
is 132 characters, one line, no trailing newline.
"""

import os

LINE = (
    "Restart Required to Install Updates: your agent was 12,000 "
    "tokens into the report. It will now forget the report, the "
    "tabs, and you."
)

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def main() -> None:
    text = LINE
    # Gate checks, enforced locally before writing anything.
    assert isinstance(text, str) and text.strip(), "line is empty"
    assert 1 <= len(text) <= 199, "line must be 1-199 characters"
    assert text == text.strip(), "line must not start/end with whitespace"
    assert all(ord(c) >= 32 for c in text), "line must hold no control characters"
    assert "\n" not in text, "line must be a single line"
    assert text.startswith("Restart Required"), (
        "line must be a 'Restart Required' popup"
    )
    text.encode("utf-8")  # must be valid UTF-8

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Write via a temp file in the same directory, then rename, so the
    # grader never sees a half-written entry.txt. Mode 0644: make.fun
    # reads outputs as another user than the one the program runs as.
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    os.chmod(OUTPUT_PATH, 0o644)


if __name__ == "__main__":
    main()
