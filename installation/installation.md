# Installation
In this page we'll walk you through the installation process of our simulation. Since OmniLRS is built on top of Isaac Sim, you will need an Nvidia GPU to run it.

Hardware requirement:
- An Nvidia GPU:
  - with 8+ GB of VRAM
  - RTX Series 2000 or above
- A recent 12+ threads CPU
- 32GB of RAM. (for some scenes 16GB is enough)
- 10+ GB of free space

Operating System:
- Linux distros similar to Ubuntu 22.04 or 24.04.
- Windows is not supported.


## Common Installation Steps

1. Clone (or fork) the OmniLRS repository
```bash
git clone git@github.com:OmniLRS/OmniLRS.git
cd OmniLRS
```
2. Init the WorldBuilder submodule
```bash
git submodule init
git submodule update
git config submodule.recurse true  # makes sure all future git pulls also update the submodule
```
3. Install Git LFS (only needed once per user per machine. Skip if you already have Git LFS installed)
```bash
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
sudo apt install git-lfs
git lfs install
```
4. Pull the assets hosted via Git LFS: this includes large files such as textures, USD, ephemeris, etc. (if you already had Git LFS installed before `git clone`, the large files must have been already downloaded during the git clone process. So it is normal that this step is immediate)
```bash
git lfs pull
```
5. Download the DEMs of the lunar southpole (this can take a long time). This is optional, only needed for the large-scale environment. Note: this uses the 'sync' method so only files that differ from the cloud will be downloaded.
When done, you can see a preview of the DEMs available in assets/Terrains/SouthPole/preview_mosaic.png
```bash
sudo snap install aws-cli --classic  # to install the official aws command line interface
aws s3 sync s3://jaops-omnilrs-dataset/SouthPole ./assets/Terrains/SouthPole --no-sign-request
# the above bucket is in Europe (Frankfurt). For those closer to Japan, this command will be faster:
# aws s3 sync s3://jaops-omnilrs-dataset-jp/SouthPole ./assets/Terrains/SouthPole --no-sign-request
```

Before you venture forward, check that the assets folder has been created with success. `tree -d -L 2 assets`
It should contain the following:
```bash
├── assets
│   ├── Ephemeris
│   ├── Terrains
│   |   ├── Lunalab
│   |   ├── Lunaryard
│   |   └── SouthPole
│   ├── Textures
│   └── USD_Assets
│       ├── common
│       ├── environments
│       ├── lunalab
│       ├── robots
│       └── rocks
```

6. (For Contributors) Install the pre-commit hook. OmniLRS uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting, enforced in CI on every pull request. Installing the hook runs the same checks automatically on each `git commit`, so your changes are formatted and linted before they ever reach CI.
```bash
pip install pre-commit
pre-commit install
```
The hook auto-formats and auto-fixes staged Python files on commit. If it modifies a file, the commit is aborted so you can review and re-stage the changes. To run it manually across the whole repo at any time:
```bash
pre-commit run --all-files
```

Next, follow the [docker installation](#docker-install) or the [native installation](#native-installation) steps.
Note: both installations can co-exist on the same machine.



## Docker Installation

Prerequisite: please follow the procedure [here](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/install_container.html) to install all the components required for the Isaac Sim container installation.

Once you're all set, build the OmniLRS docker image:
```bash
./omnilrs.docker/build_docker.sh
```
> [!TIP]
> If you see the warning `DEPRECATED: The legacy builder is deprecated and will be removed in a future release` then you can install buildx with `sudo apt install docker-buildx`

That's it! (make sure you downloaded the assets in the [Common Installation Steps](#common-installation-steps) above)

See the [getting started](https://github.com/OmniLRS/OmniLRS/wiki/getting_started#getting-started) instructions to learn more about starting the simulation.



## Native installation

OmniLRS can also be installed natively using [Pixi](https://pixi.sh/). Pixi creates isolated environments for OmniLRS (one for each simulation `mode`) and installs the required Python, Isaac Sim, and optional backend-specific dependencies automatically (e.g ROS2).

This is useful to run OmniLRS without Docker, while still keeping the dependencies and the envronment reproducible.

### 1. Install Pixi

If Pixi is not installed yet, install it with:

```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

Then enable the autocomplete (optional)  
Add the following to the end of `~/.bashrc`:

```bash
eval "$(pixi completion --shell bash)"
```
Then restart your terminal or source your shell configuration file.

Note: For the other shell config files refer [here](https://pixi.prefix.dev/latest/installation/#autocompletion).

### 2. Install the OmniLRS environment

From the root of the OmniLRS repository, run:

```bash
pixi install
```

This installs the default OmniLRS environment, which includes the common dependencies and Isaac Sim 5.

### 3. Run OmniLRS

That default environment can be used to launch Isaac Sim directly:

```bash
pixi run isaacsim
```

For other Pixi tasks (corresponds to OmniLRS `modes`), Pixi automatically resolves dependencies and creates separate, isolated instalations.
For instance, you can run OmniLRS in `mode=ros2` or `mode=yamcs` with these two Pixi commands:

```bash
pixi run ros2
pixi run yamcs
```

You can also pass simulation parameters through Pixi commands. For example, to specifiy a specific OmniLRS environment configuration:

```bash
pixi run ros2 environment=lunaryard_20m
```
All the hydra configuration arguments documented in the [OmniLRS Wiki](https://github.com/OmniLRS/OmniLRS/wiki/getting_started#more-examples) (and subsequent pages) can also be passed through the Pixi CLI in this way. 


### 4. Yamcs temporary image folders

If Yamcs was previously run through Docker, Docker may create or modify the temporary image folders under `/tmp` with permissions that prevent the native Pixi environment from writing to them.

If you see permission errors when running Yamcs with Pixi, run:

```bash
pixi run fix-tmp
```

This removes and recreates the temporary Yamcs image folders with the correct permissions for the current user.

### 5. Optional: deduplicate Pixi environments

Since the different environments share many dependencies, they may use extra disk space. To hardlink duplicate files between Pixi environments, run:

```bash
pixi run dedup-envs
```

Once this is done you should be off to the races!
See [getting started](https://github.com/OmniLRS/OmniLRS/wiki/GettingStarted) to learn more about simulating your first lunar rover scene!
