# Mechanics

## Suspension

Each wheel has two parallel wishbones of 60 mm, 59 mm apart, and two oil dampers with springs (70 mm eye to eye). The upper damper eye sits on the upper rod, the lower one on the lower wishbone, at about 17° in the CAD pose. The motion ratio from wheel to damper is about 0.29.

| | |
|---|---|
| Wheels | 6 × 112 × 43 mm on 17 mm hex hubs |
| Spring force near full compression | about 15 to 17 N per damper (rough measurement) |
| Spring travel | 20 mm |
| Down stop | printed TPU pad in the slot of the lower rail |

Four 4 mm rods run along the whole chassis and carry the wishbones. Printed clips fill the gaps between wishbones and posts.

## Frame and base plate

The frame is built from 10 × 10 mm MakerBeam profiles. The base plate is 2 mm aluminium 5052, bent to a U with front and rear walls (304 × 80 × 56.5 mm), with countersinks into the rails, a 58 × 49 mm Raspberry Pi pattern, a 3 × 8 grid for M3 and four pairs of strap slots. File: [base plate STEP](../cad/fertigung/Grundplatte_Alu5052_2mm.step).

## Panels

The electronics bay is closed by 3 mm panels (acrylic, or printed in PLA): lid, rear wall, partition, and an upper and lower panel on each side. The upper panel on the battery side has a window in front of the Mega-Fit connector of the power management board. Each lower side panel has two holes for the motor cables (14 mm front, 12.5 mm rear).

The front wall holds the emergency stop (18.7 mm thread), the rocker switch (19.2 × 13 mm cutout) and a 5 mm status LED.

## Battery

The NiMH pack (about 146 × 36 × 68 mm) sits in a closed tray lined with 2 mm foam. Two printed yokes spread the force of the straps over the cells. Two anchors on the middle posts take longitudinal shocks. A 12 mm strap, threaded through the lower wishbone cutouts of the base plate, holds the pack down. Deburr the edges or add edge protection where the strap runs over the aluminium, and keep the strap clear of the wishbones through their full travel.

## Bumpers and wheel caps

One curved TPU 95A bumper per corner is pushed onto the upper and lower rod ends and holds by clamping. The rod end bottoms out in the bore, so wall impacts go into the rod. Each wheel has a smooth TPU cap with a hard slider in the centre, so the robot touches a straight wall with the slider and not with the tyre.

## LiDAR mount

A bent 3 mm aluminium sheet carries the LiDAR at 10° and acts as its heat sink ([STEP](../cad/fertigung/LiDAR-Traeger_Alu5052_3mm.step)). Two crossed PETG arches with a soft TPU dome form the rollover cage.
