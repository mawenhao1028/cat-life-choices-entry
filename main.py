#!/usr/bin/env python3
"""Your Cat's One-Line Review of Your Life Choices.

Composes one line in a cat's voice, writes it to <output>/entry.txt as UTF-8
with no trailing newline, prints the line and its character count, and exits
non-zero if the line breaks the gate (1-199 chars, one line, not all space).

Standard library only. No network, no clock, no randomness: every run writes
the same bytes.
"""

import os
import stat
import sys

# The review, in the order a cat actually cares: food, then the errand its
# human's money buys, then the one human who feeds it despite the sneezing.
# It ends on the ranking, because the ranking is the whole verdict.
LINE = (
    "Three promotions, eleven-hour days, same tin of tuna. "
    "Your raise bought a car that only goes to the vet. "
    "Your girlfriend sneezes at me and still opens the good tin. "
    "Ranking: sunbeam, me, her, you."
)

MIN_CHARS = 1
MAX_CHARS = 199


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def gate_problem(text):
    """Return a reason the text fails the gate, or None if it passes."""
    if "\n" in text or "\r" in text:
        return "text holds a line break"
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        return "text holds a control character"
    if not text:
        return "text is empty"
    if not text.strip():
        return "text is only whitespace"
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        return "text is %d characters, gate is %d to %d" % (
            len(text),
            MIN_CHARS,
            MAX_CHARS,
        )
    if text != text.strip():
        return "text has leading or trailing whitespace"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return "text is not encodable as UTF-8 (%s)" % exc
    return None


def main():
    problem = gate_problem(LINE)
    if problem:
        print("entry invalid before writing: %s" % problem)
        return 1

    directory = output_dir()
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)
    # The grader reads /output as another user, so the file must not be left
    # owner-private (0600/0660) by a restrictive umask.
    os.chmod(path, 0o644)

    # Check what actually landed on disk, not the string we hoped to write.
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        written = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print("entry invalid on disk: not UTF-8 (%s)" % exc)
        return 1

    problem = gate_problem(written)
    if problem:
        print("entry invalid on disk: %s" % problem)
        return 1
    if written != LINE:
        print("entry invalid on disk: bytes differ from the composed line")
        return 1
    if raw.endswith(b"\n") or raw.endswith(b"\r"):
        print("entry invalid on disk: file ends in a newline")
        return 1
    if len(raw) != len(LINE.encode("utf-8")):
        print("entry invalid on disk: byte count is not the line's")
        return 1
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode & 0o444 != 0o444:
        print("entry unreadable to the grader: mode %04o" % mode)
        return 1

    print(written)
    print("characters: %d" % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
