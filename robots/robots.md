# Robots

This section explains how robots are integrated to OmniLRS.

> [!NOTE]
> Isaac Sim provides many ways to import, create, or modify existing robots. This can be done through a URDF importer, a mujoco importer, or an Onshape importer. Robots can also be rigged manually from within the UI. We encourage anyone non-familiar with Isaac Sim to [take a look at Isaac Sim's comprehensive suite of tutorials](https://docs.isaacsim.omniverse.nvidia.com/latest/importer_exporter/importer_exporter_tutorials.html).

## Robots and Where to Find Them

By default, we provide two robots to be used in the simulation. These are generic non-space robots.
The reasoning behind that is that Space hardware is so unique that end-users would first start using such generic off-the-shelf robots and then move to using their highly specialized as design progresses.
Hence we settled with two popular options from [ClearPath Robotics](https://clearpathrobotics.com/) (the Husky and the Jackal), which we fitted with a basic suite of sensors.

Available robots & sensor payloads:
- Husky:
  - Velodyne VLP16: `ros2_husky_PhysX_vlp16.usd`
  - Velodyne VLP16 + RGB + Depth + IMU: `ros2_husky_PhysX_vlp16_mono_depth_imu.usd`
- Jackal:
  - Velodyne VLP16: `ros2_jackal_PhysX_vlp16.usd`
  - Velodyne VLP16 + RGB Left + RGB Right + IMU: `ros2_jackal_PhysX_vlp16_stereo.usd`

> [!CAUTION]
> The USD of these robots include omnigraphs for ROS2. This makes them compatible with SpaceROS.
> When using the mode=Yamcs, use the USD with 'no_graph' in the name, e.g. 
> usd_path: assets/USD_Assets/robots/pragyaan/nograph_pragyaan.usd  

> [!NOTE]
> This list of robots will grow in the coming month as more robots are contributed into OmniLRS. We are planning on adding Leo Rovers and Quadrupeds in the near future.

> [!IMPORTANT]
> the USD containing the robot must be structured with the name of the robot as the top-level prim and set to 'default prim'. It cannot be nested under other prims (such as Root or World). 

## Selecting the Robot

To select the robot used when starting a simulation, you need to edit the `robot_settings` inside the environment config.

Arguments:
- `robots_root`: `(str)`, The path where the robot is generated in the scene.
- `parameters`: `(RobotsParameters)`, parameters defining a robot (see below).


To define a robot, use the following arguments:
- `robot_name`: `(str)`, the name of the robot. It's mostly used to teleport it or reset it.
- `usd_path`: `(str)`, the path of the robot USD.
- `pose`:
  - `position`: `(float,float,float)` x, y, z position.
  - `orientation`: `(float,float,float,float)` w, x, y, z quaternion.
- `base_link`: `(str)` core link that defines the position of the robot
- `target_links`: `(list(str))` The links used to compute the deformation forces when derforming terrains.

Example:
```yaml
robots_settings:
  robots_root: "/Robots"
  parameters:
    robot_name: husky
    usd_path: assets/USD_Assets/robots/ros2_husky_PhysX_vlp16.usd
    pose:
      position: [5.0, 5.0, 0.5]
      orientation: [1, 0, 0, 0]
    base_link: "base_link"
    target_links: ["front_left_wheel_link", "front_right_wheel_link", "rear_left_wheel_link", "rear_right_wheel_link"]
```

> [!IMPORTANT]
> For the large scale environments the position and orientation of the robot is ignored and the `starting_position` parameter is used instead.
> The Z position of the robot is computed automatically.

> [!IMPORTANT]
> To simplify (and sanitize), from OmniLRS v3 we only support one robot at a time. If your use case requires more than one robot, open an issue explaining your use case!

## Default Robots

Since an environment is not much use without a robot, environment configuration files in `cfg/environment` typically include a default robot with the key `robot_settings`

However, common use cases require changing the robot or changing the settings of that robot often (e.g the starting pose of the robot) while the rest of the environment configuration stays the same. 

For that purpose, define a separate robot configuration in `cfg/robot` and start the simulation by specifying `robot=your_config`, e.g:

`isaacpy run.py environment=lunaryard robot=pragyaan`

Under the hood, at runtime, that robot config is inserted into the environment config. 
if `robot_settings` is already specified in the environment config, it is optional to use a robot config.
And if both are specified: the robot_settings in the environment config will be overwritten by the robot_settings in the robot config


## Additional Arguments

In `Yamcs` mode, these additional arguments are used to better simulate the rover's behavior:
- `dimensions`: used for computing driving parameters
  - `width`: `(float)` robot width in meters.
  - `length`: `(float)` robot length in meters.
- `turn_speed_coef`: `(float)` coefficient used to adjust spot turn speed.
- `wheel_joints`: names of the joint for sending the velocity target speeds for driving
  - `left`: `(list(str))` joint names for the left wheel set.
  - `right`: `(list(str))` joint names for the right wheel set.
- `pos_relative_to_prim`: `(str)` prim path used as the reference frame for reporting the position of the rover.
- `camera`:
  - `prim_path`: `(str)` prim path to the camera sensor used by Yamcs mode.
  - `resolutions`:
    - `low`: `(list(int,int))` low-resolution output `[width, height]` in pixels.
    - `high`: `(list(int,int))` high-resolution output `[width, height]` in pixels.
- `imu_sensor_path`: `(str)` prim path to the IMU sensor.
- `solar_panel_joint`: `(str)` name of the solar panel joint in the robot articulation.

Example:
```yaml
dimensions:
  width: 1.6 # m
  length: 1.5 # m
pos_relative_to_prim: "/StaticAssets/lander"
wheel_joints:
  left: ["wheel_fl", "wheel_ml", "wheel_bl"]
  right: ["wheel_fr", "wheel_mr", "wheel_br"]
camera:
  prim_path: "/Robots/pragyaan/Body/body_main/depth_cam"
  resolutions:
    low: [320, 240]
    high: [1440, 1080]
imu_sensor_path: "/Robots/pragyaan/base_link/Imu_Sensor"
turn_speed_coef: 19
solar_panel_joint: "solarJoint"  # finds it within the main robot articulation
```
