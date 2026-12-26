# Software and simulation

| Repository | Contents |
|---|---|
| [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software) | robot software (ROS 2) |
| [LuemmelBot-Sim](https://github.com/DBG-Robots/LuemmelBot-Sim) | Gazebo simulation, RMRC-style test tracks, SLAM |

Both are submodules of this repository; installation and start commands are in their READMEs.

```bash
git submodule update --init
```

The simulation package targets Ubuntu 24.04, ROS 2 Jazzy and Gazebo Harmonic. It was checked in MuJoCo and by file checks, not yet in Gazebo, and its model predates the current chassis and arm.
