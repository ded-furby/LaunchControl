from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class VisualAsset:
    name: str
    source_path: str
    asset_type: str
    source_family: str
    description: str
    related_files: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AssetCatalog:
    source_directory: str
    asset_count: int
    assets: list[VisualAsset]

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_directory": self.source_directory,
            "asset_count": self.asset_count,
            "assets": [asset.to_dict() for asset in self.assets],
        }


def build_asset_name(path: Path) -> str:
    return path.stem.replace("_", " ").replace("-", " ").strip() or path.name


def find_related_files(path: Path) -> list[str]:
    related: list[str] = []
    for suffix in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".html", ".txt"):
        candidate = path.with_suffix(suffix)
        if candidate.exists() and candidate.is_file():
            related.append(str(candidate))
    return related


def empty_catalog(source_directory: str | Path = "sample_data/savage") -> AssetCatalog:
    return AssetCatalog(source_directory=str(source_directory), asset_count=0, assets=[])
