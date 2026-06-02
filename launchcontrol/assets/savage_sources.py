from __future__ import annotations

SAVAGE_REPOSITORY_ROOT = "https://gitlab.nps.edu/Savage/Savage"
SAVAGE_MISSILES_DIRECTORY = "https://savage.nps.edu/Savage/Weapons/Missiles/"
SAVAGE_MISSILE_ASSET_FOLDER = "https://gitlab.nps.edu/Savage/Savage/-/tree/master/Weapons/Missiles"
SAVAGE_MISSILE_LAUNCH_INDEX = "https://savage.nps.edu/Savage/Weapons/Missiles/MissileLaunchIndex.html"
SAVAGE_MISSILE_LAUNCH_PYTHON = "https://savage.nps.edu/Savage/Weapons/Missiles/MissileLaunch.py"
SAVAGE_PYTHON_ASSET_PATTERN = "https://savage.nps.edu/Savage/Weapons/Missiles/{asset_name}.py"
SAVAGE_MASTER_ARCHIVE = "https://gitlab.nps.edu/Savage/Savage/-/archive/master/Savage-master.zip"

SAVAGE_ASSET_SOURCES = {
    "repository_root": SAVAGE_REPOSITORY_ROOT,
    "missiles_directory": SAVAGE_MISSILES_DIRECTORY,
    "missile_asset_folder": SAVAGE_MISSILE_ASSET_FOLDER,
    "missile_launch_index": SAVAGE_MISSILE_LAUNCH_INDEX,
    "missile_launch_python": SAVAGE_MISSILE_LAUNCH_PYTHON,
    "python_asset_pattern": SAVAGE_PYTHON_ASSET_PATTERN,
    "master_archive": SAVAGE_MASTER_ARCHIVE,
}


def get_savage_asset_sources() -> dict[str, str]:
    return dict(SAVAGE_ASSET_SOURCES)
