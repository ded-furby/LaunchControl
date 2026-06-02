from __future__ import annotations

from typing import Any


def get_section(profile: dict[str, Any], section: str) -> dict[str, Any]:
    sections = profile.get("sections", {})
    if not isinstance(sections, dict):
        return {}
    value = sections.get(section, {})
    if isinstance(value, dict):
        return value
    return {}


def get_value(profile: dict[str, Any], section: str, field: str, default: Any = "") -> Any:
    return get_section(profile, section).get(field, default)


def get_float(profile: dict[str, Any], section: str, field: str, default: float = 0.0) -> float:
    value = get_value(profile, section, field, default)
    try:
        text = str(value).strip()
        if text == "":
            return default
        return float(text)
    except (TypeError, ValueError):
        return default


def get_int(profile: dict[str, Any], section: str, field: str, default: int = 0) -> int:
    value = get_value(profile, section, field, default)
    try:
        text = str(value).strip()
        if text == "":
            return default
        return int(float(text))
    except (TypeError, ValueError):
        return default


def get_bool(profile: dict[str, Any], section: str, field: str, default: bool = False) -> bool:
    value = get_value(profile, section, field, default)
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "y", "present", "available", "enabled"}:
        return True
    if text in {"0", "false", "no", "n", "none", "not present", "disabled"}:
        return False
    return default
