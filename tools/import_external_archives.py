from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path


TEXT_SUFFIXES = {
    ".c",
    ".h",
    ".html",
    ".ipynb",
    ".json",
    ".md",
    ".py",
    ".sh",
    ".bat",
    ".dat",
    ".out",
    ".txt",
    "",
}

DEFAULT_ARCHIVE_DIR = Path("external_archives")
PROP_NAV_ZIP = "propNav-master.zip"
THREE_D_ZIP = "threeD-master.zip"


def main() -> None:
    parser = argparse.ArgumentParser(description="Import local propNav and threeD archives into LaunchControl.")
    parser.add_argument("--archive-dir", default=str(DEFAULT_ARCHIVE_DIR), help="Folder containing propNav-master.zip and threeD-master.zip")
    parser.add_argument("--replace", action="store_true", help="Replace existing third_party folders before importing")
    args = parser.parse_args()

    archive_dir = Path(args.archive_dir)
    import_archive(archive_dir / PROP_NAV_ZIP, Path("third_party/propNav"), "propNav-master", args.replace)
    import_archive(archive_dir / THREE_D_ZIP, Path("third_party/threeD"), "threeD-master", args.replace)
    copy_replay_files()
    print("External archive import complete.")


def import_archive(zip_path: Path, destination: Path, root_name: str, replace: bool) -> None:
    if not zip_path.exists():
        print(f"Skipping missing archive: {zip_path}")
        return

    if destination.exists() and replace:
        shutil.rmtree(destination)
    destination.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            source_path = Path(info.filename)
            if not source_path.parts or source_path.parts[0] != root_name:
                continue
            relative_parts = source_path.parts[1:]
            if not relative_parts:
                continue
            if should_skip(relative_parts):
                continue
            target = destination.joinpath(*relative_parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as source, target.open("wb") as output:
                shutil.copyfileobj(source, output)

    print(f"Imported {zip_path} to {destination}")


def should_skip(relative_parts: tuple[str, ...]) -> bool:
    path = Path(*relative_parts)
    suffix = path.suffix.lower()
    if suffix not in TEXT_SUFFIXES:
        return True
    if "docs" in relative_parts and "img" in relative_parts:
        return True
    if "doc" in relative_parts and "image" in relative_parts:
        return True
    if "img" in relative_parts:
        return True
    if ".vscode" in relative_parts:
        return True
    return False


def copy_replay_files() -> None:
    sample_dir = Path("sample_data/propnav")
    sample_dir.mkdir(parents=True, exist_ok=True)

    sources = [
        Path("third_party/propNav/out"),
        Path("third_party/threeD/txyz"),
    ]

    copied = 0
    for source_dir in sources:
        if not source_dir.exists():
            continue
        for source in sorted(source_dir.glob("TXYZ.OUT.*")):
            target = sample_dir / source.name
            if target.exists():
                continue
            shutil.copy2(source, target)
            copied += 1

    print(f"Copied {copied} trajectory files into {sample_dir}")


if __name__ == "__main__":
    main()
