# Design decisions

## Lessons from the RockBot

The predecessor used a rocker-bogie chassis. At the RoboCup German Open 2026 in Cologne it was too wide for the course, and the differential and wheel mounts broke repeatedly. The LümmelBot therefore uses a simpler layout: six wheels, each on its own double wishbone, without steering.

## Decisions

| Decision | Reason | Cost |
|---|---|---|
| Suspension beside the frame instead of below it | Lower centre of mass | Narrow frame; the upper HAT board has to be turned by 90° with a [relocator board](https://github.com/DBG-Robots/PI5-HAT-relocator) |
| Battery closed in a printed tray on the base plate | Lowest possible position, insulated from the aluminium | Battery shape is fixed by the tray |
| LiDAR tilted 10° at the front, under a cage | Sees more to the rear than at 20°, survives a rollover | Less floor coverage in front |
| Camera in the hand of the arm | One camera for inspection and reversing | Arm cable runs through several joints |
| Curved TPU bumpers on the rod ends | The bumper hits a wall before the tyre; the wheel reaches a step first | Held by friction only |

## History

The first version was assembled in nine days at Consumenta 2026. It drove, but the upper HAT board, emergency stop, charging socket and switch were held by cable ties. The current design gives each of them a fixed place.
