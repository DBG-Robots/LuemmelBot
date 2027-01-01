# Lessons learned

## From the RockBot

| Problem | Consequence for the LümmelBot |
|---|---|
| Too wide for the course at the RoboCup German Open 2026 | 285 mm wide, suspension beside the frame |
| Differential and wheel mounts broke repeatedly | no differential, six independent wishbone pairs |
| Upper HAT board, emergency stop, charging socket and switch held by cable ties | each has a fixed place |
| Built from the plans on competition day | design documented so that it can be built beforehand |

The first version of the LümmelBot was assembled in nine days at Consumenta 2026. It drove, but still had the cable tie mounts.

## Design changes during development

| Before | Now | Reason |
|---|---|---|
| LiDAR tilted 20° | 10° | more view to the rear |
| Flat roof over the LiDAR | two arches with a TPU dome | survives a rollover without taking more view |
| Ethernet switch in the robot | USB 3 to Ethernet adapter on the Raspberry Pi | cheaper, no extra mount, power or special connectors |
| Longer hand | longer forearm | same reach, less load on the wrist |
| Damper eye 4 mm below the rod on the lower wishbone | level with the rod | frame about 8 mm higher, no more hanging up on ramps and K-rails |
| Tyres bare at the side | smooth ring in front of the four corner tyres | the robot slides along walls instead of climbing them |

## Open points

- One rollover case of the LiDAR cage is below the target safety factor.
- Bumpers hold by friction only.
