# Savage Asset Integration

This document records the external visual asset source for future LaunchControl imports.

## Asset source

Savage missile launch browser index:

https://savage.nps.edu/Savage/Weapons/Missiles/MissileLaunchIndex.html

Savage missile asset folder:

https://gitlab.nps.edu/Savage/Savage/-/tree/master/Weapons/Missiles

Savage repository root:

https://gitlab.nps.edu/Savage/Savage

Savage full repository archive:

https://gitlab.nps.edu/Savage/Savage/-/archive/master/Savage-master.zip

## Intended use in LaunchControl

Use Savage data as a visual asset source only.

Allowed use inside this project:

1. X3D geometry references.
2. Visual model names.
3. Asset catalog metadata.
4. Non operational visual layout references.
5. User selected reference models.
6. Browser based asset discovery from the Missile Launch Index.

Do not treat the assets as validated launcher engineering data.

The user must still provide launcher hardware values such as weight, center of gravity, actuator geometry, power, controller I/O, sensors, interlocks, timing, and fault behavior.

## Import path concept

```text
Savage Missile Launch Index
        to
Savage X3D asset folder
        to
Asset catalog
        to
User selected visual reference
        to
Launcher profile mapping
        to
System matrix checks
```

## Future files

Recommended future implementation files:

```text
launchcontrol/assets/savage_sources.py
launchcontrol/assets/savage_importer.py
launchcontrol/assets/asset_catalog.py
```

## Notes

The browser index is useful for manually discovering missile and launcher related X3D assets. The importer should not copy the entire Savage repository into LaunchControl by default.
