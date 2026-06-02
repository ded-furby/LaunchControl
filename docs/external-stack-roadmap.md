# External Stack Integration Roadmap

LaunchControl is launcher focused first. The core program should remain useful without heavy external dependencies.

The stronger open source stacks should be added as optional adapters, not copied into this repository.

## Priority 1: Launcher hardware completeness

Already started:

1. Hardware readiness schema.
2. I/O requirement analysis.
3. Power budget analysis.
4. Sensor coverage analysis.
5. Approximate actuation geometry analysis.
6. Launcher state machine.
7. Fault case readiness.
8. Markdown report export.

## Priority 2: Stone Soup adapter

Purpose:

1. Convert synthetic observations into Stone Soup detections.
2. Run a real tracker.
3. Return track estimates to the LaunchControl GUI.

Status:

```text
not implemented
```

## Priority 3: RocketPy adapter

Purpose:

1. Use RocketPy for higher quality trajectory and environment simulation.
2. Replace the current toy vehicle path with a real Python dynamics library.

Status:

```text
not implemented
```

## Priority 4: JSBSim adapter

Purpose:

1. Support a deeper 6 degree of freedom dynamics host.
2. Use external model files instead of hard coded toy motion.

Status:

```text
not implemented
```

## Priority 5: Open DIS adapter

Purpose:

1. Export simulation state as distributed simulation messages.
2. Import scenario state from another simulation host.
3. Support replay and external visualization.

Status:

```text
not implemented
```

## Priority 6: DCS and Skynet IADS study path

Purpose:

1. Use DCS or Skynet IADS only as scenario and operator logic references.
2. Keep LaunchControl independent from DCS.

Status:

```text
research reference only
```

## Design rule

Do not copy large external repositories into LaunchControl. Use dependency adapters, document licenses, and keep the launcher builder usable as a standalone app.
