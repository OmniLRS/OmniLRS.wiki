# Robot Physics Models

Out of the box Isaac Sim provides powerful physics-based simulation capabilities for 
- camera / LiDAR / vision-based sensors
- joint / force / contact sensors
- orientation / angular velocity / acceleration / Inertial Measurement Unit sensors

However, real missions include other sensors and perform other measurements that are necessary for the success of the mission goals. For example, Thermal, Power and Radio functions are critical to the decision making process of lunar rover operators. 

A key emphasis of these models for OmniLRS is to keep the real-time execution guarantee needed for human-in-the-loop and operator training use cases. The approach is to distill domain knowledge to be physically realistic (operationally relevant) while controlling computational complexity.


## Base Class
The Robot Physics Models framework of OmniLRS provides a consistent interface to use and create models. All models inherit from the abstract base class `RobotPhysicsModel` (see `src/subsystems/robot_physics_models/robot_physics_model.py`), which defines a four-step lifecycle:

1. `initialize(*args, **kwargs)` Called once before the first compute step. Subclasses declare model-specific configuration arguments (battery capacity, device list, etc.).
2. `set_inputs(*args, **kwargs)` Provide the inputs needed for the next compute step (rover/sun orientations, OBC state, etc.).
3. `compute(dt)` Advance the model state by `dt` seconds using the stored inputs.
4. `get_outputs() -> dict` Return current model outputs (sensor readings, telemetry).

This consistent contract makes it easy to swap in another model or to unit-test any model in isolation (see the `run_*_test()` / `sweep_*()` helpers shipped in each model file).

<img width="720" height="340" alt="OmniLRS-RobotPhysicsModel" src="https://github.com/user-attachments/assets/174e097f-35af-4ee9-9f67-4a53aea14b68" />

## Currently Available Models

Reference implementations live in `src/subsystems/robot_physics_models/`. 

### Power Model

Tracks the battery state-of-charge over time as the net of solar input power and total device + motor load.

- **Solar input power**: a per-step *view factor* is computed between the Sun direction and the solar-panel normal. The panel normal depends on the deployment state (`DEPLOYED` vs `STOWED`) and is rotated by the rover yaw.
- **Loads**: each registered `Device` reports a `(min, max)` current draw. Devices contribute `min` when `OFF`, `max` when `ON`, and `max + DEVICE_FAULT_EXTRA_POWER` when in `FAULT`. Motor power is added when the OBC is in the `MOTOR` state.
- **Battery**: charge integrates net power over `dt`. Battery voltage is interpolated from a discrete `(percentage, voltage)` discharge curve. A `DC_DC_EFFICIENCY` factor models conversion losses from the raw battery bus to the 5 V regulated bus.
- **Inputs**: `rover_position`, `sun_position`, `rover_yaw_deg`, `solar_panel_state`, `is_in_motor_state`.
- **Outputs**: `net_power`, `solar_input_current_measured`, `battery_percentage_measured`, `battery_voltage_measured`, `motor_currents_measured`, `total_current_out_measured`, and per-device `device_currents_measured`. All "measured" values have configurable Gaussian noise added.

Note that all internal computations are done in energy terms (Watts over time). Measured output values (Volts and Amperes), with noise, are then derived from that internal conservation-of-energy model.

### Radio Model

Proof-of-concept model that relates rover–lander separation distance to received signal strength.

- Computes the Euclidean distance between rover and lander, then interpolates RSSI between `BEST_RSSI` (at distance 0) and `WORST_RSSI` (at `REFERENCE_DISTANCE`) using a *quadratic* falloff in normalized distance. Gaussian noise (`NOISE` dB) is added to the result.
- **Inputs**: `lander_position`, `rover_position`.
- **Outputs**: `rssi` (in dBm).

### Thermal Model

Lumped-node thermal model of a six-faced box (axis-aligned ±X, ±Y, ±Z faces).

- For each face, a *view factor* to the Sun is computed.
- The view factor is mapped through a sigmoid (`SIGMOID_GAIN`) to a **target temperature** between `MIN_TEMP` and `MAX_TEMP`. Each face temperature follows a first-order lag toward that target with time constant `TIME_CONSTANT`.
- **Inputs**: `rover_position`, `sun_position`, `rover_yaw_deg`.
- **Outputs**: a dict mapping each face name (and any extra nodes added by subclasses) to a temperature in °C, with configurable Gaussian measurement noise.

### OBC Metrics Model

Simulates on-board computer telemetry as a function of the OBC state.

- CPU / RAM / Disk usage are driven by three `Enum` tables (`LOW`, `MEDIUM`, `HIGH`). The active level is selected from the current `ObcState`: `CAMERA → HIGH`, `MOTOR → MEDIUM`, anything else → `LOW`. Uniform noise is added and the value clamped to `[0, 100]`.
- Uptime is reset on transitions through `ObcState.OFF` and returned modulo 2³² seconds.
- **Inputs**: `state` (an `ObcState`).
- **Outputs**: `cpu_usage`, `ram_usage`, `disk_usage`, `uptime`.

## Customizing Models

Mission-specific overrides for the Chandrayaan-3 Pragyaan rover serve as a working example of how to customize the defaults for another rover. See `src/mission_specific/pragyaan/subsystems/*_model.py`.

Additional models that are not part of the reference set can also be added, leveraging the same framework. For example, a Pragyaan-specific science-payload model returning neutron counts is implemented in `src/mission_specific/pragyaan/subsystems/neutron_spectrometer_model.py`. It returns a higher baseline count (~200) on "dry" regolith and a depressed count (~50) when the rover is flagged as `is_near_water`, both with Gaussian noise. This demonstrates how a mission can ship payload-specific physics that lives outside the shared `src/subsystems/robot_physics_models/` tree.

## Subsystems Handler

The interface for handling the above described models is implmeneted through `RobotSubsystemsHandler` abstract class. It implements elementary functions such as the ones for retrieving the power or thermal statuses from the physics models. See `src/subsystems/robot_subsystems_handler.py` for implementation details.

Each robot's physics models may differ, therefore, a mission-specific subsystems handler should be implemented that is specifically customized for that use-case. Take a look at the implementation of `PragyaanSubsystemsHandler` for the reference implementation of a specific subsystems handler that utilizes concepts provided by `RobotSubsystemsHandler`.

Take a look at the diagram showcasing the layered architecture of the subsystems handler concept and the physics models.

<img width="900" height="560" alt="OmniLRS-SubsystemsHandler" src="https://github.com/user-attachments/assets/ea79c2c4-38ec-49a4-942c-dc295a92c38d" />


## Roadmap

1. Increased Accuracy

The current models focus on showcasing the infrastructure for multi-physics simulation in OmniLRS. Within this framework, more realistic models can easily be switched in by subclassing. We also plan to provide reference implementations of additional physics models. For example, using Isaac Sim RTX ray tracing for the computation of view factors in the solar panel power generation and thermal models.

2. Parallel Execution

The current implementation expects all functions to return ~ immediately and not block other execution steps. However, as model complexity grows (to provide higher accuracy), this assumption will no longer be valid.
For these cases we plan to spin separate threads for each high-computation model. For example, the thermal model results take a long time to compute but are not needed at every simulation timestep. A thermal model thread would get new inputs from the simulation every, e.g., 30 seconds and provide updated outputs at the next 30 second window. This is acceptable for temperature measurements that do not change rapidly, and preserves the real-time requirement of the overall simulation.