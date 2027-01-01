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
| Dampers | 2 oil dampers with springs per wheel, 70 mm eye to eye, about 21° at ride height |
| Motion ratio wheel to damper | about 0.4 |
| Spring force near full compression | about 15 to 17 N per damper (rough measurement) |
| Spring travel | 24 mm: 15 mm up, 9 mm down |
| Ground clearance | 22 mm under the wishbone bolts, 23 mm under the lower rails |
| Down stop | TPU pad in the slot of the lower rail |
| Wheels | 6 × 112 × 43 mm on 17 mm hex hubs |
| Motors | 6 × Faulhaber 2232U024SR with 22GPT gearbox |

The suspension sits beside the frame instead of below it. This lowers the centre of mass, at the price of a narrow frame: the upper HAT board has to be turned by 90° with a [relocator board](https://github.com/DBG-Robots/PI5-HAT-relocator).

Four 4 mm rods run along the whole chassis and carry the wishbones. Printed open sleeves fill the gaps between posts, wishbones and dampers, so nothing on the rods can walk sideways and no screw or collar is needed.

## Travel

![Suspension parts at full extension, ride height and full compression](../bilder/fahrwerk-teile.png)

![Damper length, sideways wheel movement and track width over wheel travel](../bilder/fahrwerk-federweg.png)

## Ground clearance

The lower damper eye sits level with the rod axis. Each millimetre it moves up on the lower wishbone lifts the frame by about 2 mm with the same dampers, springs and holes. With the earlier eye, 4 mm lower, the rails were about 15 mm above the floor and hung up on ramp edges and K-rails.

To check it on the robot, measure from the floor to the underside of the lower rails with the robot standing on a flat surface. Well below 23 mm means softer or shorter dampers than in the CAD model.

## Rod sleeves

Push each sleeve onto the rod from below, open side down. Order from front to rear, lengths in mm; left and right are the same.

| Rod | Sleeves |
|---|---|
| Upper | 1.5, 10, 26, 2, 20, 20, 3.5, 1.5, 23, 23, 2, 3.5, 20, 20, 1.5, 26, 9.5, 2 |
| Lower | 12.5, 30.7, 3.5, 2.5, 2.5, 3.5, 30.7, 13 |

## Bumpers, wheel caps and wheel rings

One curved TPU 95A bumper per corner is pushed onto the upper and lower rod end and holds by clamping. The rod end bottoms out in the bore, so a wall impact goes into the rod and not into the clamp. The bumper reaches further forward than the tyre at wall height and leans back below, so the wheel still meets a step first. Measured on the robot, the rod spacing differs from 55.5 to 58.5 mm between the corners; the bumper is designed for 57 mm and the TPU takes up the rest.

Each wheel carries a smooth TPU cap with a hard plastic slider in the centre. Bare TPU grips wood and pulls the robot into the wall, the slider does not.

The four corner wheels also carry a smooth PETG ring, 106 mm in diameter and 5 mm in front of the tyre. When the robot meets a wall at an angle, the ring touches it before the rubber does and slides along, instead of the tyre climbing up. The wheel cap clamps the ring against the rim: take the cap off, lay the ring on the rim with the flat side outwards, put the cap back on. The middle wheels have none.

## Files

| File in `cad/druckteile/` | Qty |
|---|--:|
| querlenker_oben, querlenker_unten | 6 each |
| stangenclip, 12 lengths | 52 |
| ausfederpuffer | 8 |
| eckbogen_vorn_links, _vorn_rechts, _hinten_links, _hinten_rechts | 1 each |
| radkappe, radgleiter | 6 each |
| radring | 4 |
| motorgehaeuse_links, motorgehaeuse_rechts | 3 each |

Print settings: [build instructions](../build/README.md). Purchased parts: [bill of materials](../../BOM.md).

## Rebuilding it on another robot

The wishbones only need a 4 mm rod axis on the frame side and the motor housing on the wheel side. Print one lower wishbone first and check the fit on a rod and damper eye. TPU bores vary between spools, so try one bumper before printing four.

## Known weaknesses

- The bumpers are held by friction only.
- The rings do not help when the robot turns on the spot right next to a wall. Keep a hand's width of distance or drive forward while turning.
- A lower wishbone landing at mid spring travel has no reserve beyond the target safety factor of 2.0 ([results](../results.md)).
- The robot is 285 mm wide against a course that narrows to 300 mm, so there is little room to steer.
