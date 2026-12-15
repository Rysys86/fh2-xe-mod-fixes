#!/usr/bin/env python3
"""
Patches a modded Forza Horizon 2 gamedb.slt locally using the user's own
original backed-up gamedb.slt:

1. Hides 27 broken/traffic/missing-asset cars (IsSelectable = 0).
2. Restores exact BaseCost for all base game cars.
3. Assigns class-median BaseCost (rounded to nearest 1,000) for mod-only cars.

Usage:
    python3 patch_gamedb.py /path/to/FH2
"""
import os
import shutil
import sqlite3
import statistics
import sys

HIDE_MEDIA_NAMES = {
    # 14 base FH2 NPC traffic cars unlocked by the mod
    "VW_BoraVR6_03",
    "MER_C32AMG_04",
    "SUB_LegacyB4GT_05",
    "AUD_S4_04",
    "TOY_YarisS_08",
    "FOR_Fiesta_09",
    "MER_A200Turbo_09",
    "ALF_BreraTi_09",
    "FIA_PuntoEvoSport_10",
    "FOR_Ka_11",
    "VW_Fox_11",
    "FOR_Transit_11",
    "PG_BoxTruck_14",
    "PG_Bus_14",
    # 11 ported FH1 NPC traffic cars
    "CHE_Express_05",
    "TOY_CorollaDX_95",
    "FOR_Explorer_10",
    "DOD_Durango_99",
    "TOY_Camry_07",
    "FOR_FocusZX4_05",
    "AUD_A4Avant_04",
    "GMC_YukonXL_01",
    "FOR_F350SuperDuty_08",
    "TOY_RAV4Sport_04",
    "VOL_XC70_12",
    # Missing-asset car + broken mod car
    "MER_S65AMG_12",
    "BMW_M3black_10",
}


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 patch_gamedb.py <path-to-FH2>")
        sys.exit(1)

    fh2_dir = os.path.abspath(sys.argv[1])
    mod_db = os.path.join(fh2_dir, "media", "db", "gamedb.slt")
    base_db = os.path.join(fh2_dir, "media_backup", "db", "gamedb.slt")
    mod_bak = os.path.join(fh2_dir, "media_backup", "db", "gamedb.slt.mod_orig")

    if not os.path.isfile(mod_db):
        print(f"Error: Mod database not found: {mod_db}")
        sys.exit(1)
    if not os.path.isfile(base_db):
        print(f"Error: Base backup database not found: {base_db}")
        print("Run install.py first to back up your original gamedb.slt.")
        sys.exit(1)

    if not os.path.exists(mod_bak):
        shutil.copy2(mod_db, mod_bak)
        print(f"Backed up modded DB -> {mod_bak}")

    bcon = sqlite3.connect(f"file:{base_db}?mode=ro", uri=True)
    mcon = sqlite3.connect(mod_db)

    base_costs = dict(bcon.execute("SELECT Id, BaseCost FROM Data_Car").fetchall())

    class_prices = {}
    for (class_id,) in bcon.execute(
        "SELECT DISTINCT ClassID FROM Data_Car WHERE IsSelectable = 1 ORDER BY ClassID"
    ).fetchall():
        vals = [
            r[0]
            for r in bcon.execute(
                "SELECT BaseCost FROM Data_Car WHERE IsSelectable = 1 AND ClassID = ?",
                (class_id,),
            ).fetchall()
        ]
        class_prices[class_id] = int(round(statistics.median(vals) / 1000.0) * 1000)

    hidden = 0
    priced_base = 0
    priced_mod = 0

    for cid, media_name, class_id in mcon.execute(
        "SELECT Id, MediaName, ClassID FROM Data_Car"
    ).fetchall():
        if cid in base_costs:
            mcon.execute(
                "UPDATE Data_Car SET BaseCost = ? WHERE Id = ?",
                (base_costs[cid], cid),
            )
            priced_base += 1
        else:
            mcon.execute(
                "UPDATE Data_Car SET BaseCost = ? WHERE Id = ?",
                (class_prices.get(class_id, 50000), cid),
            )
            priced_mod += 1

        if media_name in HIDE_MEDIA_NAMES:
            mcon.execute("UPDATE Data_Car SET IsSelectable = 0 WHERE Id = ?", (cid,))
            hidden += 1

    mcon.commit()

    sel = mcon.execute("SELECT COUNT(*) FROM Data_Car WHERE IsSelectable = 1").fetchone()[0]
    hid = mcon.execute("SELECT COUNT(*) FROM Data_Car WHERE IsSelectable = 0").fetchone()[0]
    zero = mcon.execute("SELECT COUNT(*) FROM Data_Car WHERE BaseCost = 0").fetchone()[0]
    print(f"Class median prices: {class_prices}")
    print(f"Prices updated: base={priced_base}, mod={priced_mod}, zero_cost={zero}")
    print(f"Cars hidden: {hidden}/{len(HIDE_MEDIA_NAMES)} (selectable={sel}, hidden={hid})")

    bcon.close()
    mcon.close()


if __name__ == "__main__":
    main()
