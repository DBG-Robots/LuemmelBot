# Frame, electronics bay and battery

![Components with the side panels removed](../bilder/bauteile.png)

![Dimension drawing](../bilder/masse.png)

## Frame and base plate

The frame is built from 10 × 10 mm MakerBeam profiles. The base plate is 2 mm aluminium 5052, bent to a U with front and rear walls (304 × 80 × 56.5 mm). It has countersinks into the rails, a 58 × 49 mm Raspberry Pi pattern, a 3 × 8 grid for M3 and four pairs of strap slots. File: [base plate STEP](../../cad/fertigung/Grundplatte_Alu5052_2mm.step).

## Panels

The electronics bay is closed by 3 mm panels in red translucent acrylic, or printed in PLA: lid, rear wall, partition, and an upper and lower panel on each side. The upper panel on the battery side has a window in front of the Mega-Fit connector of the power management board. Each lower side panel has two holes for the motor cables (14 mm front, 12.5 mm rear). The motor plug measures 10.55 mm across its diagonal, so two flat ribbon cables pass through the front hole one after the other.

The front wall holds the emergency stop (18.7 mm thread), the rocker switch (19.2 × 13 mm cutout) and a 5 mm status LED.

## Battery

The NiMH pack (about 146 × 36 × 68 mm) is the heaviest single part, so it sits as low as possible, in a closed tray on the base plate.

- The tray is lined with 2 mm foam and insulates the pack from the aluminium.
- The tray screws sit behind the rear wall and end in plastic. No screw tip points at the cells.
- Two printed yokes spread the force of the straps. A strap alone would cut into the cells in a rollover.
- Two anchors on the middle posts take longitudinal shocks, and the pack can still be lifted out from above.
- A 12 mm strap, threaded through the lower wishbone cutouts of the base plate, holds the pack down. Deburr the edges or add edge protection, and keep the strap clear of the wishbones through their full travel.

## Rebuilding it on another robot

The tray is parametric in the pack length: the rear wall is fixed to the hole pattern, the front wall moves with the pack.

## Known weaknesses

The shape of the tray is made for this pack. A pack with a different cross section needs a new tray.
