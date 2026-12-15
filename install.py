#!/usr/bin/env python3
"""
Safely merges a user-supplied Forza Horizon XE mod v1.2 BETA media/ folder
into an extracted Forza Horizon 2 (Xbox 360) game directory.

- Performs case-insensitive path resolution (Linux ext4 & Windows safe).
- Backs up original db/gamedb.slt and stringtables/EN.zip before overwriting.
- Skips mismatched default.xex, incompatible media/shaders/, 0-byte .xds files,
  and junk .psd files.

Usage:
    python3 install.py /path/to/extracted_mod /path/to/FH2
"""
import os
import shutil
import sys

SKIP_REL_PATHS = {
    "default.xex",
    "default.xex.orig",
    "media/cars/nis_skylineminr32_93/nodamage.xds",
    "media/cars/nis_skylineminr32_93/nodamage_lod0.xds",
    "media/cars/che_camaross_69/nodamage_z28.psd",
}


def resolve_case_path(base_dir, rel_parts):
    cur = base_dir
    for part in rel_parts:
        if os.path.isdir(cur):
            matches = [e for e in os.listdir(cur) if e.lower() == part.lower()]
            if matches:
                cur = os.path.join(cur, matches[0])
                continue
        cur = os.path.join(cur, part)
    return cur


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 install.py <path-to-extracted-mod> <path-to-FH2>")
        sys.exit(1)

    mod_dir = os.path.abspath(sys.argv[1])
    fh2_dir = os.path.abspath(sys.argv[2])

    src_media = resolve_case_path(mod_dir, ["media"])
    dst_media = resolve_case_path(fh2_dir, ["media"])

    if not os.path.isdir(src_media):
        print(f"Error: Could not find media/ inside {mod_dir}")
        sys.exit(1)
    if not os.path.isdir(dst_media):
        print(f"Error: Could not find media/ inside {fh2_dir}")
        sys.exit(1)

    backup_dir = os.path.join(fh2_dir, "media_backup")
    for rel in ["db/gamedb.slt", "stringtables/EN.zip"]:
        orig = resolve_case_path(dst_media, rel.split("/"))
        bak = os.path.join(backup_dir, rel)
        if os.path.isfile(orig) and not os.path.exists(bak):
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            shutil.copy2(orig, bak)
            print(f"Backed up {rel} -> media_backup/{rel}")

    copied = 0
    skipped = 0
    for root, _, files in os.walk(src_media):
        rel_dir = os.path.relpath(root, src_media)
        parts = [] if rel_dir == "." else rel_dir.split(os.sep)
        target_dir = resolve_case_path(dst_media, parts)
        for fn in files:
            rel_key = ("media/" + "/".join(parts + [fn])).lower().replace("//", "/")
            if rel_key in SKIP_REL_PATHS or rel_key.startswith("media/shaders/"):
                skipped += 1
                continue
            src_file = os.path.join(root, fn)
            if os.path.getsize(src_file) == 0:
                skipped += 1
                continue
            os.makedirs(target_dir, exist_ok=True)
            dst_file = resolve_case_path(target_dir, [fn])
            shutil.copy2(src_file, dst_file)
            copied += 1

    print(f"Installed {copied} files into {dst_media} (skipped {skipped}).")
    print("Next steps:")
    print("  1. python3 patch_gamedb.py /path/to/FH2")
    print("  2. python3 patch_tu2.py /path/to/tu00000001_00000000")


if __name__ == "__main__":
    main()
