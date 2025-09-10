# Getting started:

In this page we'll explore how you can start a simulation!

First, let's briefly see how configurations are managed.
Our simulation uses hydra to manage the configuration of the differement simulation element.

> [!TIP]
> Learn more about hydra [here](https://hydra.cc/docs/intro/)!

Our base config is organized around 4 main files:
- [environment](../environments/Environments.md): Defines everything that deals with the environment to be simulated.
- [mode](../modes/Modes.md): Defines what mode should be use, ROS1, ROS2, or synthetic data generation.
- [rendering](../rendering/Rendering.md): Defines everything that relates to the rendering.
- [physics](../physics/Physics.md): Defines everything that relates to the physics engine.

> [!CAUTION]
> The following assumes you are running ROS2 (or SpaceROS). While the code has ROS1 compatibility, we do not provide base configs or robots for ROS1.

## Example commands

> [!IMPORTANT]
> We strongly recommend using docker. If you are using the native installation instead, see helpful hints at the end of this page.


1. Run the OmniLRS docker container:
```bash
./omnilrs.docker/run_docker.sh
```
You can then run every command inside the docker.

2. Run the default lunalab scene using:
```bash
/isaac-sim/python.sh run.py
```
This is equivalent to `/isaac-sim/python.sh run.py environment=lunalab` and will launch a lunalab environment with ROS2 and ray_traced rendering.

3. Similarly, you can run the lunaryard or largescale environments by using:
```bash
/isaac-sim/python.sh run.py environment=lunaryard_20m
# and
/isaac-sim/python.sh run.py environment=largescale
```
> [!TIP]
> Once the simulation is fully loaded and the isaacsim asset tree is populated, select the 'Robots' and press 'F' on your keyboard: this will center the scene on the robot

> [!TIP]
> The first time loading a scene can take a few minutes (depending on the scene and your hardware) due to isaacsim preparing the cache. Next loads will be much faster. 

> [!TIP]
> To learn more about how to run different scenes and different rovers please refer to the [Wiki Configuration Page](https://github.com/OmniLRS/OmniLRS/wiki/Configuration)!

3. You can send commands via ROS to have the rover move in the environment. For example, it's convenient to use the ROS2 keyboard teleop package. One way to do that is to open a new terminal, and exec into the already running docker container:
```bash
# <in a new terminal>
docker exec -it isaac-sim-omnilrs-container /bin/bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

> [!TIP]
> You can run the default IsaacSim app from the OmniLRS docker container as well. This gives you the GUI with access to the OmniLRS assets folder and the same environment as the full OmniLRS simulation stack. Useful for editing USD assets, testing and working on small parts that don't require the full OmniLRS stack! Just run `/isaac-sim/runapp.sh`

## More examples

Deformable lunalab:
```bash
/isaac-sim/python.sh run.py environment=lunalab_deformable
```

Deformable lunaryard:
```bash
/isaac-sim/python.sh run.py environment=lunaryard_20m_deformable
```

Larger lunaryard:
```bash
/isaac-sim/python.sh run.py environment=lunaryard_40m
```

## Helpful Hints for Running with the Native Installation

> [!IMPORTANT]
> If you are using the native installation,
please follow the ROS2 installation process in particular [this part](https://docs.omniverse.nvidia.com/isaacsim/latest/installation/install_ros.html#enabling-the-ros-bridge-extension)
> Make sure Nucleus is running.
> Make sure ROS2 is sourced **before running the simulation**.


To run isaac use the same commands as above but replace the `/isaac-sim/python.sh` used in docker with `~/.local/share/ov/pkg/isaac_sim-2023.1.1/python.sh`
