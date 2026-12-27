# Suspension and drive

![Suspension travel](../bilder/federung.gif)

![CAD model of the LümmelBot](../bilder/robot.png)

## Task

The predecessor, [RockBot](https://github.com/DBG-Robots/RockBot), used a rocker-bogie chassis. At the RoboCup German Open 2026 in Cologne it was too wide for the course, and its differential and wheel mounts broke repeatedly. We needed something narrower, simpler and low, which still climbs the step tasks.

## Solution

Six driven wheels, each on its own double wishbone, skid steering, no differential and no steering linkage.

| | |
|---|---|
| Wishbones | 52 mm between pivots, 59 mm apart, parallel |
| Dampers | 2 oil dampers with springs per wheel, 70 mm eye to eye, about 17° in the CAD pose |
| Motion ratio wheel to damper | about 0.4 |
| Spring force near full compression | about 15 to 17 N per damper (rough measurement) |
| Spring travel | 20 mm |
| Down stop | TPU pad in the slot of the lower rail |
| Wheels | 6 × 112 × 43 mm on 17 mm hex hubs |
| Motors | 6 × Faulhaber 2232U024SR with 22GPT gearbox |

The suspension sits beside the frame instead of below it. This lowers the centre of mass, at the price of a narrow frame: the upper HAT board has to be turned by 90° with a [relocator board](https://github.com/DBG-Robots/PI5-HAT-relocator).

Four 4 mm rods run along the whole chassis and carry the wishbones. Printed open sleeves fill the gaps between posts, wishbones and dampers, so nothing on the rods can walk sideways and no screw or collar is needed.

## Travel

![Suspension parts at full extension, ride height and full compression](../bilder/fahrwerk-teile.png)

![Damper length, sideways wheel movement and track width over wheel travel](../bilder/fahrwerk-federweg.png)

## Rod sleeves

Push each sleeve onto the rod from below, open side down. Order from front to rear, lengths in mm; left and right are the same.

| Rod | Sleeves |
|---|---|
| Upper | 1.5, 10, 26, 2, 20, 20, 3.5, 1.5, 23, 23, 2, 3.5, 20, 20, 1.5, 26, 9.5, 2 |
| Lower | 12.5, 30.7, 3.5, 2.5, 2.5, 3.5, 30.7, 13 |

## Bumpers and wheel caps

One curved TPU 95A bumper per corner is pushed onto the upper and lower rod end and holds by clamping. The rod end bottoms out in the bore, so a wall impact goes into the rod and not into the clamp. The bumper reaches further forward than the tyre at wall height and leans back below, so the wheel still meets a step first. Measured on the robot, the rod spacing differs from 55.5 to 58.5 mm between the corners; the bumper is designed for 57 mm and the TPU takes up the rest.

Each wheel carries a smooth TPU cap with a hard plastic slider in the centre. Bare TPU grips wood and pulls the robot into the wall, the slider does not.

## Files

| File in `cad/druckteile/` | Qty |
|---|--:|
| querlenker_oben, querlenker_unten | 6 each |
| stangenclip, 12 lengths | 52 |
| ausfederpuffer | 8 |
| eckbogen_vorn_links, _vorn_rechts, _hinten_links, _hinten_rechts | 1 each |
| radkappe, radgleiter | 6 each |
| motorgehaeuse_links, motorgehaeuse_rechts | 3 each |

Print settings: [build instructions](../build/README.md). Purchased parts: [bill of materials](../../BOM.md).

## Rebuilding it on another robot

The wishbones only need a 4 mm rod axis on the frame side and the motor housing on the wheel side. Print one lower wishbone first and check the fit on a rod and damper eye. TPU bores vary between spools, so try one bumper before printing four.

## Known weaknesses

- The bumpers are held by friction only.
- A lower wishbone landing at mid spring travel has no reserve beyond the target safety factor of 2.0 ([results](../results.md)).
- The robot is 286 mm wide against a course that narrows to 300 mm, so there is little room to steer.
