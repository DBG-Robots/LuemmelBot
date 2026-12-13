# Elektronik

## Aufbau

Von unten nach oben:

1. Raspberry Pi 5 (8 GB)
2. EduArt Kinematics Kit: Raspberry-Pi-Adapterboard
3. Platine, die das HAT-Oberteil um 90° dreht ([PI5-HAT-relocator](https://github.com/DBG-Robots/PI5-HAT-relocator))
4. EduArt-Motorcontroller (zwei Kanäle je Board, zusammen sechs Motoren)
5. EduArt-Power-Management

![3D-Render des Elektronik-Stapels](../sichtfeld/bilder/sichtfeld-wettbewerb.png)

Die Elektronik stammt von [EduArt Robotik](https://www.eduart-robotik.com) und läuft mit deren ROS-2-Treiber [edu_drive_ros2](https://github.com/EduArt-Robotik/edu_drive_ros2). Preise und Teile stehen in der [Stückliste](../BOM.md) und in der [BOM des RockBots](https://github.com/DBG-Robots/RockBot/blob/main/BOM.md).

## Warum die Relocator-Platine

Der obere Teil des Pi-HATs ist zu breit für den schmalen Frame. Auf der Consumenta hing er deshalb mit Kabelbindern lose im Frame, genauso Not-Aus, Ladebuchse und Schalter. Die Platine dreht das Oberteil um 90°, damit es in den Frame passt. Sie wurde zur Fertigung bei JLCPCB vorbereitet.

## Schalter und Verbinder

- Not-Aus, Ladebuchse und Hauptschalter sitzen am Frame.
- Wippschalter KCD11 (10 × 15 mm) für die Ein-/Aus-Funktion.
- WAGO-Klemmen 221-412 für Verzweigungen in der Stromversorgung.

## Kameras

Zwei USB-Kameras (160°-Weitwinkel und zwei Kameramodule), siehe [Stückliste](../BOM.md).

## Sensoren am CAN-FD-Bus

Die vier ToF-Sensoren hängen über CAN FD am Adapterboard, siehe [Sensorik](05-sensorik.md).
