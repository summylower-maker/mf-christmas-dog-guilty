#!/usr/bin/env python3
"""Caught Red-Pawed: The Guilty Dog Christmas Picture Contest entry.

Writes one square picture of a golden retriever caught red-pawed beside
a ruined Christmas dinner, wearing its most convincing innocent face,
to /output/entry.png.

The picture lives in entry.png beside this file. Running the program
copies it, unchanged, to entry.png inside the output directory
(MAKEFUN_OUTPUT_DIR, or ./output when that is unset).
"""

import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"

# Competition gate (RULES.txt): one square picture, 1024x1024, at most 1 MiB.
GATE_SIDE = 1024
GATE_MAX_BYTES = 1_048_576


def _check_png(path: Path) -> str | None:
    """Return an error string if path is not a gate-passing PNG, else None."""
    size = path.stat().st_size
    if size < 10_000:
        return f"picture is only {size} bytes, too small to be a real picture"
    if size > GATE_MAX_BYTES:
        return f"picture is {size} bytes, over the 1 MiB gate"
    with path.open("rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        return "picture is not a PNG file"
    width, height = struct.unpack(">II", header[16:24])
    if width != GATE_SIDE or height != GATE_SIDE:
        return f"picture is {width}x{height}, the gate wants 1024x1024"
    return None


def main() -> int:
    if not SOURCE.is_file() or SOURCE.stat().st_size == 0:
        print(f"missing guilty dog picture: {SOURCE}", flush=True)
        return 2
    problem = _check_png(SOURCE)
    if problem is not None:
        print(f"guilty dog picture fails the gate: {problem}", flush=True)
        return 2
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
