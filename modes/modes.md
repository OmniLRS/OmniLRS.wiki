# Simulation Modes Configurations

## Introduction

Modes are wrappers that enable the user to interact with a base simulation environment in a particular way. This allows a single base environment, that exposes a given set of methods to manipulate it, to be used for different purposes.
Say you want to use the lunalab to run a robotic task, you can use the `ROS2` mode. But if you want to use this environment to generate a dataset for rock detection, you can then use the `SDG` mode.

As of now we support 3 modes:
- ROS2: Humble (also compatible with SpaceROS!)
- Yamcs: Mission Control System: control your rover as if it was actually on the Moon
- SDG: Synthetic Data Generation

>[!Note]
> Future release will include:
> - SDG_SLAM: A mode to generate image sequence to evaluate SLAM & 3D reconstruction algorithms.
> - SDG_LRO: A mode to generate LRO like images to test different set of algorithms.

This section provides detailed explanations on how the simulation can be configured using Hydra (see [How to Hydra](hydra))

## ROS2
This mode launches the simulation in ROS2 mode. This means that both the robots and the environment inside the simulation will be running using ROS2 nodes. There are 3 available parameters:

Arguments:
- `name`: `(str)`, ROS2. It must be ROS2 and nothing else.
- `ROS_DOMAIN_ID`: `(int)`, A positive integer, denoting the ROS_DOMAIN_ID to use.
- `bridge_name`: `(str)`, "humble" or future versions (to be implemented). 

Example:
```yaml
name: ROS2
ROS_DOMAIN_ID: 0
bridge_name: humble
```

> [!IMPORTANT]
> - When loading a robot, make sure the OmniGraphs in its USD are ROS2 compatible.
> - If you don't see the ROS2 topics make sure you followed the procedure to change the DDS to FastDDS. See the Isaac Sim installation steps [here](https://docs.omniverse.nvidia.com/isaacsim/latest/installation/install_ros.html). If this is happening in docker as well please let us know.


## Yamcs Mission Control System
This mode launches the simulation is Yamcs mode. All telecommands to control the rover can be sent via Yamcs. All telemetry coming from the rover simulation will be received by Yamcs. All telecommands and telemetry can then be visualized in the Yamcs Web and Grafana User Interfaces. This mode provides a realistic, mission-relevant interface to the simulation for operator training and mission operations development. 

The settings must match the way the Yamcs server is configured. See [the Yamcs Demo repository](https://github.com/OmniLRS/yamcs-mission-control-pragyaan)

Example:
```yaml
name: Yamcs
instance_conf:
  address: "localhost:8090"
  instance: "workshop"
  processor: "realtime"
  tc_receive_address: "127.0.0.1"
  tc_receive_port: 10025
  url_full_nginx: "https://workshop.jaops.com/yamcs"
```

Note: `url_full_nginx` is optional: it is a way to specify how to access the Yamcs server from outside (e.g if it is hosted in the cloud) but it is not needed for local development (when OmniLRS, Yamcs and any UI are all using localhost). 


> [!IMPORTANT]
> In this mode ROS2 functionalities are not available (don't even need ROS2 installed!). Make sure that the USD of the robot does not include any ROS2 OmniGraphs.


## Synthetic Data Generation
This mode launches the simulation in synthetic data generation mode. It's meant to be used to create datasets for object detection or semantic segmentation. It builds on top of Nvidia's replicator data-acquisition pipeline, the part of replicator that focuses on getting data from sensors. 

Arguments:
- `num_images`: `(int)`, The total number of images to capture.
- `prim_path`: `(str)`, The path of a prim containing the camera. The scene will be traversed from here and the prims matching `camera_name` will be used to acquire data. Note, `camera_name` is a list. This can be used to do stereo imaging to train a depth network for instance.
- `camera_name`: `(list(str))`, A list of camera name to acquire data from.
- `camera_resolution`: `(list((int, int)))`, A list of camera resolutions. Must be the same length as `camera_name`.
- `data_dir`: `(str)`, The folder in which the data will be saved. Note that the recorded data will not be stored directly in it. Instead the simulation will create a folder with a random name to enable multiple runs without changing the name.
- `annotator_list`: `(list(list(str)))`, A list of list of annotators name. Assigns a list of annotators to be collected by the cameras. Must be the same length as `camera_name`. To know more about available annotators see below.
- `image_format`: `(list(str))`, Tells the simulation in which format to save the rgb or ir images.
- `annot_format`: `(list(str))`, Tells the simulation in which format to save the "boundingboxes".
- `element_per_folder`: `(str)`, Number of image to be stored in each folder. Setting this to 1000 can help reduce I/Os.

Supported annotators:
- `RGB`: RGB image.
- `IR`: Gray scale RGB.
- `Depth`: Depth image which contains the raw distance. Saved as `npz`.
- `Pose`: The pose of the sensor in the global frame. Saved as a `csv`.
- `InstanceSemanticSegmentation`: TODO
- `SemanticSegmentation`: TODO

> [!TIP]
> The simulation will automatically save the intrisics of your cameras when initialized.

If there is no camera in the scene by default, you can also create one. To do so, you'll need to create a `camera_setting` object inside the mode config file.

Arguments:
- `camera_path`: `str`, The path at which the camera should be created.
- `focal_length`: `float`, The focal length of the camera. In cm.
- `horizontal_aperture`: `float`, The horizontal aperture of the camera. In cm.
- `vertical_aperture`: `float`, The vertical aperture. This is ignored, and the resolution is used instead.
- `fstop`: `float`, The fstop of the camera, set to 0.0 to disable.
- `focus_distance`: `float`, The focus distance in meters. Disabled if fstop is null.
- `clipping_range`: `((float, float))`, clipping range in meters.

Example:
```yaml
name: SDG
generation_settings:
  num_images: 1000
  prim_path: Camera
  camera_name: [camera_annotations]
  camera_resolution: [[640,480]]
  data_dir: data
  annotator_list: [["rgb", "semantic_segmentation", "instance_segmentation"]]
  image_format: [png]
  annot_format: [json]
  element_per_folder: 1000

camera_settings:
  camera_path: Camera/camera_annotations
  focal_length: 1.93
  horizontal_aperture: 3.6
  vertical_aperture: 2.7
  fstop: 0.0
  focus_distance: 10.0
  clipping_range: ${as_tuple:0.01, 1000000.0}
```

## Zenoh
This modes launches the simulation in Zenoh mode. It exposes the simulation and the robots through [Eclipse Zenoh](https://zenoh.io/) pub/sub keys instead of ROS2 topics or Yamcs telecommand/telemetry requests. This removes the need for ROS2 (or any middleware) to be installed, and lets any Zenoh-speaking client, on the same machine or over the network, control the robot and read back telemetry.

In this mode:
- Camera frames, IMU readings, and joint/force telememtry are streamed out for each robot via Zenoh publishers.
- Joint commands (position/velocity/effort targets) are received as Zenoh subscriptions and applied to the robot.
- For simulation side, it publishes ground truth pose of each robot, simulation's running status, and it subscribes to a `randomize_rocks` key to trigger a rock randomization in the terrain.

A general Zenoh config can be applied to simulation and all robots.

Arguments:
- `name`: `(str)`. It must be Zenoh and nothing else.
- `default_wire_format`: `(str)`. It can be `"json"` or `"msgspec"` (MessagePack). Used by any channel that doesn't set its own `wire_format` in the robot config. Note: camera frames are always sent as a packed ndarray regardless of this setting.
- `pub_log_every_n`: `(int)`. Shared log frequency for all publishers (camera, imu, joint telemetry, ground truth pose, is_sim_running).
- `sub_log_every_n`: `(int)`. Shared log frequency for all subscribers.
- `keyexprs`: `(dict)`. Zenoh key expression templates used by the mode. Any key containing `{robot_name}` is auto-formatted per-robot with the robot's name (as set in `robot_confs.py`/`robot.yaml` under `parameters.robot_name`).
  - `camera`: `(str)`. Base key for camera frames pub. A multi-instance channel: for each configured camera resolution, the bridge appends `/{camera_name}/{resolution}` (i.e. `OmniLRS/husky/camera/cam_color/high`).
  - `imu`: `(str)`. A key where IMU readings are published.
  - `joint_telemetry`: `(str)`. A key where joint position/velocity/effort telemetry is published.
  - `joint_commands`: `(str)`. A key where joint targets are read from subscriber.
  - `ground_truth_pose`: `(str)`. A key where robot's ground truth pose is published.
  - `is_sim_running`: `(str)`. A key where simulation loop running status is published.
  - `randomize_rocks`: `(str)`. A key where rock randomization trigger is read from subscriber.

Example:
```yaml
name: Zenoh
default_wire_format: "json"   # "json" | "msgspec" (camera uses raw ndarray / msgspec)
pub_log_every_n: 50 # log frequency, shared by publishers
sub_log_every_n: 5000 # log frequency, shared by subscribers

keyexprs:

  # multi-instance channels: child topics will be appended (sensor / resolution name from robot.yaml)
  camera:            "OmniLRS/{robot_name}/camera"   # pub, -> OmniLRS/husky/camera/cam_color/high
  imu:               "OmniLRS/{robot_name}/imu"      # pub, -> OmniLRS/husky/imu/adxl6090

  # singletons: full keys, nothing appended
  joint_telemetry:   "OmniLRS/{robot_name}/joint_telemetry" # pub
  joint_commands:    "OmniLRS/{robot_name}/joint_cmd" # sub
  ground_truth_pose: "OmniLRS/{robot_name}/gt_pose" # pub
  is_sim_running:    "OmniLRS/sim/is_running" # pub
  randomize_rocks:   "OmniLRS/terrain/randomize_rocks" # sub
```

Each telemetry channel (`camera`, `imu`, `joint_telemetry`), telecommand channel `joint_commands`, and others (i.e: `ground_truth_pose`) is robot-specific, thus it needs per-robot config, set under `zenoh` in the robot's `.yaml` configuration.

Arguments:
- `camera.published_period_s`: `(float)`. Minimum time between two published camera frames, in seconds.
- `camera.wire_format`: `(str, optional)`. Overrides `default_wire_format` in general Zenoh config for this channel (i.e: use `"msgspec"` for caemra while the rest of robot stays on `"json"`).
- `camera.is_logging`: `(bool)`. Whether to print out "published" log lines for this channel.
- `imu.publish_period_s`: `(float)`. Minimum time between two published IMU samples, in seconds.
- `imu.wire_format`: `(str, optional)`. Overrides `default_wire_format` in general Zenoh config for this channel.
- `imu.is_logging`: `(bool)`. Whether to print out "published" log lines for this channel.
- `joint_telemetry.publish_period_s`: `(float)`. Minimum time between two published joint telemetry frames, in seconds.
- `joint_telemetry.wire_format`: `(str, optional)`. Overrides `default_wire_format` in general Zenoh config for this channel.
- `joint_telemetry.init_retry_s`: `(float)`. How long to wait between attempts to initialize the joint telemetry bridge while the robot's articulation API is not yet ready.
- `joint_telemetry.not_ready_log_period_s`: `(float)`. How often to log that the articulation API is not ready, in seconds.
- `joint_telemetry.keep_history`: `(bool)`. If `True`, keeps a rolling history of joint states in memory (not published, available for debugging).
- `joint_telemetry.history_len`: `(int)`. Maximum number of samples kept per joint when `keep_history` is `True`.
- `joint_telemetry.is_logging`: `(bool)`. Whether to print out "published" log lines for this channel.
- `joint_commands.wire_format`: `(str, optional)`. Overrides `default_wire_format` in general Zenoh config for this channel.
- `joint_commands.is_logging`: `(bool)`. Whether to print out "received" log lines for this channel.
- `ground_truth_pose.wire_format`: `(str, optional)`. Overrides `default_wire_format` in general Zenoh config for this channel.
- `ground_truth_pose.is_logging`: `(bool)`. Whether to print out "published" log lines for this channel.

Example (from a robot configuration, i.e: `husky.yaml`):
```yaml
zenoh:
  camera:
    publish_period_s: 0.0333 # 30 hz
    wire_format: "msgspec" # specify custom wire_format, not using default_wire_format in Zenoh.yaml
    is_logging: False
  imu:
    publish_period_s: 0.02
    is_logging: False
  joint_telemetry:
    publish_period_s: 0.1
    init_retry_s: 0.5
    not_ready_log_period_s: 1.0
    keep_history: False
    history_len: 200
    is_logging: False
  joint_commands:
    is_logging: False
  ground_truth_pose:
    is_logging: False
```

> [!NOTE]
> - This mode requires the `eclipse-zenoh` (and `asyncio-for-robotics`) Python dependencies. When using `pixi`, they are pulled in by the `zenoh` related features (see `pixi.toml`). When using container, they're also specified in the Dockerfile.

Example commands (using `pixi`):
```bash
# Launch the lunalab with a Husky robot in Zenoh mode
pixi run zenoh_lab

# Launch the lunaryard with a Husky robot in Zenoh mode
pixi run zenoh_lunaryard

# Launch the largescale environment with a Husky robot in Zenoh mode
pixi run zenoh_largescale

# Minimal example client scripts (subscribe to a camera feed, publish a rock randomization trigger)
pixi run zenoh_test_sub
pixi run zenoh_test_pub
```
