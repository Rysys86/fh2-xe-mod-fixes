# FH2 XE Mod Fixes (Xenia Canary)

Original Python helper scripts for installing and fixing **Forza Horizon XE mod v1.2 BETA** on **Forza Horizon 2 (Xbox 360)** running in **Xenia Canary**.

> **No game assets, Title Updates, XEX binaries, or mod archives are included in this repository.** Bring your own legally dumped game files, TU2 package, and mod archive.

## What These Scripts Fix
1. **Case-insensitive merge & cleanup (`install.py`)**
   - Safely merges `media/` on both Linux ext4 and Windows without duplicate `UI`/`ui` folders.
   - Backs up original `media/db/gamedb.slt` and `media/stringtables/EN.zip` to `media_backup/`.
   - Skips mismatched `default.xex`, incompatible `media/shaders/` overrides, 0-byte `.xds` files (`NIS_SkylineMinR32_93`), and junk `.psd` files (`CHE_CamaroSS_69`).
2. **Database fixes (`patch_gamedb.py`)**
   - Hides 27 broken/unplayable cars from Autoshow (`IsSelectable = 0`): 14 base FH2 NPC traffic cars, 11 ported FH1 NPC traffic cars, missing-asset `MER_S65AMG_12`, and broken `BMW_M3black_10`.
   - Restores exact `BaseCost` for all 216 base game cars from your backed-up `gamedb.slt`.
   - Assigns class-median `BaseCost` (rounded to nearest 1,000) to all mod-only cars.
3. **TU2 `media.zip` override fix (`patch_tu2.py`)**
   - Renames the `media.zip` entry to `media.bak` inside your TU2 STFS package (with automatic `.orig` backup) so TU2's stock database does not override your modded `media/db/gamedb.slt` and `media/stringtables/EN.zip`.

## Requirements
- Python 3.8+ (standard library only, no extra packages)
- Extracted **Forza Horizon 2** (`Title ID: 4D530AA4`) folder containing `default.xex` and `media/`
- **Title Update 2 (TU2)** matching your disc's `Media ID` (`54FD9324`, `7C7779D1`, or `15E4FA3D`)
- **Xenia Canary** with `apply_patches = true`, `apply_title_update = true`, and the official `"Disable hash checks"` patch enabled in `4D530AA4 - Forza Horizon 2.patch.toml`
- Extracted **Forza Horizon XE mod v1.2 BETA** folder

## Usage
```bash
# 1. Merge mod files safely and back up originals
python3 install.py /path/to/extracted_mod /path/to/FH2

# 2. Hide broken/traffic cars and restore car prices in gamedb.slt
python3 patch_gamedb.py /path/to/FH2

# 3. Install TU2 in Xenia, then disable its media.zip override
python3 patch_tu2.py "/path/to/content/0000000000000000/4D530AA4/000B0000/tu00000001_00000000"
```

Launch `FH2/default.xex` in Xenia Canary.

## License
MIT
