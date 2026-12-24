#!/usr/bin/env python3
"""Guilty-dog Christmas picture: copy the finished entry into place.

The entry is a single square illustration stored next to this script as
entry.png: a golden retriever with gravy on its nose, one paw still on the
half-eaten turkey, sitting in the middle of the Christmas dinner it just
wrecked, doing its best innocent face. This script checks the picture
against the contest gate and then copies it, byte for byte, into the
output folder the grader reads.

Output folder: the MAKEFUN_OUTPUT_DIR environment variable when it is
set, otherwise a folder called output next to this script. The file the
grader looks for is entry.png inside that folder.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PICTURE = SCRIPT_DIR / "entry.png"

SIDE_WANTED = 1024
BYTES_WANTED_MAX = 1_048_576
BYTES_WANTED_MIN = 10_000
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def picture_problems(path: Path) -> list[str]:
    """List every way path breaks the contest gate; empty means it passes."""
    problems: list[str] = []
    if not path.is_file():
        return [f"no picture at {path}"]
    size = path.stat().st_size
    if size < BYTES_WANTED_MIN:
        problems.append(f"picture is only {size} bytes, too small to be real")
    if size > BYTES_WANTED_MAX:
        problems.append(f"picture is {size} bytes, over the 1 MiB cap")
    if size == 0:
        problems.append("picture file is empty")
    with path.open("rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        problems.append("picture is not a PNG file")
        return problems
    wide, tall = struct.unpack_from(">II", head, 16)
    if (wide, tall) != (SIDE_WANTED, SIDE_WANTED):
        problems.append(f"picture is {wide}x{tall}, the gate wants 1024x1024")
    return problems


def run() -> int:
    problems = picture_problems(PICTURE)
    if problems:
        for problem in problems:
            print(f"entry refused: {problem}", file=sys.stderr)
        return 2
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "output")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(PICTURE, target)
    print(f"entry ready: {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
