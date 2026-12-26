# LümmelBot: team description

DBG-Robots, Dietrich-Bonhoeffer-Gymnasium, Germany. RoboCup Rapidly Manufactured Robot Challenge.
Website of the project: https://github.com/DBG-Robots/LuemmelBot

## Introduction

We are the robotics course of our school. Our focus is a rescue robot that other school teams can rebuild with a 3D printer, two bent aluminium parts and purchasable components. It follows our [RockBot](https://github.com/DBG-Robots/RockBot).

## System description

**Hardware.** Six independently sprung, driven wheels with skid steering ([suspension](../modules/suspension.md)), a MakerBeam frame on a bent aluminium base plate ([chassis](../modules/chassis.md)), a six-servo arm with rack gripper ([arm](../modules/arm-gripper.md)) and a LiDAR under a rollover cage with four time-of-flight sensors ([sensors](../modules/sensor-head.md)).

**Software.** ROS 2 on a Raspberry Pi 5 with the EduArt Kinematics Kit ([software](../software.md)).

**Communication.** Ethernet cable between robot and operator laptop.

**Human-robot interface.** Gamepad or radio controller on the laptop, joystick mapping stored as a profile per controller.

## Application

The robot is driven by one operator. The camera in the hand of the arm serves for inspection and as the reversing camera.

Experiments so far: finite element estimates of the printed parts ([results](../results.md)) and geometric field of view calculations. Driving tests with the current design are still to come.

## Conclusion

From the RockBot we learned that width and mechanical simplicity matter more than a clever linkage ([lessons](../lessons.md)). Before the competition we plan to finish the build, measure the robot in the test lanes and add the arm software.

## Appendix

- Components and costs: [bill of materials](../../BOM.md)
- Rendering: ![LümmelBot](../bilder/robot.png)
- Open source used: [edu_drive_ros2](https://github.com/EduArt-Robotik/edu_drive_ros2) (BSD-3-Clause), ROS 2, Gazebo, three.js (MIT)
- Open hardware used: EduArt Kinematics Kit
- Contributed: CAD print files and sheet metal files (CERN-OHL-P-2.0), [PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator), documentation (CC BY 4.0)

## References

- Livox Mid-360S user manual
- [EduArt Robotik](https://www.eduart-robotik.com)
