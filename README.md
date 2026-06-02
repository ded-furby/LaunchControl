# LaunchControl

<p align="center">
  <img alt="LaunchControl" src="https://img.shields.io/badge/LaunchControl-v0.1.0-7c3aed?style=for-the-badge">
  <img alt="Status" src="https://img.shields.io/badge/status-first%20release%20candidate-0ea5e9?style=for-the-badge">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11%2B-3776ab?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Help Wanted" src="https://img.shields.io/badge/help%20wanted-data%20validation-16a34a?style=for-the-badge">
</p>

<p align="center">
  <img alt="3D Replay" src="https://img.shields.io/badge/interactive-3D%20replay-f97316?style=flat-square">
  <img alt="System Matrix" src="https://img.shields.io/badge/system-readiness%20matrix-22c55e?style=flat-square">
  <img alt="propNav" src="https://img.shields.io/badge/propNav-TXYZ%20replay-a855f7?style=flat-square">
  <img alt="Not Operational" src="https://img.shields.io/badge/scope-non%20operational%20simulation-ef4444?style=flat-square">
</p>

> **LaunchControl is an early local simulation builder. It is useful, but it is missing verified data. Contributor review is needed.**

LaunchControl is a local launcher focused simulation builder, readiness matrix, and interactive propNav trajectory replay viewer.

The project helps users define a launcher hardware profile, see what information is missing, review system readiness, and inspect simulated trajectory replay data in an interactive 3D view. The simulator does not guess user hardware values. The user must enter the required data before the launcher profile can be treated as complete.

---

## Current status

<table>
  <tr>
    <td><b>Release</b></td>
    <td><code>v0.1.0</code></td>
  </tr>
  <tr>
    <td><b>Primary feature</b></td>
    <td>Launcher profile builder plus interactive propNav 3D replay</td>
  </tr>
  <tr>
    <td><b>Biggest gap</b></td>
    <td>Verified input data and field validation rules</td>
  </tr>
  <tr>
    <td><b>Best way to help</b></td>
    <td>Review the open help wanted issues</td>
  </tr>
</table>

## Help wanted

This project needs people who can help turn the current simulator into something more useful.

Open help requests:

1. [Define the minimum simulation data set](https://github.com/DeerSpotter/LaunchControl/issues/1)
2. [Validate TXYZ column mappings for propNav replay files](https://github.com/DeerSpotter/LaunchControl/issues/2)
3. [Improve interactive 3D replay controls](https://github.com/DeerSpotter/LaunchControl/issues/3)
4. [Add verified example profiles](https://github.com/DeerSpotter/LaunchControl/issues/4)
5. [Document propNav and threeD source assumptions](https://github.com/DeerSpotter/LaunchControl/issues/5)

Good first contribution types:

```text
field lists
unit definitions
example profiles
TXYZ column maps
3D viewer usability fixes
source documentation
validation rules
```

## What is implemented

LaunchControl currently includes:

1. A local Tkinter desktop GUI.
2. Launcher hardware profile entry.
3. Missing data detection.
4. System Matrix dashboard.
5. Libraries tab for loaded reference sources.
6. propNav case selector.
7. Direct discovery of bundled `propNav/` and `threeD/` folders.
8. TXYZ replay file loading.
9. Named missile and target track parsing.
10. Interactive 3D replay inside the Visual Simulation tab.
11. Active line drawing during replay.
12. Mouse drag rotation, mouse wheel zoom, and toolbar pan.
13. Windows batch launcher with dependency install check.

## Main workflow

1. Run the app.
2. Open the propNav Simulation tab.
3. Select an available propNav case.
4. Open the Visual Simulation tab.
5. Press Play 3D Replay.
6. Rotate, pan, and zoom into the simulated trajectory lines.
7. Review the System Matrix to see what launcher profile data is still missing.

## Run on Windows

Use the batch file:

```bat
launch_launchcontrol.bat
```

The batch file checks for Python, checks for `matplotlib` and `numpy`, installs them if needed, and then runs the app.

Manual install:

```bat
python -m pip install matplotlib numpy
python launchcontrol_app.py
```

## Run with uv

```bash
uv sync
uv run launchcontrol_app.py
```

## Included project folders

The repository includes these external reference folders:

```text
propNav/
threeD/
```

See [docs/source-audit.md](docs/source-audit.md) for a short audit of which parts are used for replay, which parts are reference-only, and which generated files should stay untracked.

LaunchControl discovers trajectory replay files from:

```text
sample_data/propnav
propNav/out
propNav
threeD/txyz
threeD/out
threeD
```

The app looks for files such as:

```text
TXYZ.OUT.1240
TXYZ.OUT.1243
TXYZ.OUT.1246
TXYZ.OUT.2130
TXYZ.OUT.2230
```

## propNav replay support

The propNav Simulation tab shows:

1. Case ID.
2. Expected TXYZ file.
3. Navigation constant.
4. Target turn value.
5. Replay availability.
6. Point count.
7. Case assumptions.
8. Named missile and target track status.
9. Source path.
10. Parser notes.

The Visual Simulation tab draws the selected replay as an active 3D simulation. The path is drawn progressively while the replay is running.

3D controls:

```text
Play 3D Replay
Step 3D Replay
Reset 3D Replay
Reset 3D View
Speed selector
Mouse drag to rotate
Mouse wheel to zoom
Toolbar pan and zoom
Spacebar to play or pause
R or Home to reset view
```

## Launcher hardware profile

Hardware profiles are JSON files stored in:

```text
hardware_profiles/
```

The included incomplete profile is useful for seeing how the readiness checker reports missing data:

```text
hardware_profiles/example_incomplete_launcher.json
```

The complete example can be loaded from the GUI using:

```text
Fill Example Set
```

## System Matrix

The System Matrix tab summarizes readiness for:

1. Launcher Frame.
2. Launch Interface.
3. Actuation.
4. Power Budget.
5. Controller I/O.
6. Sensors and Verification.
7. Safety Interlocks.
8. Launcher State Machine.
9. Fault Tests.
10. Simulation Inputs.
11. Sensor Display Events.
12. Visual Asset Library.
13. External Simulation Stack.
14. Readiness Report.

Each row explains:

1. Completion status.
2. Blocking items.
3. Next required input.
4. Why the item matters.
5. Required inputs.
6. Related tests.
7. Open issues.

## Libraries tab

The Libraries tab shows loaded reference sources and explains:

1. What the source provides.
2. What it is useful for.
3. What is still missing.
4. Recommended next step.
5. Raw metadata.
6. Source path.

Sources can include:

```text
Savage built in catalog
Savage local assets
propNav trajectory files
Sensor display event batches
```

## Missing data checklist

The project still needs verified answers for:

| Area | Needed |
|---|---|
| Profile fields | Required versus optional fields |
| Units | Unit system and conversion rules |
| Validation | Acceptable min and max values |
| TXYZ files | Verified column maps |
| Replay viewer | Better camera and inspection controls |
| Examples | Clean fictional example profiles |
| Source audit | propNav and threeD file purpose notes |

## Sensor display events

Neutral sensor display events can be loaded from:

```text
sample_data/sensor_events
```

These records are for display and matrix status only. They do not create hardware commands or operational behavior.

## Test

```bash
python -m pytest
```

## Safe scope

This repository is intended for:

1. Local simulated architecture studies.
2. Hardware profile completeness checks.
3. Educational GUI visualization.
4. User defined controller data points.
5. Fictional scenario playback.
6. External trajectory replay inspection.
7. Non operational system modeling.

This repository is not intended for:

1. Real equipment control.
2. Live targeting.
3. Live radar or RF operation.
4. Classified or restricted data.
5. Circumventing export control or safety review.
6. Autonomous operational decision making.

## Current architecture

```mermaid
flowchart LR
    A[User hardware profile] --> B[Readiness checker]
    B --> C[System Matrix]
    D[propNav TXYZ replay] --> E[Named track parser]
    E --> F[Interactive 3D replay]
    C --> G[Readiness report]
```

## Documents

Program architecture:

[docs/architecture.md](docs/architecture.md)

Source audit for bundled external replay inputs:

[docs/source-audit.md](docs/source-audit.md)

Original research stack:

[docs/open-source-fire-control-stack.md](docs/open-source-fire-control-stack.md)

External archive workflow:

[external_archives/README.md](external_archives/README.md)

Release notes:

[docs/releases/v0.1.0.md](docs/releases/v0.1.0.md)

## Suggested topics

Use these GitHub repository topics:

```text
simulation
tkinter
python
matplotlib
3d-visualization
trajectory-replay
propnav
system-matrix
readiness-checker
help-wanted
```

## Important note

LaunchControl here means a local launcher hardware builder, readiness matrix, and simulated trajectory replay viewer. It does not mean operational control software.
