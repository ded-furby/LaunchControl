# Savage Python Model Integration

The Savage MissileLaunch model is also available as generated Python source using the `x3d` Python package.

## Why this matters

The generated Python file is useful because it exposes the X3D scene as Python objects instead of only raw XML text.

LaunchControl can later support two import paths:

1. Local `.x3d` files in `sample_data/savage`.
2. Generated Savage Python model files such as `MissileLaunch.py`.

## Python package

The generated file states that the `x3d.py` package is available on PyPI and can be installed with:

```bash
python -m pip install x3d
```

## Future import idea

```text
Savage generated Python file
        to
optional x3d package loader
        to
scene metadata extractor
        to
LaunchControl visual asset catalog
        to
System Matrix visual asset row
```

## Data extracted from the provided file

The provided Python model confirms these useful pieces of metadata:

1. Title: `MissileLaunch.x3d`.
2. Description: Vertical Launch System launches of Tomahawk Missile and Harpoon Missile engagement.
3. Creator: James Harney.
4. Created: 9 August 2001.
5. Modified: 28 November 2019.
6. Identifier: `https://savage.nps.edu/Savage/Weapons/Missiles/MissileLaunch.x3d`.
7. License reference: `../../license.html`.
8. External prototypes for explosion, TLAM explosion, Harpoon, Tomahawk, and building explosion behavior.
9. HUD launch controls for Harpoon, TLAM forward, and TLAM aft.
10. VLS launcher scene elements such as `FWDVLS`, `AFTVLS`, `CELLBLOCK`, and `CELLTOP` nodes.

## Boundary

This Python file is still visual simulation source data. It should not be treated as validated launcher engineering data.

The user still needs to define:

1. Weight.
2. Center of gravity.
3. Actuation geometry.
4. Power.
5. Controller I/O.
6. Sensors.
7. Interlocks.
8. Timing.
9. Fault behavior.
