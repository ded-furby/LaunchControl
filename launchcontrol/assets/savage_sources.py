from __future__ import annotations

SAVAGE_REPOSITORY_ROOT = "https://gitlab.nps.edu/Savage/Savage"
SAVAGE_MISSILE_ASSET_FOLDER = "https://gitlab.nps.edu/Savage/Savage/-/tree/master/Weapons/Missiles"
SAVAGE_MISSILE_LAUNCH_INDEX = "https://savage.nps.edu/Savage/Weapons/Missiles/MissileLaunchIndex.html"
SAVAGE_MASTER_ARCHIVE = "https://gitlab.nps.edu/Savage/Savage/-/archive/master/Savage-master.zip"

SAVAGE_ASSET_SOURCES = {
    "repository_root": SAVAGE_REPOSITORY_ROOT,
    "missile_asset_folder": SAVAGE_MISSILE_ASSET_FOLDER,
    "missile_launch_index": SAVAGE_MISSILE_LAUNCH_INDEX,
    "master_archive": SAVAGE_MASTER_ARCHIVE,
}


def get_savage_asset_sources() -> dict[str, str]:
    return dict(SAVAGE_ASSET_SOURCES)
