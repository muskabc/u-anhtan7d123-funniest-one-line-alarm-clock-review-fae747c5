#!/usr/bin/env python3
"""Write a one-line alarm clock review to the output directory."""

import os
import sys
from pathlib import Path

ENTRY = (
    "Four stars, kept reluctantly: power died at 3 a.m., but its battery "
    "backup remembered 6:30 — this clock rejects acts of God."
)


def main() -> int:
    if not 1 <= len(ENTRY) <= 140 or not ENTRY.strip() or "\n" in ENTRY:
        raise ValueError("entry must be one non-blank line of 1-140 characters")

    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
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

    target = output_dir / "entry.txt"
    target.write_text(ENTRY + "\n", encoding="utf-8")
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
