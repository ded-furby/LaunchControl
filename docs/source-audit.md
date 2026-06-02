# Source Audit For `propNav/` And `threeD/`

This note explains how LaunchControl should treat the bundled `propNav/` and `threeD/` folders.

## Boundary

Both folders are third-party reference inputs for replay and study.

They are not verified launcher data, not fire-control code for LaunchControl, and not a substitute for user-supplied hardware profile values.

## What LaunchControl currently needs for replay

LaunchControl only needs a small part of each external tree to support the current GUI workflow.

### Required for the current replay path

`propNav/`

- `out/TXYZ.OUT.*` sample trajectory files
- `README.md` for source context
- `dat/` only when comparing shape-model inputs with the upstream project structure

`threeD/`

- `txyz/TXYZ.OUT.*` sample trajectory files
- `README.md` for source context
- `dat/` only when auditing where the rendered shapes come from

LaunchControl does not currently execute `propNav.py`, `pyThreeD.py`, `Exec_threeD`, `Make_threeD`, or the C sources in `threeD/src/`.

## Files that are examples, tooling, or documentation

These files are useful as references, but they are not required for the current in-app replay flow.

### `propNav/`

- `propNav.py`, `RK4_Solver.py`, and `propNav.ipynb` are guidance-model source material.
- `pyThreeD.py`, `draw3D.py`, `pqueLib.py`, and `clipLib.py` are Python renderer/reference ports.
- `docs/` and `img/` are upstream documentation and rendered media.
- `util/` contains conversion helpers for GIF and MP4 export.

### `threeD/`

- `src/` is the original X11/C renderer source.
- `Exec_threeD`, `Make_threeD`, and `Makefile_*` are external build/run helpers.
- `doc/` contains historical usage notes and media.
- `util/` contains image and video conversion helpers.

## License and attribution notes to keep visible

The README should continue to link back to the upstream repositories:

- `https://github.com/gedeschaines/propNav`
- `https://github.com/gedeschaines/threeD`

The bundled copies in this repository are best described as third-party reference material and sample replay data.

Because the imported folders do not currently include a clear top-level license file in this checkout, LaunchControl documentation should avoid implying relicensing, ownership transfer, or validation of the upstream projects. If the project later republishes or repackages those folders, the maintainer should verify the upstream license terms again at the source repositories.

## Generated files that should stay untracked

These paths are outputs, caches, or media artifacts and should be treated as generated data:

- `propNav/Ximg/`
- `threeD/Ximg/`
- `threeD/bin/`
- converted media created by helper scripts such as GIF, MP4, JPG, PNG, and WMV exports
- ad hoc copied `TXYZ.OUT.*` outputs produced during local experiments outside the curated sample set

If LaunchControl later adds ignore rules, those paths are the safest first candidates.

## Source assumptions the GUI should communicate

When the GUI shows `propNav` or `threeD` as a loaded source, it should make these assumptions explicit:

1. The source is optional and external.
2. The replay is based on sample trajectory files, not verified launcher telemetry.
3. Sample values do not fill missing launcher-profile fields automatically.
4. The source helps visualize trajectory structure and provenance only.
5. Any engineering, safety, or operational interpretation still requires user-supplied data and separate validation.

## Recommended README wording

Use short wording that matches the current app scope:

```text
propNav and threeD are bundled as third-party replay references.
LaunchControl reads sample TXYZ files from them, but does not treat them as verified launcher data or execute them as part of the GUI workflow.
```
