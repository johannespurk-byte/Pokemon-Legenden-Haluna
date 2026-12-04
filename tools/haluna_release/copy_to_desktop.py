#!/usr/bin/env python3
"""
Copy the freshly built game and its documentation to the Windows desktop.

  Desktop/Pokemon Legenden Haluna.gba        <- pokeemerald.gba (run `make` first)
  Desktop/Pokemon Legenden Haluna Doku/      <- docs/haluna_* (story and preview images)

Usage:  python3 tools/haluna_release/copy_to_desktop.py [--desktop PATH]
The desktop is found under /mnt/c/Users/*/OneDrive/Desktop or /mnt/c/Users/*/Desktop (WSL).
"""
import glob
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NAME = "Pokemon Legenden Haluna"


def find_desktop():
    if "--desktop" in sys.argv:
        return sys.argv[sys.argv.index("--desktop") + 1]
    for pattern in ("/mnt/c/Users/*/OneDrive/Desktop", "/mnt/c/Users/*/OneDrive/Schreibtisch", "/mnt/c/Users/*/Desktop"):
        for path in sorted(glob.glob(pattern)):
            if not any(s in path for s in ("/Public/", "/Default", "/All Users/")):
                return path
    raise SystemExit("no desktop found, pass --desktop PATH")


def main():
    rom = os.path.join(ROOT, "pokeemerald.gba")
    if not os.path.exists(rom):
        raise SystemExit("pokeemerald.gba missing - run make first")
    desktop = find_desktop()
    shutil.copy2(rom, os.path.join(desktop, NAME + ".gba"))
    print(f"{NAME}.gba  ({os.path.getsize(rom) // 1024} KB)")

    doc_dir = os.path.join(desktop, NAME + " Doku")
    os.makedirs(doc_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(ROOT, "docs", "haluna_*"))):
        shutil.copy2(path, doc_dir)
        print(f"{NAME} Doku/{os.path.basename(path)}")
    print("->", desktop)


if __name__ == "__main__":
    main()
