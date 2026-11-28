#!/usr/bin/env python3
"""Ship the pre-rendered front page to the grader's output folder.

The entry image is rendered ahead of time (see render.py) and stored as
entry.png beside this script. This program does nothing but copy that file,
byte for byte, into the directory named by MAKEFUN_OUTPUT_DIR (or /output
when the variable is unset), then checks the copy is the same size.
It uses only the standard library, so the grader can run it with
python3 -P -s from any working directory.
"""
from pathlib import Path
import os
import shutil
import sys


def _script_dir():
    return Path(__file__).resolve().parent


def _copy_front_page():
    """Copy entry.png into the output directory; 0 on success, 1 on error."""
    source = _script_dir() / "entry.png"
    if not source.is_file():
        print("entry.png is missing next to main.py: %s" % source,
              file=sys.stderr)
        return 1
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / "entry.png"
    shutil.copyfile(source, target)
    if target.stat().st_size != source.stat().st_size:
        print("copied entry.png has the wrong size: %s" % target,
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_copy_front_page())
