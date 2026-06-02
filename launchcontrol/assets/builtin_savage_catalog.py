from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

BASE_URL = "https://savage.nps.edu/Savage/Weapons/Missiles"
GITLAB_BASE_URL = "https://gitlab.nps.edu/Savage/Savage/-/tree/master/Weapons/Missiles"


@dataclass(frozen=True)
class BuiltInSavageAsset:
    name: str
    title: str
    description: str
    source_family: str
    category: str
    creator: str
    created: str
    modified: str
    identifier: str
    license_reference: str
    index_url: str
    x3d_url: str
    x3dv_url: str
    vrml_url: str
    canonical_xml_url: str
    documentation_url: str
    json_url: str
    python_url: str
    turtle_url: str
    x3dom_url: str
    x3db_url: str
    version_control_url: str
    extern_prototypes: list[str]
    launch_controls: list[str]
    launcher_elements: list[str]
    viewpoints: list[str]
    references: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


BUILTIN_SAVAGE_MISSILE_LAUNCH_ASSETS: tuple[BuiltInSavageAsset, ...] = (
    BuiltInSavageAsset(
        name="MissileLaunch",
        title="MissileLaunch.x3d",
        description="Vertical Launch System launches of Tomahawk Missile and Harpoon Missile engagement.",
        source_family="Savage X3D Examples Archive",
        category="Weapons/Missiles",
        creator="James Harney",
        created="9 August 2001",
        modified="28 November 2019",
        identifier=f"{BASE_URL}/MissileLaunch.x3d",
        license_reference="../../license.html",
        index_url=f"{BASE_URL}/MissileLaunchIndex.html",
        x3d_url=f"{BASE_URL}/MissileLaunch.x3d",
        x3dv_url=f"{BASE_URL}/MissileLaunch.x3dv",
        vrml_url=f"{BASE_URL}/MissileLaunch.wrl",
        canonical_xml_url=f"{BASE_URL}/MissileLaunch.xml",
        documentation_url=f"{BASE_URL}/MissileLaunch.html",
        json_url=f"{BASE_URL}/MissileLaunch.json",
        python_url=f"{BASE_URL}/MissileLaunch.py",
        turtle_url=f"{BASE_URL}/MissileLaunch.ttl",
        x3dom_url=f"{BASE_URL}/MissileLaunchX3dom.xhtml",
        x3db_url=f"{BASE_URL}/MissileLaunch.x3db",
        version_control_url=f"{GITLAB_BASE_URL}/MissileLaunch.x3d",
        extern_prototypes=[
            "EXPLOSION",
            "TLAMEXPLOSION",
            "RGM-84D",
            "BGM-109",
            "Exploder",
        ],
        launch_controls=[
            "LAUNCHRGM: launch Harpoon",
            "LAUNCHBGM: launch TLAM forward",
            "LAUNCHAFT: launch TLAM aft",
        ],
        launcher_elements=[
            "FWDVLS",
            "AFTVLS",
            "RGMSSM",
            "HARPOON",
            "TLAM",
            "TLAMAFT",
        ],
        viewpoints=[
            "Viewpoint_1",
            "Viewpoint_2",
            "Viewpoint_3",
            "Viewpoint_4",
            "FOLLOW",
        ],
        references=[
            "https://www.fas.org/man/dod-101/sys/smart/agm-84.htm",
            "https://savage.nps.edu/Savage/ShipsMilitary/CruiserUnitedStates/Cruiser.x3d",
            "https://savage.nps.edu/Savage/Weapons/Missiles/HarpoonPrototype.x3d",
            "https://savage.nps.edu/Savage/Weapons/Missiles/TomahawkPrototype.x3d",
            "https://savage.nps.edu/Savage/Weapons/Missiles/MissileExplosionPrototype.x3d",
            "https://savage.nps.edu/Savage/Weapons/Missiles/MultipleExplosionPrototype.x3d",
        ],
        notes=[
            "Built from the Savage MissileLaunch.x3d model documentation provided to LaunchControl.",
            "Use as visual reference, asset discovery metadata, and launcher scene structure only.",
            "Do not treat this catalog entry as validated launcher engineering data.",
            "The model includes interactive launch controls and VLS visual elements, but LaunchControl still requires user supplied launcher hardware data.",
            "User must define weight, center of gravity, actuation, power, controller I/O, sensors, interlocks, timing, and fault behavior.",
        ],
    ),
)


def get_builtin_savage_assets() -> list[dict[str, Any]]:
    return [asset.to_dict() for asset in BUILTIN_SAVAGE_MISSILE_LAUNCH_ASSETS]


def get_builtin_savage_asset_count() -> int:
    return len(BUILTIN_SAVAGE_MISSILE_LAUNCH_ASSETS)
