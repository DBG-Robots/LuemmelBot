#!/usr/bin/env python3
"""Generate RMRC test lanes as Gazebo worlds, with the spawn pose for this robot.

Layouts follow the photos and drawings in the RMRC rulebooks. Stated in the rulebooks: 30 cm walled lanes,
bottleneck = 120 % of the robot's diagonal, 15 deg incline, wheels resting 1 cm on each Align rail, 5 cm
free-rolling hurdle pipes (stacked double one way, two singles the other), stairs 76-90 mm rise and
330-380 mm landing, elevated ramps 5-15 cm. Everything marked (est.) was estimated from those photos, as the
Arena Construction Guide was not available. Correct those values in DIM.

    rmrc_courses.py --list
    rmrc_courses.py --course elevated_ramps --seed 7 --out world.sdf
"""
import argparse, json, math, random

ROBOT = dict(length=0.3860, width_level=0.2958, wheel_outer_y=0.1403)   # from the CAD, written by build_ros.py
SPAWN_HEIGHT = 0.086      # base_link above the surface: settles without dropping far

DIM = dict(
    lane_width=0.30,
    section_length=1.2,       # (est.) one straight of the Z-shaped lane, 8 tiles; 1.8 m overall matches the older rulebook
    overlap=0.6,              # (est.) 4 tiles where the two straights sit side by side
    pallet_height=0.07,       # (est.) yellow frame plus OSB floor under the clear-walled lanes
    clear_wall_height=0.20,   # (est.) polycarbonate
    osb_wall_height=0.40,     # (est.) K-rail and hurdle boxes
    wall_thickness=0.012,     # (est.) outside the 30 cm
    incline_deg=15.0,
    bottleneck_factor=1.2,
    tile=0.15,                # 2 tiles across the 30 cm lane; older rulebook: 15 cm squares
    ramp_slope_deg=15.0,      # (est.) along the lane
    ramp_cross_deg=8.0,       # (est.) across the lane, which is what makes the ramps cross over
    elevated_min=0.05, elevated_max=0.15,
    elevated_slope_deg=18.0,  # (est.)
    stair_rise=0.085,         # rule: 76-90 mm
    stair_landing=0.355,      # rule: 330-380 mm
    stair_width=0.40,         # (est.) two blocks, as in the photo
    align_height=0.14,        # (est.) block on its side
    align_rail_length=1.0,    # (est.) two blocks
    align_rail_width=0.20,    # (est.) one block
    align_field_depth=0.40,   # (est.) two rows of pavers
    align_field_width=1.0,    # (est.) two pavers, reaching past the rails on one side
    krail_width=0.09, krail_height=0.045,   # (est.)
    krail_tilt_deg=15.0,      # (est.) crossover floor panels
    tube_radius=0.025, tube_mu=0.25, tube_mass=0.20,   # 5 cm pipe, slippery and free rolling
    maze_cell=0.60,           # (est.) hallway and room width
    maze_wall_height=0.30,    # (est.)
    drum_radius=0.09,         # (est.) the large round obstacles
)
OSB, GREY, YELLOW, PIPE, WHITE, CLEAR, ORANGE, WOOD = (.76, .62, .40), (.72, .72, .70), (.85, .68, .15), (.4, .42, .45), (.95, .95, .95), (.75, .85, .95), (.85, .35, .15), (.62, .42, .30)
IDENT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return ((1, 0, 0), (0, c, -s), (0, s, c))


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def mul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def apply(A, v):
    return tuple(sum(A[i][k] * v[k] for k in range(3)) for i in range(3))


def rpy_of(R):
    p = math.asin(max(-1, min(1, -R[2][0])))
    if abs(R[2][0]) > 0.99999:
        return 0.0, p, math.atan2(-R[0][1], R[1][1])
    return math.atan2(R[2][1], R[2][2]), p, math.atan2(R[1][0], R[0][0])


def slope_R(gx, gy):
    """Rotation whose top face has height gradient (gx, gy)."""
    nx = math.sqrt(1 + gx * gx)
    x = (1 / nx, 0, gx / nx)
    nz = math.sqrt(1 + gx * gx + gy * gy)
    z = (-gx / nz, -gy / nz, 1 / nz)
    y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0])
    return tuple((x[i], y[i], z[i]) for i in range(3))


class Course:
    def __init__(self, name):
        self.name, self.items = name, []
        self.R, self.t = IDENT, (0, 0, 0)
        self.spawn = None

    def frame(self, R=IDENT, t=(0, 0, 0)):
        self.R, self.t = R, t

    def _world(self, c, R):
        p = apply(self.R, c)
        return tuple(p[i] + self.t[i] for i in range(3)), mul(self.R, R)

    def box(self, c, size, R=IDENT, colour=OSB, collide=True, alpha=1.0):
        pos, rot = self._world(c, R)
        self.items.append(dict(kind='box', pos=pos, R=rot, size=size, colour=colour, collide=collide, alpha=alpha))

    def extent(self, x0, x1, y0, y1, z0, z1, colour=OSB, collide=True):
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), colour=colour, collide=collide)

    def drum(self, x, y, radius, height, colour=ORANGE):
        pos, rot = self._world((x, y, height / 2), IDENT)
        self.items.append(dict(kind='cyl', pos=pos, R=rot, radius=radius, length=height, colour=colour, collide=True, alpha=1.0))

    def tile(self, cx, cy, top, sx, sy, R, depth, colour=OSB):
        """A block whose top face is centred at (cx, cy, top) and tilted by R."""
        n = apply(R, (0, 0, depth / 2))
        self.box((cx - n[0], cy - n[1], top - n[2]), (sx, sy, depth), R=R, colour=colour)

    def wall(self, a, b, inside, height, z0=0.0, colour=OSB, alpha=1.0):
        """Wall from a to b (x, y) whose face on the `inside` side lies exactly on the line a-b."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        if (inside[0] - a[0]) * nx + (inside[1] - a[1]) * ny > 0:
            nx, ny = -nx, -ny
        t = DIM['wall_thickness']
        cx, cy = (a[0] + b[0]) / 2 + nx * t / 2, (a[1] + b[1]) / 2 + ny * t / 2
        self.box((cx, cy, z0 + height / 2), (length, t, height), R=rz(math.atan2(dy, dx)), colour=colour, alpha=alpha)

    def tube(self, x, y, z, length):
        """Free-rolling pipe across the lane."""
        pos, _ = self._world((x, y, z), IDENT)
        self.items.append(dict(kind='tube', pos=pos, R=rx(-math.pi / 2), radius=DIM['tube_radius'], length=length, colour=PIPE, collide=True,
                               mu=DIM['tube_mu'], mass=DIM['tube_mass'], alpha=1.0))

    def spawn_at(self, x, y, surface=0.0, yaw=0.0):
        pos, rot = self._world((x, y, surface + SPAWN_HEIGHT), rz(yaw))
        r, p, yw = rpy_of(rot)
        self.spawn = dict(x=pos[0], y=pos[1], z=pos[2], roll=r, pitch=p, yaw=yw)


def z_extents(overlap):
    half, L = overlap / 2, DIM['section_length']
    return (half - L, half), (-half, L - half)     # x range of straight A (y > 0) and straight B (y < 0)


def pallet(c, overlap):
    """The Z-shaped yellow frame and OSB floor. Local z = 0 is the top of the floor."""
    A, B = z_extents(overlap)
    W, h = DIM['lane_width'], DIM['pallet_height']
    for xs, y0, y1 in ((A, 0, W), (B, -W, 0)):
        c.extent(xs[0], xs[1], y0, y1, -h, -.015, colour=YELLOW)
        c.extent(xs[0], xs[1], y0, y1, -.015, 0)


def z_walls(c, overlap, height, clear, osb_centre=False):
    """Walls of the Z lane, with their inside faces exactly 30 cm apart."""
    W = DIM['lane_width']
    (ax0, ax1), (bx0, bx1) = z_extents(overlap)
    half = overlap / 2
    # the polycarbonate must stay opaque: the GPU lidar is render-based and sees nothing through a transparent visual
    outer = dict(colour=CLEAR) if clear else dict(colour=OSB)
    centre = dict(colour=OSB) if osb_centre or not clear else outer
    c.wall((ax0, W), (ax1, W), (0, W / 2), height, **outer)
    c.wall((ax0, 0), (ax0, W), (0, W / 2), height, **outer)
    c.wall((bx0, -W), (bx1, -W), (0, -W / 2), height, **outer)
    c.wall((bx1, -W), (bx1, 0), (0, -W / 2), height, **outer)
    c.wall((ax1, 0), (ax1, W), (0, W / 2), height, **centre)       # the two inner ends set the bottleneck
    c.wall((bx0, -W), (bx0, 0), (0, -W / 2), height, **centre)
    near = W if osb_centre else 0.0
    c.wall((-half - near, 0), (-half, 0), (ax0 + .1, W / 2), height, **centre) if near else None
    c.wall((half, 0), (half + near, 0), (bx1 - .1, -W / 2), height, **centre) if near else None
    if ax0 < -half - near:
        c.wall((ax0, 0), (-half - near, 0), (ax0 + .1, W / 2), height, **outer)
    if bx1 > half + near:
        c.wall((half + near, 0), (bx1, 0), (bx1 - .1, -W / 2), height, **outer)


# ---- courses ---------------------------------------------------------------------------------------------
def incline_center(setting, seed):
    """Two straights offset sideways. Their overlap is the bottleneck, set to 120 % of the robot's diagonal."""
    c = Course('incline_center')
    W = DIM['lane_width']
    ov = DIM['bottleneck_factor'] * math.hypot(ROBOT['length'], ROBOT['width_level'])
    A, B = z_extents(ov)
    h = DIM['pallet_height']
    if setting == 'incline15':
        a = math.radians(DIM['incline_deg'])
        lift = -A[0] * math.sin(a) + h
        c.frame(ry(-a), (0, 0, lift))
    else:
        c.frame(IDENT, (0, 0, h))
    pallet(c, ov)
    z_walls(c, ov, DIM['clear_wall_height'], clear=True, osb_centre=True)
    c.spawn_at(A[0] + ROBOT['length'] / 2 + .03, W / 2)
    spawn = c.spawn
    if setting == 'incline15':      # timber legs under the high end, as in the photo
        top = apply(c.R, (B[1], 0, -h))
        c.frame()
        for y in (-W, 0):
            c.extent(top[0] - .06, top[0], y - .045 if y else -.045, y if y else 0, 0, top[2] + lift, colour=YELLOW)
        c.spawn = spawn
    return c


def ramps_crossover(setting, seed):
    c = Course('ramps_crossover')
    ov, W, T = DIM['overlap'], DIM['lane_width'], DIM['tile']
    h = DIM['pallet_height']
    A, B = z_extents(ov)
    c.frame(IDENT, (0, 0, h))
    pallet(c, ov)
    s = math.tan(math.radians(DIM['ramp_slope_deg']))
    cross = math.tan(math.radians(DIM['ramp_cross_deg']))
    centre = .05
    for sign, xs in ((1, A), (-1, B)):
        for i in range(int(round((xs[1] - xs[0]) / T))):
            cx = xs[0] + T * (i + .5)
            for j in range(2):
                cy = sign * T * (j + .5)
                if setting == 'pinwheel':     # 2 x 2 blocks whose ramps turn 90 deg around the block's centre
                    gx, gy = {(0, 0): (s, 0), (1, 0): (0, s), (1, 1): (-s, 0), (0, 1): (0, -s)}[(i % 2, j)]
                else:                         # continuous: planes that share their edges, up and down the lane, leaning across it
                    gx, gy = s * (-1)**i, sign * cross * (-1)**j
                c.tile(cx, cy, centre, T * math.hypot(1, gx), T * math.hypot(1, gy), slope_R(gx, gy), centre + .01)
    z_walls(c, ov, DIM['clear_wall_height'], clear=True)
    c.spawn_at(A[0] + ROBOT['length'] / 2 + .03, W / 2, centre + T / 2 * s + .005)
    return c


def elevated_ramps(setting, seed):
    """Blocks 5-15 cm tall with sloped tops, 2 across the lane, end to end. Random with a seed."""
    c = Course('elevated_ramps')
    rng = random.Random(1 if seed is None else seed)
    ov, W, T = DIM['overlap'], DIM['lane_width'], DIM['tile']
    h = DIM['pallet_height']
    A, B = z_extents(ov)
    c.frame(IDENT, (0, 0, h))
    pallet(c, ov)
    slope = math.radians(DIM['elevated_slope_deg'])
    lo, hi = DIM['elevated_min'], DIM['elevated_max']
    mid = (lo + hi) / 2
    phase = rng.uniform(0, 2 * math.pi)
    spawn_x = A[0] + ROBOT['length'] / 2 + .01
    highest = lo
    for sign, xs in ((1, A), (-1, B)):
        for i in range(int(round((xs[1] - xs[0]) / T))):
            cx = xs[0] + T * (i + .5)
            for j in range(2):
                cy = sign * T * (j + .5)
                height = mid + (hi - lo) / 2 * math.sin(2 * math.pi * (cx + cy) / .9 + phase) + rng.uniform(-.025, .025)
                height = max(lo, min(hi, height))
                diag = rng.choice((math.pi / 4, 3 * math.pi / 4, -math.pi / 4, -3 * math.pi / 4))   # tops fall towards a corner
                R = mul(rz(diag), mul(ry(slope), rz(-diag)))
                c.tile(cx, cy, height, T, T, R, height + .01)
                if sign == 1 and abs(cx - spawn_x) < ROBOT['length'] / 2 + T:
                    highest = max(highest, height)
    z_walls(c, ov, DIM['clear_wall_height'] + .05, clear=True)
    c.spawn_at(spawn_x, W / 2, highest + T / math.sqrt(2) * math.tan(slope))
    return c


def stairs(setting, seed):
    """L-shaped: the top landing sits on the corner, with a flight down from it in two directions."""
    c = Course('stairs')
    rise, land, w = DIM['stair_rise'], DIM['stair_landing'], DIM['stair_width']
    for i in range(3):
        c.extent(i * land, (i + 1) * land, -w / 2, w / 2, 0, (i + 1) * rise, colour=GREY)
    x0, x1 = 2 * land, 3 * land
    for i in (2, 1):
        y = w / 2 + (2 - i) * land
        c.extent(x0, x1, y, y + land, 0, i * rise, colour=GREY)
    c.spawn_at(-ROBOT['length'] / 2 - .05, 0)
    return c


def align(setting, seed):
    """C-shaped: two rails with the abyss between, and wider end fields reaching past them on one side."""
    c = Course('align')
    h, L, rw = DIM['align_height'], DIM['align_rail_length'], DIM['align_rail_width']
    depth, fw = DIM['align_field_depth'], DIM['align_field_width']
    inner = ROBOT['wheel_outer_y'] - .010    # each wheel rests on 1 cm of rail
    outer = inner + rw
    c.extent(-depth, 0, -outer, fw - outer, 0, h, colour=GREY)
    c.extent(L, L + depth, -outer, fw - outer, 0, h, colour=GREY)
    for s in (1, -1):
        y0, y1 = sorted((s * inner, s * outer))
        c.extent(0, L, y0, y1, 0, h, colour=GREY)
        y0, y1 = sorted((s * inner, s * (inner + .012)))
        c.extent(0, L, y0, y1, h, h + .001, colour=YELLOW, collide=False)    # the guide line
    c.spawn_at(-depth / 2, 0, h)
    return c


def k_rails(setting, seed):
    """A tall box with beams zigzagging wall to wall, plus cross beams. Crossover floor panels lean opposite ways."""
    c = Course('k_rails')
    ov, W = DIM['overlap'], DIM['lane_width']
    A, B = z_extents(ov)
    w, kh = DIM['krail_width'], DIM['krail_height']
    tilt = math.radians(DIM['krail_tilt_deg']) if setting == 'crossover' else 0.0
    h0 = W / 2 * math.sin(tilt) + .02
    flip = [1]

    def panel(x0, x1, y0, beam=None, cross=False, flat=False):
        lean = 0.0 if flat else tilt * flip[0]
        flip[0] = -flip[0]
        c.frame(rx(lean), (0, y0, h0))
        half = W / 2 / math.cos(lean)
        c.extent(x0, x1, -half, half, -.015, 0)
        if beam:
            ya, yb = beam
            dx, dy = x1 - x0, (yb - ya) * half
            c.box(((x0 + x1) / 2, 0, kh / 2), (math.hypot(dx, dy), w, kh), R=rz(math.atan2(dy, dx)), colour=YELLOW)
        if cross:
            c.box((x1 - w / 2, 0, kh / 2), (w, 2 * half, kh), colour=YELLOW)

    a, b = W / 2, -W / 2
    panel(A[0], -.45, a, flat=True)
    panel(-.45, -.15, a, beam=(-1, 1))
    panel(-.15, .15, a, beam=(1, -1), cross=True)
    panel(.15, A[1], a, flat=True)
    panel(B[0], -.15, b, flat=True)
    panel(-.15, .15, b, beam=(1, -1))
    panel(.15, .45, b, beam=(-1, 1), cross=True)
    panel(.45, .75, b, beam=(1, -1))
    panel(.75, B[1], b, flat=True)
    c.frame(IDENT, (0, 0, 0))
    z_walls(c, ov, DIM['osb_wall_height'], clear=False)
    c.frame(IDENT, (0, a, h0))
    c.spawn_at(A[0] + ROBOT['length'] / 2 + .01, 0)
    return c


def hurdle_terrain(setting, seed):
    """The floor climbs in levels with a loose pipe at each riser: up one straight, over the top, down the other.

    Single: one pipe at every step. Double: a stack of two up one big step, two single steps back down.
    """
    c = Course('hurdle_terrain')
    ov, W = DIM['overlap'], DIM['lane_width']
    A, B = z_extents(ov)
    r = DIM['tube_radius']
    pipe = 2 * r
    tube_len = W - .004
    c.frame(IDENT, (0, 0, .015))
    c.extent(A[0], A[1], 0, W, -.015, 0)
    c.extent(B[0], B[1], -W, 0, -.015, 0)

    def pipes(x, y, floor, layers=1):
        for k in range(layers):
            c.tube(x, y, floor + r * (2 * k + 1), tube_len)

    a, b = W / 2, -W / 2
    top = 2 * pipe
    if setting == 'double':
        riser = -.30
        pipes(riser - r - .001, a, 0, 2)
        c.extent(riser, A[1], 0, W, 0, top)
    else:
        r1, r2 = -.38, -.02
        pipes(r1 - r - .001, a, 0)
        c.extent(r1, r2, 0, W, 0, pipe)
        pipes(r2 - r - .001, a, pipe)
        c.extent(r2, A[1], 0, W, 0, top)
    d1, d2 = .25, .60      # always two single steps back down
    c.extent(B[0], d1, -W, 0, 0, top)
    pipes(d1 + r + .001, b, pipe)
    c.extent(d1, d2, -W, 0, 0, pipe)
    pipes(d2 + r + .001, b, 0)
    z_walls(c, ov, DIM['osb_wall_height'], clear=False)
    c.spawn_at(A[0] + ROBOT['length'] / 2 + .02, a)
    return c


def labyrinth(setting, seed):
    """A winding two-room-wide footprint with alcoves, QR sheets, large round obstacles and a sensor crate."""
    c = Course('labyrinth')
    C, h = DIM['maze_cell'], DIM['maze_wall_height']
    route = [(0, 0), (0, 1), (1, 1), (1, 2), (1, 3), (0, 3), (0, 2)]
    active = set(route)
    open_edges = set()
    if seed is None:      # the layout in the rulebook photo
        open_edges = {frozenset(p) for p in zip(route, route[1:])}
    else:                 # the same footprint with random connections, always one route between any two rooms
        rng = random.Random(seed)
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            x, y = stack[-1]
            options = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, y + dy) in active and (x + dx, y + dy) not in seen]
            if options:
                n = rng.choice(options)
                open_edges.add(frozenset(((x, y), n)))
                seen.add(n)
                stack.append(n)
            else:
                stack.pop()
    done = set()
    qr = 0
    for x, y in sorted(active):
        c.extent(x * C, (x + 1) * C, y * C, (y + 1) * C, -.015, 0)
    for x, y in route:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if frozenset(((x, y), n)) in open_edges:
                continue
            edge = frozenset(((x, y), n))
            if edge not in done:
                done.add(edge)
                ex, ey = (x + .5 + dx / 2) * C, (y + .5 + dy / 2) * C
                size = (.018, C + .018, h) if dx else (C + .018, .018, h)
                c.box((ex, ey, h / 2), size)
            # QR sheets on the walls of each room, blank here: swap in real QR textures for detection tests
            if qr % 2 == 0:
                ex, ey = (x + .5 + dx * .483) * C, (y + .5 + dy * .483) * C
                c.box((ex, ey, .19), (.002, .21, .21) if dx else (.21, .002, .21), colour=WHITE, collide=False)
            qr += 1
    r = DIM['drum_radius']
    c.drum(2 * C - r - .01, 2.5 * C, r, h)
    c.drum(2 * C - r - .01, 3.5 * C, r, h)
    c.drum(r + .01, 3.5 * C, r, h)
    c.extent(C - .10, C - .009, .19, .41, 0, .22, colour=WOOD)    # the sensor crate
    if setting == 'k_rail':
        k, w = DIM['krail_height'], DIM['krail_width']
        for x, y in route[1:]:
            c.box(((x + .5) * C, (y + .5) * C, k / 2), (.40, w, k), R=rz(math.pi / 4 * (1 if (x + y) % 2 else -1)), colour=YELLOW)
    c.spawn_at(C / 2, C / 2 - .05, 0.0, yaw=math.pi / 2)
    return c


COURSES = dict(
    incline_center=(('horizontal', 'incline15'), incline_center),
    ramps_crossover=(('continuous', 'pinwheel'), ramps_crossover),
    elevated_ramps=(('horizontal',), elevated_ramps),
    stairs=(('horizontal',), stairs),
    align=(('horizontal',), align),
    k_rails=(('flat', 'crossover'), k_rails),
    hurdle_terrain=(('single', 'double'), hurdle_terrain),
    labyrinth=(('flat', 'k_rail'), labyrinth),
)


def generate(course, setting='', seed=None):
    settings, fn = COURSES[course]
    setting = setting or settings[0]
    if setting not in settings:
        raise ValueError(f'{course} has settings {settings}, not {setting!r}')
    c = fn(setting, seed)
    c.setting = setting
    return c


def _pose(item):
    p, r = item['pos'], rpy_of(item['R'])
    return ' '.join(f'{v:.5f}' for v in (*p, *r))


def _geom(item):
    if item['kind'] == 'box':
        s = item['size']
        return f'<box><size>{s[0]:.5f} {s[1]:.5f} {s[2]:.5f}</size></box>'
    return f"<cylinder><radius>{item['radius']:.5f}</radius><length>{item['length']:.5f}</length></cylinder>"


def _material(colour):
    c = ' '.join(f'{v:.3f}' for v in colour)
    return f'<material><ambient>{c} 1</ambient><diffuse>{c} 1</diffuse></material>'


def world_sdf(c):
    parts = []
    tubes = []
    for i, it in enumerate(c.items):
        if it['kind'] == 'tube':
            m, r, l = it['mass'], it['radius'], it['length']
            ixx, izz = m * (3 * r * r + l * l) / 12, m * r * r / 2
            mu = it['mu']
            tubes.append(f'''<model name="pipe_{i}"><pose>{_pose(it)}</pose><link name="l"><inertial><mass>{m}</mass><inertia><ixx>{ixx:.6f}</ixx><iyy>{ixx:.6f}</iyy><izz>{izz:.6f}</izz></inertia></inertial>
        <collision name="c"><geometry>{_geom(it)}</geometry><surface><friction><ode><mu>{mu}</mu><mu2>{mu}</mu2></ode></friction></surface></collision>
        <visual name="v"><geometry>{_geom(it)}</geometry>{_material(it['colour'])}</visual></link>
        <joint name="roll" type="continuous"><parent>world</parent><child>l</child><axis><xyz>0 0 1</xyz><dynamics><damping>0.0005</damping></dynamics></axis></joint></model>''')
            continue
        col = f'<collision name="c{i}"><pose>{_pose(it)}</pose><geometry>{_geom(it)}</geometry></collision>' if it['collide'] else ''
        clear = f"<transparency>{1 - it['alpha']:.2f}</transparency>" if it['alpha'] < 1 else ''
        parts.append(f'{col}<visual name="v{i}"><pose>{_pose(it)}</pose><geometry>{_geom(it)}</geometry>{_material(it["colour"])}{clear}</visual>')
    joined = '\n        '.join(parts)
    pipes = '\n    '.join(tubes)
    return f'''<?xml version="1.0"?>
<!-- Generated by rmrc_courses.py: {c.name}, setting {c.setting} -->
<sdf version="1.9">
  <world name="dbg_world">
    <physics name="1ms" type="ignored"><max_step_size>0.001</max_step_size><real_time_factor>1.0</real_time_factor></physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
    <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>
    <light type="directional" name="sun"><pose>0 0 10 0 0 0</pose><direction>-0.5 0.1 -0.9</direction><diffuse>0.9 0.9 0.9 1</diffuse></light>
    <model name="ground"><static>true</static><link name="link">
      <collision name="c"><geometry><plane><normal>0 0 1</normal><size>50 50</size></plane></geometry></collision>
      <visual name="v"><geometry><plane><normal>0 0 1</normal><size>50 50</size></plane></geometry><material><ambient>0.3 0.3 0.33 1</ambient><diffuse>0.3 0.3 0.33 1</diffuse></material></visual>
    </link></model>
    <model name="course"><static>true</static><link name="l">
        {joined}
    </link></model>
    {pipes}
  </world>
</sdf>
'''


def main():
    ap = argparse.ArgumentParser(description='Generate an RMRC lane as a Gazebo world')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--course', choices=sorted(COURSES))
    ap.add_argument('--setting', default='')
    ap.add_argument('--seed', type=int)
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.list or not a.course:
        for name, (settings, _) in COURSES.items():
            print(f'{name}: {", ".join(settings)}')
        return
    c = generate(a.course, a.setting, a.seed)
    if a.out:
        open(a.out, 'w').write(world_sdf(c))
    print(json.dumps(c.spawn))


if __name__ == '__main__':
    main()
