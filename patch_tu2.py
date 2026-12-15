#!/usr/bin/env python3
"""
Patches a user-supplied Forza Horizon 2 Title Update 2 (TU2) STFS package so
its embedded media.zip does not override modded media/db/gamedb.slt and
media/stringtables/.

Usage:
    python3 patch_tu2.py /path/to/tu00000001_00000000
"""
import os
import shutil
import sys


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 patch_tu2.py <path-to-tu2-file>")
        sys.exit(1)

    tu_path = sys.argv[1]
    if not os.path.isfile(tu_path):
        print(f"Error: File not found: {tu_path}")
        sys.exit(1)

    with open(tu_path, "rb") as f:
        header = f.read(0x20000)

    if header[:4] not in (b"LIVE", b"PIRS", b"CON "):
        print(f"Error: Not a valid STFS package (magic={header[:4]!r})")
        sys.exit(1)

    target = b"media.zip" + b"\x00" * (0x28 - 9)
    idx = header.find(target, 0xA000)
    if idx == -1:
        if b"media.bak" + b"\x00" * (0x28 - 9) in header[0xA000:]:
            print("Already patched (media.bak found). Nothing to do.")
            return
        print("Error: media.zip STFS entry not found in TU2 header.")
        sys.exit(1)

    backup = tu_path + ".orig"
    if not os.path.exists(backup):
        shutil.copy2(tu_path, backup)
        print(f"Backup created: {backup}")

    with open(tu_path, "r+b") as f:
        f.seek(idx)
        f.write(b"media.bak")

    print(f"Patched {tu_path} at 0x{idx:06x}: media.zip -> media.bak")


if __name__ == "__main__":
    main()
