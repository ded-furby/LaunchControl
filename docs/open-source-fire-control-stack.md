# Open Source Fire Control Style Simulation Stack

This document combines public GitHub project ideas into a safe educational architecture for a launch control and fire control style simulator.

The goal is not to recreate real systems. The goal is to understand the software pattern behind the chain:

```text
sensor observation -> track estimate -> engagement decision -> launch sequence -> vehicle dynamics -> replay and analysis
```

## 1. What real systems are being abstracted

Public missile defense documents reference several major system categories:

1. C2BMC style command and battle management.
2. GMD fire control style interceptor tasking.
3. THAAD TFCC style fire control and communications.
4. Aegis Weapon System style integrated sensor and weapon control.
5. MEADS BMC4I style distributed fire unit command.

For this repository, those names are only used as architecture inspiration. The educational version should use fictional assets, fictional ranges, toy parameters, and public simulation concepts.

## 2. Recommended safe architecture

```mermaid
flowchart TD
    S1[Sensor simulator] --> T1[Measurement normalizer]
    T1 --> T2[Track filter]
    T2 --> T3[Track quality gate]
    T3 --> E1[Engagement manager]
    E1 --> L1[Launch control simulator]
    L1 --> V1[Vehicle dynamics simulator]
    V1 --> R1[Replay and visualization]
    E1 --> R1
    T2 --> R1
```

### Layer responsibilities

| Layer | Purpose | Safe implementation idea |
|---|---|---|
| Sensor simulator | Produce synthetic observations | Use generated positions, noise, and missed detections |
| Measurement normalizer | Convert raw observations into common messages | Use JSON messages with fictional fields |
| Track filter | Estimate object state | Use Kalman filters or particle filters against synthetic data |
| Track quality gate | Decide if track is stable enough for simulation | Require confidence, covariance, and age thresholds |
| Engagement manager | Choose simulated response path | Use toy scoring rules, not real tactics |
| Launch control simulator | Sequence fictional launch events | Simulate states like safe, armed, countdown, launched, abort |
| Vehicle dynamics | Move simulated vehicle through environment | Use public flight dynamics libraries or simplified equations |
| Replay and visualization | Explain what happened | Store events and render timeline diagrams |

## 3. Strong public repositories to study

### RadarSimPy

RadarSimPy is useful for radar signal and detection simulation. It can represent the sensor side of the stack.

Use it for:

1. Synthetic radar observations.
2. Detection logic.
3. Noise and measurement behavior.
4. Scenario input for tracking systems.

Repository:

https://github.com/radarsimx/radarsimpy

### Stone Soup

Stone Soup is one of the strongest public projects for target tracking and state estimation. It includes Kalman filtering, data association, multi target tracking, and sensor fusion examples.

Use it for:

1. Track filtering.
2. Track management.
3. Sensor fusion.
4. Track confidence scoring.
5. Educational explanation of estimation quality.

Repository:

https://github.com/dstl/Stone-Soup

### RocketPy

RocketPy is useful for flight dynamics and trajectory simulation in a non weapon context. It is appropriate for modeling fictional launch vehicle motion, environmental effects, and replay outputs.

Use it for:

1. Launch trajectory study.
2. Vehicle state generation.
3. Wind and atmosphere effects.
4. Simulation visualization.

Repository:

https://github.com/RocketPy-Team/RocketPy

### JSBSim

JSBSim is a flight dynamics model engine that can support aircraft, rockets, and other vehicles. It is useful if the repo grows beyond simple trajectories and needs a more formal dynamics engine.

Use it for:

1. Vehicle dynamics.
2. Control surface or actuator style simulations.
3. Scenario replay.
4. Integration with visualization tools.

Repository:

https://github.com/JSBSim-Team/jsbsim

### Open DIS

Open DIS is useful for distributed simulation messaging. It provides examples for combat simulation events such as entity state, fire, and detonation messages. For this repo, use it only as a study source for simulation interoperability patterns.

Use it for:

1. Distributed simulation messages.
2. Event format ideas.
3. Replay and training simulator architecture.
4. Connecting independent simulation components.

Repository:

https://github.com/open-dis/open-dis

Tutorial repository:

https://github.com/open-dis/dis-tutorial

### Skynet IADS

Skynet IADS is a DCS integrated air defense simulation script. It is useful as an architecture reference for command centers, radar nodes, SAM sites, and network degradation behavior.

Use it for:

1. Command node dependency study.
2. Sensor to shooter architecture.
3. Degraded network behavior.
4. Educational air defense simulation patterns.

Repository:

https://github.com/walder/Skynet-IADS

### DCS gRPC

DCS gRPC provides an external control and integration layer for DCS missions. It is useful as a pattern for controlling a simulator from external software.

Use it for:

1. Scenario control.
2. External automation interface design.
3. Simulation state extraction.
4. Test harness ideas.

Repository:

https://github.com/DCS-gRPC/rust-server

### OpenEaagles

OpenEaagles is a simulation framework oriented around aerospace and defense modeling. It can be studied for architecture patterns and simulation object modeling.

Use it for:

1. Simulation object framework ideas.
2. Scenario structure.
3. Event driven simulation.
4. Training simulator architecture.

Repository:

https://github.com/doughodson/OpenEaagles

### THAAD Simulation

The THAAD Simulation project is one of the closest public examples of a full educational chain. It includes synthetic radar behavior, filtering, launch logic, interceptor simulation, and guidance concepts.

Use it for:

1. End to end educational architecture comparison.
2. How to connect radar, filter, engagement, and vehicle simulation.
3. How to document limitations clearly.
4. How to avoid claiming real world fidelity.

Repository:

https://github.com/YehiaGewily/THAAD-Simulation

### Hlynr Intercept

Hlynr Intercept explores radar based missile defense simulation using reinforcement learning. It is more AI oriented, but it is useful for seeing how others turn interceptor problems into simulation environments.

Use it for:

1. Reinforcement learning environment structure.
2. Observation and action space design.
3. Synthetic engagement simulation.
4. Evaluation metrics.

Repository:

https://github.com/RomanSlack/Hlynr_Intercept

### propNav

propNav is useful for studying proportional navigation at a simplified level.

Use it for:

1. Guidance law concept study.
2. Intercept geometry visualization.
3. Toy interceptor behavior.
4. Comparison against non guided motion.

Repository:

https://github.com/gedeschaines/propNav

## 4. Recommended repository direction

The cleanest path for LaunchControl is not to copy any of these projects. Instead, use them as references and build small isolated modules.

Recommended modules:

```text
launchcontrol/
  sensor_sim/
  tracking/
  engagement/
  launch_sequence/
  vehicle_sim/
  replay/
  scenarios/
  docs/
```

## 5. First prototype idea

Build a fictional launch control simulator using only synthetic data.

### Scenario

A fictional object moves through a two dimensional training range. A fictional sensor reports noisy position measurements. A tracker estimates the object's state. An engagement manager decides whether the track is stable enough for a simulated launch sequence. The launch sequence progresses through safe states and records every transition. A toy vehicle model is launched in the simulator and the entire scenario is replayed.

### Prototype states

```mermaid
stateDiagram-v2
    [*] --> Safe
    Safe --> TrackObserved
    TrackObserved --> TrackConfirmed
    TrackConfirmed --> SimulatedLaunchAuthorized
    SimulatedLaunchAuthorized --> Countdown
    Countdown --> Launched
    Countdown --> Aborted
    Launched --> ReplayComplete
    Aborted --> ReplayComplete
    ReplayComplete --> [*]
```

## 6. Safety boundaries for code

Implementation should stay inside these limits:

1. Use fictional coordinate systems.
2. Use toy distances and toy timing.
3. Use synthetic observations only.
4. Do not connect to real sensors.
5. Do not include real tactics, real doctrine, or real operational parameters.
6. Do not include real launch authorization workflows.
7. Do not include real target classification or target selection logic.
8. Make every demo visibly educational and non operational.

## 7. Practical next files to add

1. `docs/architecture.md`
2. `docs/repo-shortlist.md`
3. `docs/safety-boundaries.md`
4. `scenarios/simple-training-range.json`
5. `launchcontrol/launch_sequence/state_machine.py`
6. `tests/test_launch_sequence.py`

## 8. Best first implementation target

Start with the launch sequence state machine. It is the safest and most central part of the repository.

A good first state machine should support:

1. Safe.
2. Track observed.
3. Track confirmed.
4. Simulated launch authorized.
5. Countdown.
6. Launched.
7. Aborted.
8. Replay complete.

Every transition should require an explicit event and should be recorded into a replay log.
