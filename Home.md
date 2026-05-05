<center>
<img src="media/OmniLRSv3.png" width=520/>
</center>

# OmniLRS: Omniverse Lunar Robotics Simulator

OmniLRS is powered by NVIDIA Isaac Sim and NVIDIA Omniverse libraries to provide visually realistic and physically accurate robotics simulation of lunar rovers.

<center>
<img src="media/OmniLRS_HuskySouthPole.png" width=1080/>
</center>

## Simulation Environments Overview

|  <div style="width:70px">Name</div>  |  <div style="width:230px">Description</div>  | Images            |
|------------|-------------|---------------------------------|
| **Lunalab**            |  <div style="width:230px"> Digital-Twin of lunar analog at the University of Luxembourg. This environment also supports terrain deformation as the rover drives on it. </div> | <img src="media/env_img/lunalab.png" width=520/> |
| **Lunaryard**            |  <div style="width:230px">A small scale procedurally generated lunar environment. If lunar coordinates and a date is provided the position of the Earth and Sun are computed using ephemerides resulting in realistic lighting. This feature is also available in the large scale environments. This environment also support terrain deformation as the rover drives on it.</div>  | <img src="media/env_img/lunaryard_husky_ex1.png" width=520/> |
| **LargeScale**           |  <div style="width:230px">Semi procedural lunar environment. It uses real DEM to reconstruct the coarse terrain, usually 5meters per pixel and then uses procedural generation to augment it to 2.5cm per pixel. The terrain itself can be generated at an even higher resolution to smooth out shadows. This very fine terrain allows to reconstruct fine terrain features increasing the engineering value of the sim. The whole of this is bundled inside Geometry clip maps, allowing to render very large scenes.</div> | <img src="media/env_img/large_scale.png" width=520/>

> [!NOTE]
> This wiki is still under construction, if you are looking for something in particular that is not yet documented please open an issue.
> See the Sidebar for convenient navigation

## Editing This Wiki

Clone the wiki repo, make your changes:

```bash
git clone https://github.com/OmniLRS/OmniLRS.wiki.git
cd OmniLRS.wiki

# If you add/reorder pages:
# Make sure that folder name and .md filename match exactly
# 1. update sidebar_order.conf to specify the navigation order
# 2. regenerate the navigation automatically
python3 generate_sidebars.py          # preview changes
python3 generate_sidebars.py --write  # write sidebar files

# in all cases: git commit and push your changes
```