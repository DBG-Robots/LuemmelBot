# Sensors and field of view

| Sensor | Count | Mounting |
|---|--:|---|
| Livox Mid-360S | 1 | front, tilted 10° forward, connector to the right |
| EduArt Minipanel with TMF8829 | 4 | two to the sides (20° down), two to the rear (about 30° outward, 15° down) |
| USB camera, wide angle | 1 | fixed in the front, 20° down |
| USB camera, 160° fisheye | 1 | in the hand of the arm |

The Mid-360S has a vertical field of view of −7° to +52°. Tilted forward it sees the floor well in front but hardly at the sides and rear. The four ToF sensors (about 68° × 53°) close this gap.

## W-Seminar variant

For terrain experiments the LiDAR hangs upside down in a printed frame, 30 cm above the floor. Livox support confirmed that this position is permissible; the main effect of a low mounting height is that the floor limits the field of view.

## Coverage

Visible flat floor within 1 m of the robot centre, geometric calculation with self-occlusion, ToF range 2 m. These figures were computed with the LiDAR at 20° and without the arm and have not been updated for the current layout.

| Sector | LiDAR only | with ToF | upside down, LiDAR only | upside down, with ToF |
|---|--:|--:|--:|--:|
| front | 69 % | 69 % | 87 % | 87 % |
| sides | 11 % | 81 % | 91 % | 95 % |
| rear | 0 % | 93 % | 87 % | 93 % |
| total | 22 % | 81 % | 89 % | 93 % |

Interactive views: [sichtfeld/](../sichtfeld/README.md).
