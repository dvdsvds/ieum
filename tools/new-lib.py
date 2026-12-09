#!/usr/bin/env python3
"""Creates libs/<name>/ from libs/_template and registers its umbrella header in include/ieum/ieum.hpp."""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-z][a-z0-9_]*", sys.argv[1]):
        sys.exit("usage: new-lib.py <name>   (lowercase letters, digits and underscores; starts with a letter)")
    name = sys.argv[1]
    target = ROOT / "libs" / name
    if target.exists():
        sys.exit(f"libs/{name} already exists")
    shutil.copytree(ROOT / "libs" / "_template", target)
    for path in sorted(target.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if "__name__" in path.name:
            path.rename(path.with_name(path.name.replace("__name__", name)))
    for path in target.rglob("*"):
        if path.is_file():
            path.write_text(path.read_text().replace("__name__", name))
    umbrella = ROOT / "include" / "ieum" / "ieum.hpp"
    umbrella.write_text(umbrella.read_text() + f"#if __has_include(<ieum/{name}.hpp>)\n#include <ieum/{name}.hpp>\n#endif\n")
    print(f"created libs/{name}; build with: cmake -S . -B build && cmake --build build && ctest --test-dir build")

main()
