# Simulation

Die Simulation liegt im ROS-2-Paket [`software/luemmelbot_sim`](../software/luemmelbot_sim/README.md) (im Repo [LuemmelBot-Software](https://github.com/DBG-Robots/LuemmelBot-Software)). Sie ist aus dem CAD-Modell erzeugt und enthält den Sechsrad-Roboter mit Doppelquerlenkern, wählbarem LiDAR (Livox Mid-360S oder RPLIDAR A1), Teststrecken im Stil des RMRC und SLAM (RTAB-Map für 3D, slam_toolbox für 2D).

Ziel: Fahr- und SLAM-Software testen, bevor der Roboter fertig ist. Die README des Pakets enthält Installation (Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic), Startbefehle, Topics und bekannte Vereinfachungen.

Stand: Das Paket wurde in MuJoCo und über Dateiprüfungen getestet, noch nicht in Gazebo und ROS. Die README beschreibt, wie man das vor der Benutzung prüft.
