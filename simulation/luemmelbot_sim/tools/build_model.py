"""Generate the luemmelbot_sim description package from the tessellated CAD parts.

Input : build/parts.json + build/parts.npz (see extract_parts.py)
Output: luemmelbot_sim/ with meshes, urdf/luemmelbot_sim.urdf, model.sdf, world.sdf

Every assumed number lives in the block below. Change one and rerun.
Frames: CAD is Y up, Z forward (+Z is the DBG-Robots plate / battery end), so
ROS x = CAD z - 80, y = CAD x + 30, z = CAD y - 33 (base_link on the middle axle).
"""
import json, math, os, re, shutil
import numpy as np, trimesh, fast_simplification
from scipy.optimize import brentq

# ---------------- ASSUMPTIONS (nothing here was measured on the real robot) ---
DENSITY = dict(printed=0.85, wheel=0.65, alu=2.70, steel=7.85, brass=8.50,
               plastic=1.20, motor=5.50, gearbox=6.00, electronics=2.20)  # g/cm3
BATTERY_KG = 0.85          # 16 x 18650 fits the 145.6 x 36.4 x 67.5 dummy exactly
WIRING_KG = 0.10           # cables and connectors missing from CAD
SPRING_FREE_MM = 50.0      # reads the "50 mm" as the spring's free length
REST_COMPRESSION_MM = 6.3  # rest pose: damper this far in from full extension, the state drawn in the CAD file
DROOP_STOP_DEG = 42.0      # the motor reaches the frame bracket by 44 deg, before the shock tops out at 53 (scan_travel.py)
DAMPING_RATIO = 0.35       # typical soft-ride value
WHEEL_MU = 1.0             # rubber on a hard floor
WHEEL_EFFORT_NM = 1.0      # 2232U + 22GPT 89:1 estimate
WHEEL_MAX_RAD_S = 8.0      # same estimate
WHEEL_BEARING_DAMPING = 0.01
# Datasheet values. The A1 body size, mass and scan-plane height, and the Mid-360S optical height, are from
# memory: check them against your units. Mid-360S scans in a non-repeating pattern, which gpu_lidar cannot do,
# so it is approximated by a grid with the same field of view and point rate. Its 0.1 m minimum range is raised
# to 0.2 m in sim to drop returns off the robot itself.
LIDARS = dict(
    mid360s=dict(samples=1000, channels=20, vfov_deg=(-7.0, 52.0), range_m=(0.2, 40.0), hz=10, noise_m=0.02,
                 mass_kg=0.265, size_mm=(65.0, 65.0, 60.0), optical_mm=47.0, riser_mm=0.0, shape='cylinder'),
    a1=dict(samples=1450, channels=1, vfov_deg=(0.0, 0.0), range_m=(0.15, 12.0), hz=5.5, noise_m=0.01,
            mass_kg=0.17, size_mm=(96.8, 70.3, 55.0), optical_mm=31.0, riser_mm=16.0, shape='box'))
REFERENCE_LIDAR = 'mid360s'    # the spring is sized with this one; a lighter sensor just rests slightly higher
LIDAR_MOUNT_KG = 0.03
LIDAR_XY_MM = (0.0, 0.0)       # centred on the top frame, above the middle axle
FRAME_TOP_Z_MM = 82.0          # top of the upper beams, CAD y = 115
PLATE_MM = 3.0
# IMU, typical MEMS noise figures. Orientation assumed aligned with the robot: check it against your HAT layout.
IMU = dict(hz=200, gyro_noise=0.002, gyro_bias=0.0001, accel_noise=0.02, accel_bias=0.005)
# ---------------- MEASURED FROM THE STEP FILE (mm) ----------------------------
DROOP_MM = 6.3             # rod is 6.39 mm inside the housing in CAD (user: 6.3)
BUMP_MM = 10.57            # spring cup reaches the housing
SEAT_TO_SEAT_CAD_MM = 34.88
INNER_U, INNER_L = (35.17, 33.03), (35.17, -25.47)   # arm hole positions as drawn: the arm meshes' origins
PIVOT_U, PIVOT_L = (35.16, 35.53), (35.16, -23.0)    # the real axles (shaft axes): arm holes and top shock eye all go here
EYE_L, EYE_U = (56.17, -25.44), (35.32, 41.43)       # shock eyes as drawn: the shock meshes' origins
ARM_MM = 60.0
WHEEL_U = 125.0
WHEEL_R_MM, WHEEL_W_MM = 56.0, 42.0
RIM_R_MM = 41.5            # tyre/rim colour boundary (one solid in the STEP file)
CORNER_X = dict(front=0.137, middle=0.0, rear=-0.137)
SHOCK_Z_OFFSET_MM = dict(a=25.0, b=-25.0)
FLOOR_Z_MM = -5.0 - 33.0   # underside of the frame in CAD, as base_link z
IMU_CAD_MM = (-18.05, 36.65, -42.95)   # LGA-14L package on Adapter_RPi5, the only IMU-style part on the HAT
# ------------------------------------------------------------------------------
G = 9.81
OUT = 'luemmelbot_sim'
PALETTE = dict(black=(.04, .04, .04), dark=(.2, .2, .2), steel=(.35, .35, .36),
               silver=(.6, .6, .6), red=(.7, .1, .1), gold=(.54, .41, .13),
               green=(.08, .38, .16), white=(.88, .88, .88))

idx = json.load(open('build/parts.json'))
npz = np.load('build/parts.npz')


def to_ros(v):
    v = np.asarray(v, float)
    return np.c_[(v[:, 2] - 80), (v[:, 0] + 30), (v[:, 1] - 33)] / 1000.0


def clean(text):
    return text.replace('(Mirror)', '').replace('Lower Wisbone', 'LowerWisbone').replace('Upper Wishbone', 'UpperWishbone')


def density_of(p):
    name, rest = clean(p['path'][-1]), clean('/'.join(p['path'][1:]))
    if re.search(r'Baseplate', rest): return DENSITY['alu']
    if 'Eduard' in rest: return DENSITY['electronics']
    if 'Frame' in p['path'][1]:
        return DENSITY['alu'] if re.search('MakerBeam|Makerbeam', rest) else DENSITY['printed']
    if re.match(r'Wheel:', name): return DENSITY['wheel']
    if re.search(r'Wheel hub|Wheel Nut', name): return DENSITY['printed']
    if re.search(r'Insert M3', name): return DENSITY['brass']
    if re.search(r'2232U', name): return DENSITY['motor']
    if re.search(r'22GPT-89', name): return DENSITY['gearbox']
    if re.search(r'flange|MotorMountBasePlate', name): return DENSITY['alu']
    if re.search(r'^Housing|Housing Spring Stop', name): return DENSITY['alu']
    if re.search(r'Bushing Housing|Spring Cup', name): return DENSITY['plastic']
    if 'Rod Bushing' in rest and '=>' in name: return DENSITY['plastic']
    if re.match(r'Rod Bushing', name): return DENSITY['plastic']
    if 'LowerWisbone' in rest and ('=>' in name or 'Arm' in name): return DENSITY['printed']
    if re.search(r'UpperWishboneArm|MotorHousing', name): return DENSITY['printed']
    return DENSITY['steel']   # bolts, nuts, shafts, rods, springs


def corner_of(p):
    """Return (side, corner, link) for suspension parts, None for chassis parts."""
    if len(p['path']) < 4 or 'Whisbone' not in p['path'][2]:
        return None
    side = 'left' if 'Mirror' in p['path'][2] else 'right'
    zc = (p['min'][2] + p['max'][2]) / 2
    corner = min(CORNER_X, key=lambda c: abs(CORNER_X[c] * 1000 + 80 - zc))
    rest = clean('/'.join(p['path'][3:]))
    if 'Wheel Construction' in rest or re.search(r'Motor:\d+/Shaft', rest): link = 'wheel'
    elif 'Upper' in rest: link = 'upper_arm'
    elif 'Lower' in rest: link = 'lower_arm'
    elif 'Shock' in rest:
        which = 'a' if zc - (CORNER_X[corner] * 1000 + 80) > 0 else 'b'
        low = re.search(r'/(rod|Rod Bushing|Spring Cup)', rest)
        link = f"shock_{which}_{'rod' if low else 'body'}"
    elif re.search(r'Motor|Insert', rest): link = 'upright'
    else: link = 'lower_arm'
    return side, corner, link


class Body:
    """Mass, centre of mass and inertia about the COM, in model coordinates."""
    def __init__(s, m=0.0, c=(0, 0, 0), I=None):
        s.m, s.c, s.I = m, np.array(c, float), np.zeros((3, 3)) if I is None else np.array(I)

    def __add__(s, o):
        m = s.m + o.m
        if m == 0: return Body()
        c = (s.m * s.c + o.m * o.c) / m
        def shift(b):
            d = b.c - c
            return b.I + b.m * ((d @ d) * np.eye(3) - np.outer(d, d))
        return Body(m, c, shift(s) + shift(o))

    def scaled(s, f): return Body(s.m * f, s.c, s.I * f)
    def moved(s, d): return Body(s.m, s.c + np.array(d), s.I)

    def about(s, origin):
        return Body(s.m, s.c - np.array(origin), s.I)


def box_body(m, mn, mx):
    d = np.array(mx) - np.array(mn)
    I = m / 12 * np.diag([d[1]**2 + d[2]**2, d[0]**2 + d[2]**2, d[0]**2 + d[1]**2])
    return Body(m, (np.array(mn) + np.array(mx)) / 2, I)


def part_body(p, tri, mass=None):
    occ_v = p['volume_mm3'] * 1e-9
    m = mass if mass is not None else occ_v * density_of(p) * 1000
    props = trimesh.triangles.mass_properties(tri, density=1.0)
    vol = props['volume']
    if abs(abs(vol) / max(occ_v, 1e-15) - 1) < 0.2:
        if vol < 0:
            props = trimesh.triangles.mass_properties(tri[:, ::-1], density=1.0)
            vol = props['volume']
        return Body(m, props['center_mass'], props['inertia'] * m / vol)
    return box_body(m, tri.min((0, 1)), tri.max((0, 1)))


def nearest_colour(c):
    if c is None: return 'dark'
    return min(PALETTE, key=lambda k: sum((a - b)**2 for a, b in zip(PALETTE[k], c)))


# ---------------- gather parts into links --------------------------------------
chassis, chassis_body = {}, Body()
links = {}     # (side, link) -> colour -> list of triangle arrays (front corner only)
bodies = {}    # (side, link) -> Body in front-corner model coords
mass_table = {}
check = {}
for p in idx:
    v, f = npz[f"v{p['id']}"], npz[f"f{p['id']}"]
    tri = to_ros(v)[f]
    where = corner_of(p)
    is_batt = 'Battery' in p['path'][1]
    if where is None:
        if is_batt:
            b = box_body(BATTERY_KG, tri.min((0, 1)), tri.max((0, 1)))
            colour = 'black'
        else:
            b = part_body(p, tri)
            colour = 'green' if 'Leiterplatte' in p['path'][-1] else nearest_colour(p['colour'])
        chassis_body = chassis_body + b
        if 'Leiterplatte' in p['path'][-1]:   # drilled boards stall simplification, so draw a plain slab
            chassis.setdefault(colour, []).append(trimesh.creation.box(bounds=[tri.min((0, 1)), tri.max((0, 1))]).triangles)
        elif not re.search(r'-(copper|soldermask)', p['path'][-1]):   # traces cost 100k triangles a layer
            chassis.setdefault(colour, []).append(tri)
        group = p['path'][1].split(':')[0]
        if 'Chassis' in group: group = 'Shafts'
        if group == 'Frame' and not re.search('MakerBeam|Makerbeam', '/'.join(p['path'])): group = 'Spoiler'
        mass_table[group] = mass_table.get(group, 0) + b.m
        continue
    side, corner, link = where
    b = part_body(p, tri)
    check.setdefault((side, corner, link), [0.0, 0])
    check[(side, corner, link)][0] += b.m
    check[(side, corner, link)][1] += 1
    if corner != 'front':
        continue
    bodies[(side, link)] = bodies.get((side, link), Body()) + b
    d = links.setdefault((side, link), {})
    if re.match(r'Wheel:', clean(p['path'][-1])):
        # tyre and rim are one solid: split by radius about the spin axis
        cen = tri.mean(1)
        rad = np.hypot(cen[:, 0] - CORNER_X['front'], cen[:, 2])
        d.setdefault('black', []).append(tri[rad * 1000 > RIM_R_MM])
        d.setdefault('red', []).append(tri[rad * 1000 <= RIM_R_MM])
    else:
        d.setdefault(nearest_colour(p['colour'] or PALETTE['steel']), []).append(tri)

for (s, c, l), (m, n) in sorted(check.items()):
    ref = check[('right', 'front', l)]
    assert n == ref[1] or s == 'left', (s, c, l, n, ref)
    assert abs(m - ref[0]) < max(0.1 * ref[0], 0.001), (s, c, l, m, ref)

mass_table['Wiring allowance'] = WIRING_KG
chassis_body = chassis_body + Body(WIRING_KG, chassis_body.c)



def lidar_geometry(cfg):
    """Mass, meshes and collision box for a LiDAR and its mount, in metres."""
    lx, ly = LIDAR_XY_MM[0] / 1000, LIDAR_XY_MM[1] / 1000
    ltop = FRAME_TOP_Z_MM / 1000
    plate_top = ltop + PLATE_MM / 1000
    lbase = plate_top + cfg['riser_mm'] / 1000
    z_opt = lbase + cfg['optical_mm'] / 1000
    sx, sy, sz = (v / 1000 for v in cfg['size_mm'])
    mn, mx = np.array([lx - sx / 2, ly - sy / 2, lbase]), np.array([lx + sx / 2, ly + sy / 2, lbase + sz])
    mount = [trimesh.creation.box(bounds=[(lx - .02, ly - .04, ltop), (lx + .02, ly + .04, plate_top)]).triangles]
    if cfg['riser_mm'] > 0:
        mount.append(trimesh.creation.box(bounds=[(lx - .02, ly - .02, plate_top), (lx + .02, ly + .02, lbase)]).triangles)
    if cfg['shape'] == 'cylinder':
        body = trimesh.creation.cylinder(radius=sx / 2, height=sz, sections=48)
        body.apply_translation(((mn + mx) / 2).tolist())
    else:
        body = trimesh.creation.box(bounds=[mn, mx])
    mass = box_body(LIDAR_MOUNT_KG, (lx - .02, ly - .04, ltop), (lx + .02, ly + .04, lbase)) + box_body(cfg['mass_kg'], mn, mx)
    return dict(xyz=(lx, ly, z_opt), box=(mn, mx), mass=mass, mount=mount, body=[body.triangles])


GEOM = {name: lidar_geometry(cfg) for name, cfg in LIDARS.items()}
chassis_no_lidar = chassis_body
chassis_body = chassis_no_lidar + GEOM[REFERENCE_LIDAR]['mass']
mass_table['LiDAR and mount'] = GEOM[REFERENCE_LIDAR]['mass'].m
IMU_POS = to_ros([IMU_CAD_MM])[0]
# Wide-angle cameras on the frame's front and rear edge, looking straight out. cam1 is the forward one and cam0 the
# reverse one, matching the cam_switcher defaults on the real robot. Posed in base_link: x, y, z (m), yaw (rad).
CAMERA_FOV_DEG, CAMERA_RES, CAMERA_HZ = 160.0, (640, 480), 15
CAMERAS = (('cam1', (0.150, 0.0, 0.090), 0.0), ('cam0', (-0.150, 0.0, 0.090), math.pi))

# the mirrored arms are not quite the same part, so average the two sides
corner_mass = {l: (bodies[('right', l)].m + bodies[('left', l)].m) / 2 for s, l in bodies if s == 'right'}
per_corner = sum(corner_mass.values())
TOTAL = chassis_body.m + 6 * per_corner


# ---------------- suspension kinematics (all in mm and radians) ----------------
def rot(p, pivot, th):
    du, dh = p[0] - pivot[0], p[1] - pivot[1]
    c, s = math.cos(th), math.sin(th)
    return pivot[0] + du * c + dh * s, pivot[1] - du * s + dh * c


EYE_L_ON_ARM = (PIVOT_L[0] + EYE_L[0] - INNER_L[0], PIVOT_L[1] + EYE_L[1] - INNER_L[1])
def eye_p(th): return rot(EYE_L_ON_ARM, PIVOT_L, th)
def length(th):
    p = eye_p(th)
    return math.hypot(p[0] - PIVOT_U[0], p[1] - PIVOT_U[1])


L_MESH = math.hypot(EYE_L[0] - EYE_U[0], EYE_L[1] - EYE_U[1])     # the length the shock is drawn at
L_FULL, L_MIN = L_MESH + DROOP_MM, L_MESH - BUMP_MM
TH_SHOCK_LIMIT = brentq(lambda t: length(t) - L_FULL, 0, 1.4)
TH_DROOP = min(TH_SHOCK_LIMIT, math.radians(DROOP_STOP_DEG))
TH_BUMP = brentq(lambda t: length(t) - L_MIN, -1.2, 0)
def lever(th, h=1e-5): return (length(th + h) - length(th - h)) / (2 * h)   # mm/rad

L_FREE = L_MESH + (SPRING_FREE_MM - SEAT_TO_SEAT_CAD_MM)
PRELOAD_MM = L_FREE - length(TH_DROOP)

m_arm = corner_mass['upper_arm'] + corner_mass['lower_arm']
m_rod = sum(v for k, v in corner_mass.items() if 'rod' in k)
m_unsprung = corner_mass['upright'] + corner_mass['wheel'] + m_arm / 2 + m_rod / 2
m_sprung_corner = (TOTAL - 6 * m_unsprung) / 6
W_SPRING = m_sprung_corner * G     # only sprung weight loads the springs

TH_REST = brentq(lambda t: length(t) - (L_FULL - REST_COMPRESSION_MM), 0, TH_SHOCK_LIMIT)
def wheel_force_per_k(th):
    """Vertical wheel force per N/mm of spring rate, both dampers of a corner."""
    return 2 * (L_FREE - length(th)) * lever(th) / (ARM_MM * math.cos(th))
K_SPRING = W_SPRING / wheel_force_per_k(TH_REST)     # N/mm per damper
def wheel_force(th): return K_SPRING * wheel_force_per_k(th)
Z_SHIFT = PIVOT_L[1] - INNER_L[1]                     # level arms on the shafts lift the wheel this far above the CAD pose
def q_of(th): return Z_SHIFT - ARM_MM * math.sin(th)  # wheel height against the CAD pose, + is up, mm

# straight-line fit for the sliding joint, tangent at the rest pose
Q_REST = q_of(TH_REST)
h = 1e-3
K_WHEEL = abs((wheel_force(TH_REST + h) - wheel_force(TH_REST - h)) / (q_of(TH_REST + h) - q_of(TH_REST - h)))   # N/mm
Q_REF = Q_REST - W_SPRING / K_WHEEL   # mm, below the droop stop, so it acts as preload
C_WHEEL = 2 * DAMPING_RATIO * math.sqrt(K_WHEEL * 1000 * m_sprung_corner)   # N*s/m
Q_DROOP, Q_BUMP = q_of(TH_DROOP), q_of(TH_BUMP)
clearance_cad = WHEEL_R_MM + FLOOR_Z_MM
TY = (ARM_MM * (1 - math.cos(TH_REST))) / 1000   # wheels sit this far inboard at rest
TILT_MESH = math.atan2(EYE_L[1] - EYE_U[1], EYE_L[0] - EYE_U[0])
def tilt(th):
    p = eye_p(th)
    return math.atan2(p[1] - PIVOT_U[1], p[0] - PIVOT_U[0])
def phi(th): return TILT_MESH - tilt(th)      # how far the drawn shock turns to reach this arm angle
# URDF shock joints are mimics, so they need a straight line over the travel
_ths = np.linspace(TH_BUMP, TH_DROOP, 61)
PHI_RATIO, PHI_OFFSET = (float(v) for v in np.polyfit(_ths, [phi(t) for t in _ths], 1))
ROD_RATIO_MM, ROD_OFFSET_MM = (float(v) for v in np.polyfit(_ths, [length(t) - L_MESH for t in _ths], 1))

report = dict(
    total_kg=TOTAL, per_corner_kg=per_corner, unsprung_corner_kg=m_unsprung,
    sprung_corner_kg=m_sprung_corner, group_mass_kg=mass_table, corner_mass_kg=corner_mass,
    shock_drawn_mm=L_MESH, shock_full_mm=L_FULL, shock_level_arms_mm=length(0.0), shock_limit_deg=math.degrees(TH_SHOCK_LIMIT),
    droop_deg=math.degrees(TH_DROOP), bump_deg=math.degrees(TH_BUMP), floor_contact_deg=math.degrees(TH_BUMP),
    wheel_droop_mm=-Q_DROOP, wheel_bump_mm=Q_BUMP, z_shift_mm=Z_SHIFT, lever_mm_per_rad_rest=lever(TH_REST),
    wheel_per_damper_level=ARM_MM / lever(0), wheel_per_damper_rest=ARM_MM * math.cos(TH_REST) / lever(TH_REST),
    spring_rate_n_per_mm=K_SPRING, preload_each_n=K_SPRING * PRELOAD_MM,
    damper_load_each_rest_n=K_SPRING * (L_FREE - length(TH_REST)),
    rest_arm_deg=math.degrees(TH_REST), rest_wheel_droop_mm=-Q_REST,
    clearance_cad_mm=clearance_cad, clearance_level_mm=clearance_cad - Z_SHIFT, clearance_rest_mm=clearance_cad - Q_REST,
    clearance_max_mm=clearance_cad - Q_DROOP, clearance_min_mm=clearance_cad - Q_BUMP,
    sdf_k_n_per_m=K_WHEEL * 1000, sdf_ref_m=Q_REF / 1000, sdf_c_ns_per_m=C_WHEEL,
    natural_freq_hz=math.sqrt(K_WHEEL * 1000 / m_sprung_corner) / (2 * math.pi),
    scrub_mm=dict(rest_from_level=TY * 1000, full_droop_from_rest=ARM_MM * (math.cos(TH_REST) - math.cos(TH_DROOP))),
)
fit = {}
for q in np.linspace(Q_DROOP, Q_BUMP, 7):
    th = math.asin((Z_SHIFT - q) / ARM_MM)
    fit[f"{q:+.1f}"] = dict(true_n=wheel_force(th), linear_n=K_WHEEL * (q - Q_REF))
report['wheel_force_fit'] = fit


# ---------------- meshes -------------------------------------------------------
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(f'{OUT}/meshes'); os.makedirs(f'{OUT}/urdf'); os.makedirs(f'{OUT}/models')
tri_count = 0


def export(name, tris, target):
    global tri_count
    tri = np.concatenate(tris)
    if not len(tri): return None
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(tri), process=True)
    if len(m.faces) > target:
        pts, faces = m.vertices.astype(np.float32), m.faces
        for agg in (5, 9):
            if len(faces) > target:
                pts, faces = fast_simplification.simplify(pts, faces, target_reduction=1 - target / len(faces), agg=agg)
        m = trimesh.Trimesh(pts, faces, process=False)
    m.export(f'{OUT}/meshes/{name}.stl')
    tri_count += len(m.faces)
    return name


def mirror_u(side): return -1.0 if side == 'right' else 1.0


def link_origin(side, link):
    """Link frame origin for the front corner, in model coordinates (metres)."""
    s = mirror_u(side)
    x = CORNER_X['front']
    pts = dict(lower_arm=(INNER_L, 0), upper_arm=(INNER_U, 0), upright=((INNER_L[0] + ARM_MM, INNER_L[1]), 0),
               wheel=((WHEEL_U, 0.0), 0))
    if link in pts:
        (u, hh), dz = pts[link]
        return np.array([x, s * u / 1000, hh / 1000])
    which = link[6]
    dx = SHOCK_Z_OFFSET_MM[which] / 1000
    u, hh = EYE_L if link.endswith('rod') else EYE_U
    return np.array([x + dx, s * u / 1000, hh / 1000])


mesh_of = {}
for (side, link), groups in links.items():
    o = link_origin(side, link)
    mesh_of[(side, link)] = []
    n = len(groups)
    for colour, tris in groups.items():
        target = 9000 if link == 'wheel' else 6000 if 'arm' in link or link == 'upright' else 2500
        name = export(f'{link}_{side}_{colour}', [t - o for t in tris if len(t)], target)
        if name: mesh_of[(side, link)].append((name, colour))

chassis_meshes = []
all_tris = sum(len(t) for g in chassis.values() for t in g)
for colour, tris in chassis.items():
    frac = sum(len(t) for t in tris) / all_tris
    name = export(f'chassis_{colour}', tris, max(3000, int(60000 * frac)))
    if name: chassis_meshes.append((name, colour))
report['visual_triangles'] = tri_count

# chassis collision boxes shared by every variant, model coordinates (metres)
frame_mn = to_ros([[-71.6, -5.0, -71.5]])[0]; frame_mx = to_ros([[11.6, 115.9, 231.5]])[0]
spoiler = [p for p in idx if p['path'][1].startswith('Frame') and not re.search('MakerBeam|Makerbeam', '/'.join(p['path']))]
sp_mn = to_ros([np.min([p['min'] for p in spoiler], 0)])[0]; sp_mx = to_ros([np.max([p['max'] for p in spoiler], 0)])[0]
report['spoiler_box_m'] = [sp_mn.tolist(), sp_mx.tolist()]


# ---------------- text helpers -------------------------------------------------
def f(*vals): return ' '.join(f'{v:.6g}' for v in vals)
def inertia_xml_urdf(b, origin):
    r = b.about(origin)
    I = r.I
    return (f'<inertial><origin xyz="{f(*r.c)}" rpy="0 0 0"/><mass value="{r.m:.5g}"/>'
            f'<inertia ixx="{I[0,0]:.5g}" ixy="{I[0,1]:.5g}" ixz="{I[0,2]:.5g}" iyy="{I[1,1]:.5g}" iyz="{I[1,2]:.5g}" izz="{I[2,2]:.5g}"/></inertial>')
def inertia_xml_sdf(b, origin):
    r = b.about(origin)
    I = r.I
    return (f'<inertial><pose>{f(*r.c)} 0 0 0</pose><mass>{r.m:.5g}</mass><inertia>'
            f'<ixx>{I[0,0]:.5g}</ixx><ixy>{I[0,1]:.5g}</ixy><ixz>{I[0,2]:.5g}</ixz>'
            f'<iyy>{I[1,1]:.5g}</iyy><iyz>{I[1,2]:.5g}</iyz><izz>{I[2,2]:.5g}</izz></inertia></inertial>')


URDF_PKG = 'package://luemmelbot_sim/meshes'
def urdf_visuals(meshes):
    return ''.join(f'<visual><geometry><mesh filename="{URDF_PKG}/{n}.stl"/></geometry><material name="{c}"/></visual>' for n, c in meshes)


def urdf_link(side, corner, link, extra=''):
    b = bodies[(side, link)]
    o = link_origin(side, link)
    return f'<link name="{corner}_{side}_{link}">{inertia_xml_urdf(b, o)}{urdf_visuals(mesh_of[(side, link)])}{extra}</link>'


def write_urdf(name, chassis_b, meshes, boxes, lidar_xyz):
    """Exact parallelogram with mimic joints, for RViz and ROS."""
    u = ['<?xml version="1.0"?>', f'<!-- Generated by tools/build_model.py, LiDAR: {name}. Exact suspension kinematics, for RViz and ROS. Gazebo uses models/*.sdf. -->', '<robot name="luemmelbot_sim">']
    for k, c in PALETTE.items():
        u.append(f'<material name="{k}"><color rgba="{f(*c)} 1"/></material>')
    col = ''.join(f'<collision name="{n}"><origin xyz="{f(*((mn+mx)/2))}"/><geometry><box size="{f(*(mx-mn))}"/></geometry></collision>' for n, mn, mx in boxes)
    u.append(f'<link name="base_link">{inertia_xml_urdf(chassis_b, (0,0,0))}{urdf_visuals(meshes)}{col}</link>')
    for corner, cx in CORNER_X.items():
        for side in ('left', 'right'):
            s = mirror_u(side); ax = f'{-s:g} 0 0'; n = f'{corner}_{side}'
            lim = f'<limit lower="{TH_BUMP:.5f}" upper="{TH_DROOP:.5f}" effort="100" velocity="20"/>'
            limm = f'<limit lower="{-TH_DROOP:.5f}" upper="{-TH_BUMP:.5f}" effort="100" velocity="20"/>'
            for l in ('lower_arm', 'upper_arm', 'upright'):
                u.append(urdf_link(side, corner, l))
            whl_col = (f'<collision name="tyre"><origin rpy="{math.pi/2:.6f} 0 0"/><geometry><cylinder radius="{WHEEL_R_MM/1000}" length="{WHEEL_W_MM/1000}"/></geometry></collision>')
            u.append(urdf_link(side, corner, 'wheel', whl_col))
            u.append(f'<joint name="{n}_suspension" type="revolute"><parent link="base_link"/><child link="{n}_lower_arm"/>'
                     f'<origin xyz="{cx} {s*PIVOT_L[0]/1000:.5f} {PIVOT_L[1]/1000:.5f}"/><axis xyz="{ax}"/>{lim}'
                     f'<dynamics damping="{C_WHEEL*(ARM_MM/1000)**2:.5f}"/></joint>')
            u.append(f'<joint name="{n}_upper_arm_joint" type="revolute"><parent link="base_link"/><child link="{n}_upper_arm"/>'
                     f'<origin xyz="{cx} {s*PIVOT_U[0]/1000:.5f} {PIVOT_U[1]/1000:.5f}"/><axis xyz="{ax}"/>{lim}<mimic joint="{n}_suspension" multiplier="1" offset="0"/></joint>')
            u.append(f'<joint name="{n}_upright_joint" type="revolute"><parent link="{n}_lower_arm"/><child link="{n}_upright"/>'
                     f'<origin xyz="0 {s*ARM_MM/1000:.5f} 0"/><axis xyz="{ax}"/>{limm}<mimic joint="{n}_suspension" multiplier="-1" offset="0"/></joint>')
            wy = WHEEL_U - INNER_L[0] - ARM_MM
            u.append(f'<joint name="{n}_wheel_joint" type="continuous"><parent link="{n}_upright"/><child link="{n}_wheel"/>'
                     f'<origin xyz="0 {s*wy/1000:.5f} {-INNER_L[1]/1000:.5f}"/><axis xyz="0 1 0"/><limit effort="{WHEEL_EFFORT_NM}" velocity="{WHEEL_MAX_RAD_S}"/>'
                     f'<dynamics damping="{WHEEL_BEARING_DAMPING}"/></joint>')
            for w in 'ab':
                dx = SHOCK_Z_OFFSET_MM[w] / 1000
                d = np.array([EYE_L[0] - EYE_U[0], EYE_L[1] - EYE_U[1]]); dl = np.linalg.norm(d)
                u.append(urdf_link(side, corner, f'shock_{w}_body'))
                u.append(urdf_link(side, corner, f'shock_{w}_rod'))
                u.append(f'<joint name="{n}_shock_{w}_tilt" type="revolute"><parent link="base_link"/><child link="{n}_shock_{w}_body"/>'
                         f'<origin xyz="{cx+dx:.5f} {s*PIVOT_U[0]/1000:.5f} {PIVOT_U[1]/1000:.5f}"/><axis xyz="{ax}"/>'
                         f'<limit lower="-1.5" upper="1.5" effort="100" velocity="20"/><mimic joint="{n}_suspension" multiplier="{PHI_RATIO:.5f}" offset="{PHI_OFFSET:.5f}"/></joint>')
                u.append(f'<joint name="{n}_shock_{w}_slide" type="prismatic"><parent link="{n}_shock_{w}_body"/><child link="{n}_shock_{w}_rod"/>'
                         f'<origin xyz="0 {s*d[0]/1000:.5f} {d[1]/1000:.5f}"/><axis xyz="0 {s*d[0]/dl:.5f} {d[1]/dl:.5f}"/>'
                         f'<limit lower="-0.05" upper="0.05" effort="100" velocity="5"/><mimic joint="{n}_suspension" multiplier="{ROD_RATIO_MM/1000:.6f}" offset="{ROD_OFFSET_MM/1000:.6f}"/></joint>')
    for fr, xyz in (('lidar_link', lidar_xyz), ('imu_link', IMU_POS)):
        u.append(f'<link name="{fr}"/><joint name="{fr}_joint" type="fixed"><parent link="base_link"/><child link="{fr}"/><origin xyz="{f(*xyz)}"/></joint>')
    for fr, xyz, yaw in CAMERAS:
        u.append(f'<link name="{fr}_link"/><joint name="{fr}_link_joint" type="fixed"><parent link="base_link"/><child link="{fr}_link"/><origin xyz="{f(*xyz)}" rpy="0 0 {yaw:.5f}"/></joint>')
    u.append('</robot>')
    open(f'{OUT}/urdf/luemmelbot_sim_{name}.urdf', 'w').write('\n'.join(u))


# ---------------- SDF: sliding joint per corner, for Gazebo with DART -----------
def mesh_visual(name, colour, pose='0 0 0 0 0 0', tag=''):
    c = PALETTE[colour]
    return (f'<visual name="{name}{tag}"><pose>{pose}</pose><geometry><mesh><uri>model://luemmelbot_sim/meshes/{name}.stl</uri></mesh></geometry>'
            f'<material><ambient>{f(*c)} 1</ambient><diffuse>{f(*c)} 1</diffuse><specular>0.15 0.15 0.15 1</specular></material></visual>')


def write_sdf(name, wheel_shape, chassis_b, meshes, boxes, lidar_xyz, cfg):
    if wheel_shape == 'sphere':
        wheel_geom = f'<geometry><sphere><radius>{WHEEL_R_MM/1000}</radius></sphere></geometry>'
    else:
        wheel_geom = (f'<pose>0 0 0 {math.pi/2:.6f} 0 0</pose><geometry><cylinder><radius>{WHEEL_R_MM/1000}</radius>'
                      f'<length>{WHEEL_W_MM/1000}</length></cylinder></geometry>')
    base_b = chassis_b
    base_vis = [mesh_visual(n, c) for n, c in meshes]
    upright_links = []
    phi_rest = phi(TH_REST)
    for corner, cx in CORNER_X.items():
        dxc = cx - CORNER_X['front']
        for side in ('left', 'right'):
            s = mirror_u(side); n = f'{corner}_{side}'
            sign = 1.0 if side == 'right' else -1.0
            tag = f'_{corner}'
            for arm, piv in (('lower_arm', PIVOT_L), ('upper_arm', PIVOT_U)):
                pose = f'{cx} {s*piv[0]/1000:.5f} {piv[1]/1000:.5f} {sign*TH_REST:.5f} 0 0'
                base_vis += [mesh_visual(m, c, pose, tag) for m, c in mesh_of[(side, arm)]]
                base_b = base_b + bodies[(side, arm)].scaled(.5).moved((dxc, 0, 0))
            for w in 'ab':
                dx = SHOCK_Z_OFFSET_MM[w] / 1000
                P = eye_p(TH_REST)
                pose_b = f'{cx+dx:.5f} {s*PIVOT_U[0]/1000:.5f} {PIVOT_U[1]/1000:.5f} {sign*phi_rest:.5f} 0 0'
                pose_r = f'{cx+dx:.5f} {s*P[0]/1000:.5f} {P[1]/1000:.5f} {sign*phi_rest:.5f} 0 0'
                base_vis += [mesh_visual(m, c, pose_b, f'{tag}_{w}') for m, c in mesh_of[(side, f'shock_{w}_body')]]
                base_vis += [mesh_visual(m, c, pose_r, f'{tag}_{w}') for m, c in mesh_of[(side, f'shock_{w}_rod')]]
                base_b = base_b + bodies[(side, f'shock_{w}_body')].moved((dxc, 0, 0))
                base_b = base_b + bodies[(side, f'shock_{w}_rod')].scaled(.5).moved((dxc, 0, 0))

            up_o = link_origin(side, 'upright') + np.array([dxc, -s * TY, 0])
            wh_o = link_origin(side, 'wheel') + np.array([dxc, -s * TY, 0])
            up_b = (bodies[(side, 'upright')] + bodies[(side, 'lower_arm')].scaled(.5) + bodies[(side, 'upper_arm')].scaled(.5)
                    + bodies[(side, 'shock_a_rod')].scaled(.5) + bodies[(side, 'shock_b_rod')].scaled(.5)).moved((dxc, -s * TY, 0))
            wh_b = bodies[(side, 'wheel')].moved((dxc, -s * TY, 0))
            vis_up = ''.join(mesh_visual(m, c) for m, c in mesh_of[(side, 'upright')])
            vis_wh = ''.join(mesh_visual(m, c) for m, c in mesh_of[(side, 'wheel')])
            upright_links.append(f"""
    <link name="{n}_upright"><pose>{f(*up_o)} 0 0 0</pose>{inertia_xml_sdf(up_b, up_o)}{vis_up}
      <collision name="skid"><pose>0 {s*11.78/1000:.5f} 0.00012 0 0 0</pose><geometry><box><size>0.074 0.0397 0.0167</size></box></geometry></collision>
      <collision name="lower_arm"><pose>0 {-s*0.015:.5f} 0.0023 0 0 0</pose><geometry><box><size>0.082 0.030 0.0166</size></box></geometry></collision></link>
    <joint name="{n}_suspension_slide" type="prismatic"><parent>base_link</parent><child>{n}_upright</child>
      <axis><xyz>0 0 1</xyz><limit><lower>{Q_DROOP/1000:.5f}</lower><upper>{Q_BUMP/1000:.5f}</upper><effort>1000</effort><velocity>5</velocity></limit>
        <dynamics><damping>{C_WHEEL:.4f}</damping><friction>0.05</friction><spring_reference>{Q_REF/1000:.5f}</spring_reference><spring_stiffness>{K_WHEEL*1000:.3f}</spring_stiffness></dynamics></axis></joint>
    <link name="{n}_wheel"><pose>{f(*wh_o)} 0 0 0</pose>{inertia_xml_sdf(wh_b, wh_o)}{vis_wh}
      <collision name="tyre">{wheel_geom}
        <surface><friction><ode><mu>{WHEEL_MU}</mu><mu2>{WHEEL_MU}</mu2></ode></friction></surface></collision></link>
    <joint name="{n}_wheel_joint" type="revolute"><parent>{n}_upright</parent><child>{n}_wheel</child>
      <axis><xyz>0 1 0</xyz><limit><effort>{WHEEL_EFFORT_NM}</effort><velocity>{WHEEL_MAX_RAD_S}</velocity></limit><dynamics><damping>{WHEEL_BEARING_DAMPING}</damping></dynamics></axis></joint>""")

    col_sdf = ''.join(f'<collision name="{n}"><pose>{f(*((mn+mx)/2))} 0 0 0</pose><geometry><box><size>{f(*(mx-mn))}</size></box></geometry></collision>' for n, mn, mx in boxes)
    vl, vh = (math.radians(a) for a in cfg['vfov_deg'])
    def noise(sd, bias): return f'<noise type="gaussian"><mean>0</mean><stddev>{sd}</stddev><bias_mean>{bias}</bias_mean></noise>'
    sensors = f"""
      <sensor name="lidar" type="gpu_lidar"><pose>{f(*lidar_xyz)} 0 0 0</pose><topic>lidar</topic><gz_frame_id>lidar_link</gz_frame_id>
        <update_rate>{cfg['hz']}</update_rate><always_on>true</always_on><visualize>false</visualize>
        <lidar><scan><horizontal><samples>{cfg['samples']}</samples><resolution>1</resolution><min_angle>{-math.pi:.6f}</min_angle><max_angle>{math.pi:.6f}</max_angle></horizontal>
          <vertical><samples>{cfg['channels']}</samples><resolution>1</resolution><min_angle>{vl:.6f}</min_angle><max_angle>{vh:.6f}</max_angle></vertical></scan>
          <range><min>{cfg['range_m'][0]}</min><max>{cfg['range_m'][1]}</max><resolution>0.01</resolution></range>
          <noise><type>gaussian</type><mean>0</mean><stddev>{cfg['noise_m']}</stddev></noise></lidar></sensor>
      <sensor name="imu" type="imu"><pose>{f(*IMU_POS)} 0 0 0</pose><topic>imu</topic><gz_frame_id>imu_link</gz_frame_id>
        <update_rate>{IMU['hz']}</update_rate><always_on>true</always_on>
        <imu><angular_velocity>{''.join(f'<{a}>' + noise(IMU['gyro_noise'], IMU['gyro_bias']) + f'</{a}>' for a in 'xyz')}</angular_velocity>
          <linear_acceleration>{''.join(f'<{a}>' + noise(IMU['accel_noise'], IMU['accel_bias']) + f'</{a}>' for a in 'xyz')}</linear_acceleration></imu></sensor>"""
    for cam, xyz, yaw in CAMERAS:
        sensors += f"""
      <sensor name="{cam}" type="wide_angle_camera"><pose>{f(*xyz)} 0 0 {yaw:.5f}</pose><topic>{cam}/image_raw</topic><gz_frame_id>{cam}_link</gz_frame_id>
        <update_rate>{CAMERA_HZ}</update_rate><always_on>true</always_on><visualize>false</visualize>
        <camera><horizontal_fov>{math.radians(CAMERA_FOV_DEG):.6f}</horizontal_fov><image><width>{CAMERA_RES[0]}</width><height>{CAMERA_RES[1]}</height><format>R8G8B8</format></image>
          <clip><near>0.05</near><far>30</far></clip><lens><type>equidistant</type><scale_to_hfov>true</scale_to_hfov><env_texture_size>512</env_texture_size></lens></camera></sensor>"""
    lefts = ''.join(f'<left_joint>{c}_left_wheel_joint</left_joint>' for c in CORNER_X)
    rights = ''.join(f'<right_joint>{c}_right_wheel_joint</right_joint>' for c in CORNER_X)
    # mid360s: ICP odometry owns odom -> base_link and takes the wheel odometry (wheel_odom -> base_link) as its motion guess.
    # a1: slam_toolbox / the EKF read the wheel odometry as odom -> base_link
    wheel_frame = 'wheel_odom' if name == 'mid360s' else 'odom'
    sdf = f"""<?xml version="1.0"?>
<!-- Generated by tools/build_model.py. LiDAR: {name}, wheel collision: {wheel_shape}. Mimic joints and closed loops do not run
     on Gazebo's DART engine, so each corner is a vertical sliding joint with the suspension's spring fitted at the rest pose.
     Arms and shocks are drawn at the rest pose and do not animate here. The spring reference below the droop stop is the preload. -->
<sdf version="1.9">
  <model name="luemmelbot_sim">
    <link name="base_link">{inertia_xml_sdf(base_b, (0,0,0))}{''.join(base_vis)}{col_sdf}{sensors}</link>{''.join(upright_links)}
    <plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">{lefts}{rights}
      <wheel_separation>{2*(WHEEL_U/1000 - TY):.4f}</wheel_separation><wheel_radius>{WHEEL_R_MM/1000}</wheel_radius>
      <odom_publish_frequency>30</odom_publish_frequency><topic>cmd_vel</topic><odom_topic>odom</odom_topic><tf_topic>/wheel_tf</tf_topic>
      <frame_id>{wheel_frame}</frame_id><child_frame_id>base_link</child_frame_id></plugin>
    <plugin filename="gz-sim-joint-state-publisher-system" name="gz::sim::systems::JointStatePublisher"><topic>joint_states_raw</topic></plugin>
    <plugin filename="gz-sim-odometry-publisher-system" name="gz::sim::systems::OdometryPublisher"><odom_frame>ground_truth_origin</odom_frame><robot_base_frame>base_link</robot_base_frame>
      <odom_publish_frequency>50</odom_publish_frequency><odom_topic>ground_truth</odom_topic><tf_topic>ground_truth_tf</tf_topic><dimensions>3</dimensions></plugin>
  </model>
</sdf>
"""
    open(f'{OUT}/models/{name}_{wheel_shape}.sdf', 'w').write(sdf)
    return base_b


report['variants'] = {}
for name, cfg in LIDARS.items():
    g = GEOM[name]
    meshes = chassis_meshes + [(export(f'lidar_{name}_black', g['body'], 10**6), 'black'),
                               (export(f'lidar_{name}_mount_silver', g['mount'], 10**6), 'silver')]
    boxes = [('frame', frame_mn, frame_mx), ('spoiler', sp_mn, sp_mx), ('lidar', g['box'][0], g['box'][1])]
    body = chassis_no_lidar + g['mass']
    write_urdf(name, body, meshes, boxes, g['xyz'])
    for wheel_shape in ('sphere', 'cylinder'):
        b = write_sdf(name, wheel_shape, body, meshes, boxes, g['xyz'], cfg)
    total = b.m + 6 * m_unsprung
    # a lighter sensor unloads the straight-line spring, so the robot rests a little higher
    report['variants'][name] = dict(total_kg=total, lidar_z_m=g['xyz'][2], rest_base_z_m=(WHEEL_R_MM - (Q_REST - (W_SPRING - (total - 6 * m_unsprung) / 6 * G) / K_WHEEL)) / 1000,
                                    lidar=cfg)
shutil.copy(f'{OUT}/models/{REFERENCE_LIDAR}_cylinder.sdf', f'{OUT}/model.sdf')
open(f'{OUT}/model.config', 'w').write("""<?xml version="1.0"?>
<model><name>luemmelbot_sim</name><version>0.3</version><sdf version="1.9">model.sdf</sdf>
<description>Six-wheel double wishbone rover generated from CAD.</description></model>
""")
open(f'{OUT}/world.sdf', 'w').write("""<?xml version="1.0"?>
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
      <visual name="v"><geometry><plane><normal>0 0 1</normal><size>50 50</size></plane></geometry><material><ambient>0.6 0.6 0.6 1</ambient><diffuse>0.6 0.6 0.6 1</diffuse></material></visual>
    </link></model>
  </world>
</sdf>
""")
report.update(spawn_z_m=(WHEEL_R_MM + 30) / 1000, imu_pos_m=IMU_POS.tolist(), arm_mm=ARM_MM, rest_base_z_m=(WHEEL_R_MM - Q_REST) / 1000,
              wheel_outer_y_rest_m=(WHEEL_U + WHEEL_W_MM / 2) / 1000 - TY, wheel_radius_m=WHEEL_R_MM / 1000, wheel_width_m=WHEEL_W_MM / 1000,
              robot_length_m=(2 * CORNER_X['front'] * 1000 + 2 * WHEEL_R_MM) / 1000, robot_width_level_m=0.2958)
json.dump(report, open('build/report.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in report.items() if k not in ('corner_mass_kg',)}, indent=1))
