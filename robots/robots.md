# Robots

This section explains how robots are integrated to OmniLRS.

> [!NOTE]
> Isaac Sim provides many ways to import, create, or modify existing robots. This can be done through a URDF importer, a mujoco importer, or an Onshape importer. Robots can also be rigged manually from within the UI. We encourage anyone non-familiar with Isaac Sim to [take a look at Isaac Sim's comprehensive suite of tutorials](https://docs.isaacsim.omniverse.nvidia.com/latest/importer_exporter/importer_exporter_tutorials.html).

## Robots and Where to Find Them

OmniLRS has robot configurations (`cfg/robot`) for the Husky, the EX1 and the Pragyaan rover. The Husky and the Jackal are generic non-space robots.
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
> When using the mode=Yamcs, use the USD with 'nograph' in the name, e.g. 
> usd_path: assets/USD_Assets/robots/pragyaan/nograph_pragyaan.usd  

> [!NOTE]
> This list of robots will grow in the coming month as more robots are contributed into OmniLRS. We are planning on adding Leo Rovers and Quadrupeds in the near future.

> [!IMPORTANT]
> the USD containing the robot must be structured with the name of the robot as the top-level prim and set to 'default prim'. It cannot be nested under other prims (such as Root or World). 

## Selecting the Robot

To select the robot, set `robot=<name>` when you start the simulation. `<name>` is a file in `cfg/robot`. The robot file puts its keys under `robots_settings` in the environment configuration.

Arguments:
- `robots_root`: `(str)`, The path where the robot is generated in the scene.
- `parameters`: `(RobotParameters)`, parameters defining a robot (see below).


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
> In all environments, the robot uses `pose.position` and `pose.orientation`.
> To set z relative to the terrain, set `pose.height_above_terrain_override` (the height above the terrain, in meters).

> [!IMPORTANT]
> To simplify (and sanitize), from OmniLRS v3 we only support one robot at a time. If your use case requires more than one robot, open an issue explaining your use case!

## Default Robots

The environment configuration files in `cfg/environment` do not include a robot. They contain only `robots_settings.robots_root`. If you do not set a robot, the ROS2, Yamcs and Zenoh modes stop before Isaac Sim starts.

Define the robot configuration in `cfg/robot`, and select it with `robot=<name>` when you start the simulation. For example:

`pixi run -e ros2 python run.py environment=lunaryard_20m robot=ex1`

Under the hood, at runtime, that robot config is inserted into the environment config. 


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
- `camera`: `(list)` the robot cameras. Each camera has:
  - `name`: `(str)` camera name. The Yamcs and Zenoh names of the camera come from it.
  - `prim_path`: `(str)` prim path to the camera sensor.
  - `type`: `(list(str))` `rgba`, `depth`, or both.
  - `resolutions`: `(dict)` resolution name to `[width, height]` in pixels, for example `low` and `high`.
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
  - name: "cam_depth"
    prim_path: "/Robots/pragyaan/Body/body_main/depth_cam"
    type: [depth]
    resolutions:
      low: [320, 240]
      high: [1440, 1080]
  - name: "NavCam_left"
    prim_path: "/Robots/pragyaan/Body/NavCam_left/NavCam_left"
    type: [rgba]
    resolutions:
      low: [320, 240]
      high: [1440, 1080]
imu_sensor_path: "/Robots/pragyaan/base_link/Imu_Sensor"
turn_speed_coef: 19
solar_panel_joint: "solarJoint"  # finds it within the main robot articulation
```
