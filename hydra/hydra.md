# How to Hydra

## Concept
Hydra allows combining multiple YAML files into a single configuration, changing the value of one of the file's parameters at runtime via the command line and performing simple logic operations inside the YAML file.

Our default configuration is:
```yaml
defaults:
  - _self_
  - environment: lunalab
  - rendering: ray_tracing
  - mode: ROS2
  - optional dataset: null
  - physics: default_physics
  - optional robot: null
  - optional controller: null
  - optional static_assets: null

hydra:
  output_subdir: null
  run:
    dir: .
```

This means that running:
```bash
pixi run -e ros2 python run.py robot=ex1
```

Will result in running the simulation using the following configs:
- cfg/environment/lunalab.yaml
- cfg/rendering/ray_tracing.yaml
- cfg/mode/ROS2.yaml
- cfg/physics/default_physics.yaml
- cfg/robot/ex1.yaml

The ROS2, Yamcs and Zenoh modes must have a robot (`robot=<name>`). There is no default robot.

## Examples
To use a different mode, one could run:
```bash
pixi run python run.py mode=SDG
```
This will load the `cfg/mode/SDG.yaml` file instead of the ROS2 one.
The same logic applies to the rest of the configs. 

To override a single parameter one could run:
```bash
pixi run -e ros2 python run.py robot=ex1 rendering.renderer.headless=True
```
This only changes the `headless` value in the rendering configuration.

```bash
pixi run -e ros2 python run.py robot=ex1 environment=lunaryard_20m environment.stellar_engine_settings.start_date.year=2023
```
This will change the year of the starting date of the stellar engine.


Now that you know Hydra's basics, jump into how it is used to configure the different [Modes](modes) and [Environments](environments).
