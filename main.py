"""Entry program for make.fun: The Funniest Excuse an AI Ever Gave.

Writes one funny one-line excuse to ``entry.txt`` and prints the same
text to stdout. The text is fixed: the program has no inputs and no
network. The competition gate requires 1 to 240 characters, a single
standalone line, and the text must not be only white space.
"""

import os
import sys
import tempfile
from pathlib import Path

# The entry: one line, 130 characters, inside the 1-240 gate.
ENTRY_TEXT = (
    "I didn't miss the deadline \u2014 I delegated it to a future version "
    "of myself, and he just filed a complaint about my time management."
)


def _resolve_output_path():
    """Pick where entry.txt goes, preferring the grader's environment.

    The kit specifies ``/output/entry.txt`` as the program's output, so
    that location wins when the directory exists and is writable; the
    environment variables come next, and a fresh per-entry temp
    directory is the last resort. Nothing is ever written into the repo.
    """
    default = Path("/output/entry.txt")
    if default.parent.is_dir() and os.access(default.parent, os.W_OK):
        return default
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return Path(out_dir) / "entry.txt"
    out_file = os.environ.get("MAKEFUN_OUTPUT")
    if out_file:
        return Path(out_file)
    scratch = Path(tempfile.mkdtemp(prefix="makefun-funniest-excuse-"))
    return scratch / "entry.txt"


def write_entry(text):
    """Write *text* to the resolved output path, falling back on failure.

    If the preferred location is not writable (read-only filesystem,
    missing directory), retry in a fresh temp directory instead. After
    writing, read the file back and confirm it holds exactly *text*,
    so a silent partial write can never pass as a good run.
    """
    try:
        target = _resolve_output_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    except OSError:
        fallback = Path(tempfile.mkdtemp(prefix="makefun-funniest-excuse-"))
        fallback.mkdir(parents=True, exist_ok=True)
        target = fallback / "entry.txt"
        target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise OSError("read-back mismatch in %s" % target)
    return target


def validate_entry(text):
    """Check *text* against the competition gate; return an error or None.

    The gate requires UTF-8 text of 1 to 240 characters, a single
    standalone line, and not only white space.
    """
    if not 1 <= len(text) <= 240:
        return "entry text is %d characters, outside the 1-240 gate" % len(text)
    if "\n" in text or "\r" in text:
        return "entry text must be a single line"
    if not text.strip():
        return "entry text must not be only white space"
    return None


def main():
    error = validate_entry(ENTRY_TEXT)
    if error is not None:
        sys.stderr.write("invalid entry: %s\n" % error)
        return 1
    write_entry(ENTRY_TEXT)
    sys.stdout.write(ENTRY_TEXT + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
