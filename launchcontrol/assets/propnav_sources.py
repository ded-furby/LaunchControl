from __future__ import annotations

PROPNAV_REPOSITORY_ROOT = "https://github.com/gedeschaines/propNav"
PROPNAV_PROJECT_PAGE = "https://gedeschaines.github.io/propNav"
PROPNAV_CLONE_URL = "https://github.com/gedeschaines/propNav.git"

PROPNAV_SOURCES = {
    "repository_root": PROPNAV_REPOSITORY_ROOT,
    "project_page": PROPNAV_PROJECT_PAGE,
    "clone_url": PROPNAV_CLONE_URL,
}


def get_propnav_sources() -> dict[str, str]:
    return dict(PROPNAV_SOURCES)
