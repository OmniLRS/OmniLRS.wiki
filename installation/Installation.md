# Installation
In this page we'll walk you through the installation process of our simulation. Since our simulation is built on top of Isaac, you will need an Nvidia GPU to run it.

Hardware requirement:
- An Nvidia GPU:
  - with 8+ GB of VRAM (some scenes will work on 4GB)
  - RTX Series 2000 or above
- A recent 12+ threads CPU
- 32GB of RAM. (for some scenes 16GB is enough)
- 10+ GB of free space

Operating System:
- Linux distros similar to Ubuntu 22.04 or 24.04.
- Windows is not supported.


We strongly recommend following the [docker installation](#docker-install) steps. 

Although not supported officially and not tested often, the install could also be done using a [native installation](#native-installation).


## Docker Installation

Before we install the simulation, please follow the procedure [here](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/install_container.html) to install all the components required to install IsaacSim in a docker container.

> [!TIP]
> If prompted during the `docker pull nvcr.io/nvidia/isaac-sim:4.5.0`, you may need to create an [nvcr.io](https://catalog.ngc.nvidia.com/) account and then to run `docker login nvcr.io`

Once you're all set, the use following to build the image:
```bash
./omnilrs.docker/build_docker.sh
```

Once the image is built, the OmniLRS simulation framework itself is ready to go.
However, to run the example environments, you still need to download the assets. 

TODO instead: 
1. Install Git LFS (only needed once per user per machine)
```bash
curl -s https://packagecloud.io/install/repositories/github/git-lfs/script.deb.sh | sudo bash
sudo apt install git-lfs
git lfs install
```
2. Pull the assets hosted via Git LFS
```bash
git lfs pull
```
3. Download the DEMs of the lunar southpole (this can take a long time) and ephemeris data
```bash
aws s3 sync s3://your-bucket-name /local/destination/path --no-sign-request
```

See [getting started](#getting-started) to learn more about starting the simulation.

## Native installation
[TODO: update this section with Isaacsim 4.5]

The first thing that needs to be done before we proceed with the native installation is to install IsaacSim. We support two version 2023.1.1 and 4.1.0. Though we'd recommend sticking to **2023.1.1** as there are some issues with renderings in 4.1.0.

> [!TIP]
> If you're unsure on how to install IsaacSim, look-up the following: [How to install Isaac Sim.](https://docs.omniverse.nvidia.com/isaacsim/latest/installation/install_workstation.html)

Next here are the commands to install the dependencies and download the assets (we recommend that you run them one by one to adapt to any unforeseen issue in your system):

```bash
# Pulls WorldBuilder
git submodule init
git submodule update

## Download the DEMs of the lunar southpole (this can take a long time) and ephemeris data


# Install GDAL
sudo apt install python3 python3-dev python3-pip 
sudo apt-get install gdal-bin
sudo apt-get install libgdal-dev
version=$(gdal-config --version)

# Install Python packages for Isaac Sim  # note replace with your isaacsim version!
~/.local/share/ov/pkg/isaac_sim-2023.1.1/python.sh -m pip install opencv-python omegaconf hydra-core skyfield gdal==$version zfpy numba
python3 -m pip install --upgrade pip
python3 -m pip instal gdal==$version black

# @TODO 
# Download the DEMs of the lunar southpole (this can take a long time) and ephemeris data
aws s3 sync s3://your-bucket-name /local/destination/path --no-sign-request
```

Once this is done you should be off to the races!
However, before you venture forward, check that the assets folder has been created with success.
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
See [getting started](#getting-started) to learn more about starting your first scene.
