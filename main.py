#!/usr/bin/env python3
"""Write a one-line alarm clock review to the output directory."""

import os
import sys
import tempfile
from pathlib import Path

ENTRY = (
    "Four stars, kept reluctantly: power died at 3 a.m., but its battery "
    "backup remembered 6:30 — this clock rejects acts of God."
)


MAX_ENTRY_CHARS = 140
ENTRY_FILENAME = "entry.txt"


def validate_entry(text: str) -> str:
    """Return *text* unchanged, or reject anything that is not one line."""
    problems: list[str] = []
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        problems.append("control characters")
    if not text:
        problems.append("empty text")
    elif len(text) > MAX_ENTRY_CHARS:
        problems.append(f"{len(text)} characters exceeds {MAX_ENTRY_CHARS}")
    if problems:
        raise ValueError("invalid entry: " + "; ".join(problems))
    return text


def resolve_output_dir() -> Path:
    configured = os.environ.get("OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path("/output")


def main() -> int:
    entry = validate_entry(ENTRY)
    output_dir = resolve_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Clear only the contents, best-effort; never remove the directory
    # itself, which the scorer may own.
    try:
        for child in output_dir.iterdir():
            try:
                if child.is_dir() and not child.is_symlink():
                    continue
                child.unlink()
            except OSError:
                pass
    except OSError:
        pass

    # Stage beside the destination, then rename, so a reader never sees a
    # half-written entry and a failed write leaves no truncated file.
    destination = output_dir / ENTRY_FILENAME
    payload = (entry + "\n").encode("utf-8")
    descriptor, staging_name = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    staging = Path(staging_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(staging, 0o644)
        except OSError:
            pass
        os.replace(staging, destination)
    except BaseException:
        try:
            staging.unlink()
        except OSError:
            pass
        raise
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
