#!/usr/bin/env python3
"""Your Cat's One-Line Review of Your Life Choices.

Composes one line in a cat's voice, writes it to <output>/entry.txt as UTF-8
with no trailing newline, prints the line and its character count, and exits
non-zero if the line breaks the gate (1-199 chars, one line, not all space).

Standard library only. No network, no clock, no randomness: every run writes
the same bytes.
"""

import os
import sys

# The verdict, in the cat's own priorities: tuna first, then the box it is
# forbidden to sleep in, then the human who sneezes and feeds it anyway.
LINE = (
    "Three promotions, same tin of tuna. The car is a box I'm not allowed to "
    "sleep in. She's allergic to me and still opens the good tin \u2014 keep her, "
    "rehome the car, and be home before the sunbeam moves."
)

MIN_CHARS = 1
MAX_CHARS = 199


def output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def gate_problem(text):
    """Return a reason the text fails the gate, or None if it passes."""
    if "\n" in text or "\r" in text:
        return "text holds a line break"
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
    # The grader reads /output as another user, so make sure the file is not
    # left owner-private (0600/0660) by a restrictive umask.
    os.chmod(path, 0o644)

    # Read the bytes back and check the gate on what actually landed on disk,
    # not on the string we hoped to write.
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

    print(written)
    print("characters: %d" % len(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
