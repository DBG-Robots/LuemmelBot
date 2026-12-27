# Sensors and rollover cage

## Sensors

| Sensor | Count | Mounting |
|---|--:|---|
| Livox Mid-360S | 1 | front, tilted 10° forward, connector to the right |
| EduArt Minipanel with TMF8829 | 4 | two to the sides (20° down), two to the rear (about 30° outward, 15° down) |
| USB camera, wide angle | 1 | fixed in the front, 20° down |
| USB camera, 160° fisheye | 1 | in the hand of the [arm](arm-gripper.md), also used when reversing |

The Mid-360S has a vertical field of view of −7° to +52°. Tilted forward it sees the floor well in front but hardly at the sides and rear. Four time-of-flight sensors (about 68° × 53°) close this gap.

At 20° tilt the LiDAR only saw the area behind the robot from 13° above horizontal, so we reduced the tilt to 10°. In software, enter 90° yaw and 10° pitch for the sensor pose.

## LiDAR mount and cage

A bent 3 mm aluminium sheet carries the LiDAR and acts as its heat sink ([STEP](../../cad/fertigung/LiDAR-Traeger_Alu5052_3mm.step)). Two PETG arches with a soft TPU dome form the rollover cage.

- The underside of the dome is at 82.5 mm, so it takes no more view than a flat roof at the old height.
- The legs stand edge-on to the sensor. Their depth costs no field of view, only their thickness does.
- Outer and inner contour are each one continuous curve, without kinks that concentrate stress.
- The cable needs a bend radius of 60 mm to get under the upper rail into the frame.

## Coverage

Visible flat floor within 1 m of the robot centre, geometric calculation with self-occlusion, ToF range 2 m.

![Floor seen by LiDAR and time-of-flight sensors](../../sichtfeld/bilder/sichtfeld-lidar-tof.png)

![Floor seen by the cameras](../../sichtfeld/bilder/sichtfeld-kameras.png)

The camera figures assume 100° horizontal for the front camera (16:9) and 160° diagonal for the arm camera (4:3, equidistant), with the arm folded.

## W-Seminar variant

For terrain experiments the LiDAR hangs upside down in a printed frame, 30 cm above the floor. Livox support confirmed that this position is permissible; the main effect of the low mounting height is that the floor limits the field of view.

The LiDAR is screwed with 4 × M3 × 6 to a flat 3 mm aluminium plate ([STEP](../../cad/fertigung/Kopfplatte_W-Seminar_Alu5052_3mm.step), [drawing](../../cad/fertigung/Kopfplatte_W-Seminar_Alu5052_3mm.pdf)). The plate sits in the ring of the frame from below, held by 4 × M3 × 8.

![Floor seen with the LiDAR upside down](../../sichtfeld/bilder/sichtfeld-lidar-kopfueber.png)

## Known weaknesses

One of the two calculated rollover cases for the cage is below the target safety factor ([results](../results.md)).
