# Getting started

In this page we'll explore how you can start a simulation!

> [!IMPORTANT]
> Before running the simulation, make sure you have completed the Installation steps, including initializing the git submodules and pulling LFS assets.

Our simulation uses [hydra](https://hydra.cc/docs/intro/) to manage the configuration of the different simulation elements.

Our base config is organized around 4 main files:
- [environment](../environments/Environments.md): Defines everything that deals with the environment to be simulated.
- [mode](../modes/Modes.md): Defines the mode: ROS2, Yamcs, Zenoh or synthetic data generation (SDG).
- [rendering](../rendering/Rendering.md): Defines everything that relates to the rendering.
- [physics](../physics/Physics.md): Defines everything that relates to the physics engine.

## Example commands

1. Install OmniLRS with Pixi (refer to [Installation](installation)). Use the commands that follow in the root folder of the OmniLRS repository.

2. Run the default lunalab scene using:
```bash
pixi run -e ros2 ros2 robot=ex1
```
This command is the same as `python run.py mode=ROS2 environment=lunalab robot=ex1` in the `ros2` Pixi environment. It starts the lunalab environment in ROS2 mode, with the EX1 robot and ray traced rendering. The ROS2, Yamcs and Zenoh modes must have a robot. Set it with `robot=<name>` (a file in `cfg/robot`).

3. Similarly, you can run the lunaryard or largescale environments by using:
```bash
pixi run -e ros2 ros2 robot=ex1 environment=lunaryard_20m
# and
pixi run -e ros2 ros2 robot=ex1 environment=largescale
```

> [!TIP]
> The first time loading a scene can take a few minutes (depending on the scene and your hardware) due to Isaac Sim preparing the cache. Next loads will be much faster. 

> [!TIP]
> Once the simulation is fully loaded and the Isaac Sim asset tree is populated, select the 'Robots' and press 'F' on your keyboard: this will center the scene on the robot

4. You can send commands via ROS2 to have the rover move in the environment. The EX1 uses Ackermann steering. It subscribes to `/ackermann_cmd` (`ackermann_msgs/msg/AckermannDriveStamped`), not to `/cmd_vel`. Open a new terminal with ROS 2 Jazzy and the `ros-jazzy-ackermann-msgs` package. Then send a speed (m/s) and a steering angle (rad):
```bash
# <in a new terminal, with ROS 2 Jazzy and ros-jazzy-ackermann-msgs>
ros2 topic pub --rate 10 /ackermann_cmd ackermann_msgs/msg/AckermannDriveStamped "{drive: {speed: 0.5, steering_angle: 0.2}}"
ros2 topic pub --once /ackermann_cmd ackermann_msgs/msg/AckermannDriveStamped "{drive: {speed: 0.0, steering_angle: 0.0}}"
```

5. Other Example: driving the Husky with the keyboard. To do this, use the Husky with its ROS 2 USD: Use the teleop node (which publishes on `/cmd_vel`)

```bash
pixi run -e ros2 ros2 robot=husky environment.robots_settings.parameters.usd_path=assets/USD_Assets/robots/ros2_husky_PhysX_vlp16.usd
# <in a new terminal, with ROS 2 Jazzy>
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```



> [!TIP]
> You can start the default Isaac Sim app with `pixi run isaacsim`. This gives you the GUI with access to the OmniLRS assets folder and the same environment as the full OmniLRS simulation stack. Useful for editing USD assets, testing and working on small parts that don't require the full OmniLRS stack!

## More examples

Deformable lunalab:
```bash
pixi run -e ros2 ros2 robot=ex1 environment=lunalab_deformable
```

Deformable lunaryard:
```bash
pixi run -e ros2 ros2 robot=ex1 environment=lunaryard_20m_deformable
```

Larger lunaryard:
```bash
pixi run -e ros2 ros2 robot=ex1 environment=lunaryard_40m
```

## Helpful Hints for Running with the Native Installation

The Pixi tasks are in `pixi.toml`. Select the Pixi environment of each task with `-e`: `pixi run -e <environment> <task>`. Put the Hydra configuration arguments after the task, for example `pixi run -e ros2 ros2 robot=ex1 environment=lunaryard_40m`.
