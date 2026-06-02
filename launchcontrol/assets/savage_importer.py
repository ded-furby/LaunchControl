from __future__ import annotations

import re
from pathlib import Path

from .asset_catalog import AssetCatalog, VisualAsset, build_asset_name, empty_catalog, find_related_files
from .builtin_savage_catalog import get_builtin_savage_assets, get_builtin_savage_asset_count
from .savage_sources import SAVAGE_MISSILE_LAUNCH_INDEX

_X3D_TITLE_RE = re.compile(r"<title>(.*?)</title>", re.IGNORECASE | re.DOTALL)
_X3D_META_RE = re.compile(r"<meta\s+name=[\"']([^\"']+)[\"']\s+content=[\"']([^\"']*)[\"']", re.IGNORECASE)
_PY_META_RE = re.compile(r"meta\(content=['\"]([^'\"]*)['\"],name=['\"]([^'\"]+)['\"]\)", re.IGNORECASE)
_PY_EXTERN_RE = re.compile(r"ExternProtoDeclare\(name=['\"]([^'\"]+)['\"]", re.IGNORECASE)
_PY_TOUCH_RE = re.compile(r"TouchSensor\(DEF=['\"]([^'\"]+)['\"],description=['\"]([^'\"]*)['\"]", re.IGNORECASE)
_PY_DEF_RE = re.compile(r"DEF=['\"]([^'\"]+)['\"]")


def build_savage_asset_catalog(directory: str | Path = "sample_data/savage") -> AssetCatalog:
    root = Path(directory)
    if not root.exists():
        return empty_catalog(root)

    assets: list[VisualAsset] = []
    seen_paths: set[str] = set()

    for path in sorted(root.rglob("*.x3d")):
        if not path.is_file():
            continue
        seen_paths.add(str(path.resolve()))
        assets.append(_read_x3d_asset(path))

    for path in sorted(root.rglob("*.py")):
        if not path.is_file():
            continue
        if str(path.resolve()) in seen_paths:
            continue
        assets.append(_read_python_asset(path))

    return AssetCatalog(source_directory=str(root), asset_count=len(assets), assets=assets)


def _read_x3d_asset(path: Path) -> VisualAsset:
    title = ""
    description = ""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        text = ""

    title_match = _X3D_TITLE_RE.search(text)
    if title_match:
        title = _clean_text(title_match.group(1))

    metadata = {name.lower(): _clean_text(value) for name, value in _X3D_META_RE.findall(text)}
    if not title:
        title = metadata.get("title", "")
    if not description:
        description = metadata.get("description", "")
    if not title:
        title = build_asset_name(path)
    if not description:
        description = "Savage X3D visual reference asset. User supplied launcher hardware data is still required."

    return VisualAsset(
        name=title,
        source_path=str(path),
        asset_type="X3D",
        source_family="Savage",
        description=description,
        related_files=find_related_files(path),
    )


def _read_python_asset(path: Path) -> VisualAsset:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        text = ""

    metadata: dict[str, str] = {}
    for content, name in _PY_META_RE.findall(text):
        metadata[name.lower()] = _clean_text(content)

    title = metadata.get("title", "") or build_asset_name(path)
    description = metadata.get("description", "")
    if not description:
        description = "Generated Savage Python X3D model. User supplied launcher hardware data is still required."

    externs = sorted(set(_PY_EXTERN_RE.findall(text)))
    touch_sensors = [f"{def_name}: {description_text}" for def_name, description_text in _PY_TOUCH_RE.findall(text)]
    defs = sorted(set(_PY_DEF_RE.findall(text)))

    summary_parts: list[str] = [description]
    if externs:
        summary_parts.append("Extern prototypes: " + ", ".join(externs[:10]))
    if touch_sensors:
        summary_parts.append("Touch controls: " + ", ".join(touch_sensors[:10]))
    if defs:
        summary_parts.append("Scene DEF nodes detected: " + str(len(defs)))

    return VisualAsset(
        name=title,
        source_path=str(path),
        asset_type="Generated Python X3D",
        source_family="Savage",
        description=" | ".join(summary_parts),
        related_files=find_related_files(path),
    )


def _clean_text(value: str) -> str:
    return " ".join(value.replace("\n", " ").replace("\r", " ").split())


def get_savage_catalog_status(directory: str | Path = "sample_data/savage") -> dict[str, object]:
    catalog = build_savage_asset_catalog(directory)
    built_in_assets = get_builtin_savage_assets()
    built_in_count = get_builtin_savage_asset_count()
    total_count = catalog.asset_count + built_in_count

    if total_count == 0:
        return {
            "loaded": False,
            "asset_count": 0,
            "local_asset_count": 0,
            "built_in_asset_count": 0,
            "source_directory": catalog.source_directory,
            "message": "No Savage X3D or generated Python assets found. Download assets from the Missile Launch Index and place .x3d or .py files into sample_data/savage.",
            "index_url": SAVAGE_MISSILE_LAUNCH_INDEX,
        }

    first_asset = catalog.assets[0].name if catalog.assets else str(built_in_assets[0]["title"])
    if catalog.asset_count > 0:
        message = f"Loaded {catalog.asset_count} local Savage visual assets plus {built_in_count} built in extracted catalog assets."
    else:
        message = f"Loaded {built_in_count} built in extracted Savage catalog assets. Add local .x3d or .py files to sample_data/savage for full visual asset import."

    return {
        "loaded": True,
        "asset_count": total_count,
        "local_asset_count": catalog.asset_count,
        "built_in_asset_count": built_in_count,
        "source_directory": catalog.source_directory,
        "message": message,
        "index_url": SAVAGE_MISSILE_LAUNCH_INDEX,
        "first_asset": first_asset,
    }
