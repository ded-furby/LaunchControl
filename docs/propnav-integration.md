# propNav Integration

This document records how LaunchControl should treat the external propNav repository.

## Source

Repository:

https://github.com/gedeschaines/propNav

Project page:

https://gedeschaines.github.io/propNav

Clone URL:

https://github.com/gedeschaines/propNav.git

## What propNav provides

propNav is a Python 3 guidance and trajectory sandbox. Its README describes it as a 3 DOF point mass kinematic model of an ideal proportional navigation guidance missile using NumPy and Matplotlib.

The repository includes:

1. `propNav.py` for the main model.
2. `RK4_solver.py` for Runge Kutta integration.
3. Jupyter notebook versions.
4. `pyThreeD.py` and related rendering helpers.
5. `out` trajectory files named like `TXYZ.OUT.####`.
6. Sample engagement cases.
7. Matplotlib and rendered trajectory visualizations.

## Best use inside LaunchControl

Use propNav as an optional guidance sandbox and replay source.

Good uses:

1. Import sample trajectory files for visualization.
2. Study how trajectory output is structured.
3. Add a trajectory replay panel later.
4. Add a guidance concept source label in the External Simulation Stack row.
5. Compare launcher state timing against an external trajectory replay.

Bad uses:

1. Do not treat it as launcher hardware data.
2. Do not treat it as verified fire control software.
3. Do not use it to bypass user entered launcher profile data.
4. Do not use its sample values as real engineering assumptions.

## Recommended LaunchControl integration

```text
propNav sample case
        to
TXYZ trajectory file
        to
LaunchControl trajectory importer
        to
Visual replay layer
        to
System matrix external stack row
```

## Future implementation files

```text
launchcontrol/adapters/propnav_adapter.py
launchcontrol/assets/propnav_sources.py
```

## Data that should remain user supplied

Even when a propNav trajectory is loaded, the user still needs to define:

1. Launcher frame.
2. Launch interface.
3. Actuation.
4. Power.
5. Controller I/O.
6. Sensors.
7. Safety interlocks.
8. Simulation timing.
9. Fault behavior.

## Integration decision

Add propNav as a future optional replay and guidance concept adapter. Do not make it a required dependency for LaunchControl.
