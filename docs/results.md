# Results

## Calculated strength

Linear finite element estimates for single printed parts under a steady load, typical dry print at room temperature. They do not cover impact, fatigue or heat. The target safety factor is 2, for the battery parts 1.5.

| Part and load case | Safety factor |
|---|--:|
| Lower wishbone, landing on a block | 2.1 |
| Lower wishbone, landing at mid spring travel | 2.0 |
| Upper wishbone, hit on an edge | 2.0 |
| Wheel ring, 60 N sideways on its edge | 2.4 |
| Battery tray, shock forwards / backwards / sideways | 1.7 / 1.7 / 1.7 |
| LiDAR cage arch, rollover B | 2.3 |
| LiDAR cage arch, rollover A | **1.5, below target** |
| Upper arm, 300 g at full reach | 4.5 |
| Forearm, 300 g stretched | 6.8 |
| Arm base, arm stretched backwards / sideways | 3.0 / 2.1 |
| Arm base, folded arm rest in a fall | 2.1 |
| Gripper, 300 g stretched | 3.4 |
| Gripper finger, 40 N grip force | 3.1 |
| Left gripper neck, 40 N | 2.7 |
| Left rack / right slider, 40 N | 3.1 / 2.3 |

## Courses in simulation

Gazebo, courses from the RMRC 2023 Construction Guide, 30 random poses per course. The value is the share of short drives of 10 to 12 cm that reach their goal without getting stuck. Differences below about 10 points are within the scatter.

| Course | Before 1 January 2027 | Now |
|---|--:|--:|
| Ramps on crossover slope, turned ramps | 29 % | 63 % |
| Ramps on crossover slope, continuous | 63 % | 69 % |
| Elevated ramps | 17 % | 31 % |
| K-rails, flat | 71 % | 96 % |
| K-rails on crossover slope | 69 % | 82 % |
| Hurdles, one layer | 94 % | 90 % |
| Hurdles, two layers | 81 % | 85 % |
| Incline, 15° | 85 % | 85 % |
| Sand and gravel, as a firm surface | 54 % | 60 % |
| Wheel lift when driving into a wall at an angle, mean | 31 mm | 14 mm |

How far the wheels sink into sand and gravel is not simulated. Method: [`tools/mobility.py`](https://github.com/DBG-Robots/LuemmelBot-Sim/blob/main/tools/mobility.py).

## Key figures

Calculated: mass about 6 kg, width 285 mm, grip force at the torque limit 40 N.
