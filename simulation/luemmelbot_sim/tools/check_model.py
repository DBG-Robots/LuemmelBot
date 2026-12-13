"""Check the generated package without Gazebo.

1. URDF kinematics: parallelogram and shock eyes must stay closed across the travel.
2. SDF physics: build a MuJoCo model from the numbers read out of model.sdf, then
   settle it, compare ride height with the analytic result, and drive it.
Exits non-zero if a check fails.
"""
import json, math, sys, xml.etree.ElementTree as ET
import numpy as np, mujoco, yourdfpy

rep = json.load(open('build/report.json'))
fails = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))
    if not ok: fails.append(name)


# ---------- URDF kinematics ----------
robot = yourdfpy.URDF.load('luemmelbot_sim/urdf/luemmelbot_sim_mid360s.urdf', load_meshes=False, build_scene_graph=True,
                           mesh_dir='luemmelbot_sim/meshes')
actuated = robot.actuated_joint_names
check('URDF: 6 suspension + 6 wheel actuated joints', len(actuated) == 12, f'{len(actuated)}')
droop, bump = math.radians(rep['droop_deg']), math.radians(rep['floor_contact_deg'])
worst_arm = worst_eye = worst_len = worst_tilt = 0.0
for th in np.linspace(bump, droop, 9):
    robot.update_cfg({j: (th if 'suspension' in j else 0.0) for j in actuated})
    for corner in ('front', 'middle', 'rear'):
        for side, s in (('left', 1), ('right', -1)):
            n = f'{corner}_{side}'
            T = lambda l: robot.get_transform(f'{n}_{l}', 'base_link')
            up, ua, la = T('upright'), T('upper_arm'), T('lower_arm')
            worst_tilt = max(worst_tilt, np.linalg.norm(up[:3, :3] - np.eye(3)))
            arm_end = (ua @ np.array([0, s * 0.060, 0, 1]))[:3]
            top = (up @ np.array([0, 0, 0.0585, 1]))[:3]
            worst_arm = max(worst_arm, np.linalg.norm(arm_end - top))
            for w, dx in (('a', .025), ('b', -.025)):
                rod = T(f'shock_{w}_rod')[:3, 3]
                eye = (la @ np.array([dx, s * 0.021, 0.00003, 1]))[:3]
                worst_eye = max(worst_eye, np.linalg.norm(rod - eye))
check('URDF: upright stays vertical over the full travel', worst_tilt < 1e-6, f'{worst_tilt:.1e}')
check('URDF: upper arm meets upright over the full travel', worst_arm < 2e-4, f'{worst_arm*1000:.3f} mm')
check('URDF: shock lower eye stays on the arm (< 2 mm, visual only, linear mimic)', worst_eye < 2e-3, f'{worst_eye*1000:.3f} mm')
robot.update_cfg({j: (droop if 'suspension' in j else 0.0) for j in actuated})
wheel_z = robot.get_transform('front_left_wheel', 'base_link')[2, 3]
check('URDF: full droop lowers the wheel by the expected amount', abs(-wheel_z * 1000 - rep['wheel_droop_mm']) < .05, f'{-wheel_z*1000:.2f} mm')

# ---------- SDF -> MuJoCo ----------
model = ET.parse('luemmelbot_sim/models/mid360s_sphere.sdf').getroot().find('model')
nums = lambda t: [float(x) for x in t.split()]
links = {l.get('name'): l for l in model.findall('link')}


def inertial(l):
    i = l.find('inertial'); ii = i.find('inertia')
    g = lambda k: float(ii.find(k).text)
    c = nums(i.find('pose').text)[:3]
    return (f'<inertial pos="{c[0]} {c[1]} {c[2]}" mass="{float(i.find("mass").text)}" '
            f'fullinertia="{g("ixx")} {g("iyy")} {g("izz")} {g("ixy")} {g("ixz")} {g("iyz")}"/>')


mu = None
boxes = ''
for c in links['base_link'].findall('collision'):
    p = nums(c.find('pose').text); sz = nums(c.find('geometry/box/size').text)
    boxes += f'<geom type="box" contype="1" conaffinity="0" pos="{p[0]} {p[1]} {p[2]}" size="{sz[0]/2} {sz[1]/2} {sz[2]/2}" rgba=".3 .3 .3 1"/>'
body = ''
acts = ''
joints = {j.get('name'): j for j in model.findall('joint')}
names = [f'{c}_{s}' for c in ('front', 'middle', 'rear') for s in ('left', 'right')]
q_ref = {}
for n in names:
    up, wh = links[f'{n}_upright'], links[f'{n}_wheel']
    susp, wj = joints[f'{n}_suspension_slide'], joints[f'{n}_wheel_joint']
    upos, wpos = nums(up.find('pose').text)[:3], nums(wh.find('pose').text)[:3]
    d = susp.find('axis/dynamics'); lim = susp.find('axis/limit')
    k, ref, cc = float(d.find('spring_stiffness').text), float(d.find('spring_reference').text), float(d.find('damping').text)
    q_ref[n] = ref
    tyre = wh.find('collision')
    if tyre.find('geometry/sphere') is not None:
        wheel_geom = f'<geom type="sphere" contype="1" conaffinity="0" size="{tyre.find("geometry/sphere/radius").text}" FRICTION/>'
    else:
        r, wid = float(tyre.find('geometry/cylinder/radius').text), float(tyre.find('geometry/cylinder/length').text)
        wheel_geom = f'<geom type="cylinder" contype="1" conaffinity="0" euler="90 0 0" size="{r} {wid/2}" FRICTION/>'
    boxes_up = ''
    for col in up.findall('collision'):
        sp, ss = nums(col.find('pose').text), nums(col.find('geometry/box/size').text)
        boxes_up += f'<geom type="box" contype="1" conaffinity="0" pos="{sp[0]} {sp[1]} {sp[2]}" size="{ss[0]/2} {ss[1]/2} {ss[2]/2}"/>'
    mu = float(tyre.find('surface/friction/ode/mu').text)
    body += f'''<body name="{n}_upright" pos="{upos[0]} {upos[1]} {upos[2]}">{inertial(up)}
      <joint name="{n}_suspension" type="slide" axis="0 0 1" limited="true" range="{lim.find("lower").text} {lim.find("upper").text}" stiffness="{k}" springref="{ref}" damping="{cc}" frictionloss="{d.find("friction").text}"/>
      {boxes_up}
      <body name="{n}_wheel" pos="{wpos[0]-upos[0]} {wpos[1]-upos[1]} {wpos[2]-upos[2]}">{inertial(wh)}
        <joint name="{n}_wheel_joint" type="hinge" axis="0 1 0" damping="{wj.find("axis/dynamics/damping").text}"/>
        {wheel_geom.replace('FRICTION', f'friction="{mu} 0.01 0.001"')}
      </body></body>'''
    acts += f'<velocity name="{n}_drive" joint="{n}_wheel_joint" kv="5" forcerange="-{wj.find("axis/limit/effort").text} {wj.find("axis/limit/effort").text}"/>'
z0 = rep['spawn_z_m']
def mjcf(ground, assets='', extra=''):
    return f'''<mujoco><option timestep="0.001" integrator="implicitfast" gravity="0 0 -9.81"/>{assets}
<worldbody>{ground}{extra}
<body name="base_link" pos="0 0 {z0}"><freejoint/>{inertial(links['base_link'])}{boxes}{body}</body>
</worldbody><actuator>{acts}</actuator></mujoco>'''


xml = mjcf(f'<geom type="plane" contype="0" conaffinity="1" size="20 20 .1" friction="{mu} 0.01 0.001"/>')
open('build/test_model.xml', 'w').write(xml)
m = mujoco.MjModel.from_xml_string(xml)
d = mujoco.MjData(m)
total = sum(m.body_mass)
check('SDF: total mass matches the mass budget', abs(total - rep['total_kg']) < 1e-3, f'{total:.3f} kg')

base = m.body('base_link').id
floor_offset = next(float(nums(c.find('pose').text)[2]) - float(nums(c.find('geometry/box/size').text)[2]) / 2
                    for c in links['base_link'].findall('collision') if c.get('name') == 'frame')
heights = []
for i in range(6000):
    mujoco.mj_step(m, d)
    heights.append(d.xpos[base][2])
heights = np.array(heights)
clear = (heights[-1] + floor_offset) * 1000
susp = {n: d.joint(f'{n}_suspension').qpos[0] * 1000 for n in names}
print(f'     settled: clearance {clear:.1f} mm, CAD pose 18.0 mm, target {rep["clearance_rest_mm"]:.1f} mm; suspension mm {np.round(list(susp.values()), 2)}')
check('Physics: ride height is within 2 mm of the analytic rest', abs(clear - rep['clearance_rest_mm']) < 2, f'{clear:.1f} vs {rep["clearance_rest_mm"]:.1f}')
pitch = math.asin(2 * (d.xquat[base][0] * d.xquat[base][2] - d.xquat[base][3] * d.xquat[base][1]))
frame_ends = {'front': .1515, 'rear': -.1515}
ends = {k: clear - math.tan(pitch) * x * 1000 for k, x in frame_ends.items()}
print(f'     frame clearance at front {ends["front"]:.1f} mm, at rear {ends["rear"]:.1f} mm, pitch {math.degrees(pitch):.2f} deg (+ is nose down)')
json.dump(dict(clearance_mid_mm=clear, clearance_ends_mm=ends, pitch_deg=math.degrees(pitch), suspension_mm=susp), open('build/sim_result.json', 'w'), indent=1)
check('Physics: settles (< 0.05 mm movement over the last second)', np.ptp(heights[-1000:]) * 1000 < .05, f'{np.ptp(heights[-1000:])*1000:.4f} mm')
check('Physics: no wheel on a stop at rest', all(rep['sdf_ref_m'] * 1000 < v and -rep['wheel_droop_mm'] + .5 < v < rep['wheel_bump_mm'] - .5 for v in susp.values()))

# step response from a 30 mm drop
mujoco.mj_resetData(m, d)
d.qpos[2] = z0 + 0.03
peak = 0
for i in range(3000):
    mujoco.mj_step(m, d)
    peak = max(peak, max(d.joint(f'{n}_suspension').qpos[0] for n in names))
check('Physics: 30 mm drop stays stable', np.isfinite(d.qpos).all() and abs((d.xpos[base][2] + floor_offset) * 1000 - rep['clearance_rest_mm']) < 3,
      f'peak suspension {peak*1000:.1f} mm')

# drive straight, then spin
mujoco.mj_resetData(m, d)
for i in range(2000): mujoco.mj_step(m, d)
p0 = d.xpos[base].copy()
d.ctrl[:] = 5.0
for i in range(3000): mujoco.mj_step(m, d)
dist, lat = d.xpos[base][0] - p0[0], d.xpos[base][1] - p0[1]
check('Drive: +wheel speed moves the robot forward (+x) in a straight line', dist > .3 and abs(lat) < .02, f'{dist:.2f} m forward, {lat*1000:.1f} mm sideways, expected ~{5*0.056*3:.2f} m')
for i, n in enumerate(names):
    d.ctrl[i] = 5.0 if 'right' in n else -5.0
for i in range(3000): mujoco.mj_step(m, d)
check('Drive: skid steer turns left when right wheels run forward', d.qvel[5] > .2, f'yaw rate {d.qvel[5]:.2f} rad/s')

# ---------- LiDAR view: how much of each channel does the robot block? ----------
lidar = model.find("link[@name='base_link']/sensor[@name='lidar']")
origin = np.array(nums(lidar.find('pose').text)[:3])
scan = lidar.find('lidar/scan')
n_h = int(scan.find('horizontal/samples').text)
n_v = int(scan.find('vertical/samples').text)
v_lo, v_hi = float(scan.find('vertical/min_angle').text), float(scan.find('vertical/max_angle').text)
r_min = float(lidar.find('lidar/range/min').text)
az = np.linspace(-math.pi, math.pi, n_h, endpoint=False)
el = np.linspace(v_lo, v_hi, n_v)
AZ, EL = np.meshgrid(az, el)
dirs = np.stack([np.cos(EL) * np.cos(AZ), np.cos(EL) * np.sin(AZ), np.sin(EL)], -1)
blockers = []
for c in links['base_link'].findall('collision'):
    if c.get('name') == 'lidar': continue
    p, sz = np.array(nums(c.find('pose').text)[:3]), np.array(nums(c.find('geometry/box/size').text))
    blockers.append((p - sz / 2, p + sz / 2))
for n in names:
    w = np.array(nums(links[f'{n}_wheel'].find('pose').text)[:3]) + np.array([0, 0, susp[n] / 1000])
    blockers.append((w + [-.056, -.021, -.056], w + [.056, .021, .056]))
with np.errstate(divide='ignore', invalid='ignore'):
    hit = np.zeros(AZ.shape, bool)
    for mn, mx in blockers:
        t1, t2 = (mn - origin) / dirs, (mx - origin) / dirs
        tn, tf = np.minimum(t1, t2).max(-1), np.maximum(t1, t2).min(-1)
        hit |= (tn <= tf) & (tf > 0)
per = 100 * hit.mean(1)
print(f'     LiDAR blocked by the robot per channel, bottom to top: {np.round(per, 0).astype(int).tolist()} %, overall {100*hit.mean():.1f} %')
import trimesh
lidar_mesh = trimesh.load('luemmelbot_sim/meshes/lidar_mid360s_black.stl', force='mesh')
sdf_text = open('luemmelbot_sim/models/mid360s_sphere.sdf').read()
urdf_text = open('luemmelbot_sim/urdf/luemmelbot_sim_mid360s.urdf').read()
check('LiDAR: visual mesh surrounds the sensor origin and is used by both files',
      np.all(lidar_mesh.bounds[0] < origin) and np.all(origin < lidar_mesh.bounds[1]) and 'meshes/lidar_mid360s_black.stl' in sdf_text and 'meshes/lidar_mid360s_black.stl' in urdf_text,
      f'{np.round(lidar_mesh.bounds[0]*1000).tolist()} to {np.round(lidar_mesh.bounds[1]*1000).tolist()} mm')
check('LiDAR: optical centre is above the spoiler', origin[2] > max(np.array(nums(c.find('pose').text))[2] + float(nums(c.find('geometry/box/size').text)[2]) / 2
      for c in links['base_link'].findall('collision') if c.get('name') == 'spoiler'), f'{origin[2]*1000:.0f} mm')
check('LiDAR: channels from level upward see past the robot', per[el >= -1e-3].max() < 3, f'{per[el >= -1e-3].max():.1f} %')
check('LiDAR: at least 75 % of all rays are clear', hit.mean() < .25, f'{100*hit.mean():.1f} % blocked')
imu = np.array(nums(model.find("link[@name='base_link']/sensor[@name='imu']/pose").text)[:3])
board = imu[2] + .033
check('IMU: placed on the HAT, behind the middle axle', -.15 < imu[0] < 0 and abs(board - .0365) < .002, f'{np.round(imu*1000, 1).tolist()} mm')

# ---------- joint relay ----------
import importlib.util
spec = importlib.util.spec_from_file_location('relay', 'luemmelbot_sim/scripts/joint_state_relay.py')
relay = importlib.util.module_from_spec(spec); spec.loader.exec_module(relay)
nm, pos = relay.convert(['front_left_suspension_slide', 'front_left_wheel_joint'], [-rep['wheel_droop_mm'] / 1000, 1.5])
check('Relay: full-droop slide converts to the URDF droop angle, wheel unchanged',
      nm == ['front_left_suspension', 'front_left_wheel_joint'] and abs(math.degrees(pos[0]) - rep['droop_deg']) < .01 and pos[1] == 1.5, f'{math.degrees(pos[0]):.2f} deg')
# the other LiDAR: same chassis and spring, its own sensor, frames and mass
a1 = ET.parse('luemmelbot_sim/models/a1_cylinder.sdf').getroot().find('model')
a1_lidar = a1.find("link[@name='base_link']/sensor[@name='lidar']")
check('A1: single-plane scan, 12 m, level above the spoiler', int(a1_lidar.find('lidar/scan/vertical/samples').text) == 1 and float(a1_lidar.find('lidar/range/max').text) == 12
      and nums(a1_lidar.find('pose').text)[2] > rep['spoiler_box_m'][1][2], f"plane at {nums(a1_lidar.find('pose').text)[2]*1000:.0f} mm, spoiler top {rep['spoiler_box_m'][1][2]*1000:.0f} mm")
same = {k: joints[f'front_left_suspension_slide'].find(f'axis/dynamics/{k}').text for k in ('spring_stiffness', 'spring_reference', 'damping')}
a1_j = {j.get('name'): j for j in a1.findall('joint')}['front_left_suspension_slide']
check('A1: same spring as the Mid-360S model', all(a1_j.find(f'axis/dynamics/{k}').text == v for k, v in same.items()))
check('A1: lighter total mass recorded', rep['variants']['a1']['total_kg'] < rep['variants']['mid360s']['total_kg'],
      f"{rep['variants']['a1']['total_kg']:.3f} vs {rep['variants']['mid360s']['total_kg']:.3f} kg")
urdf_tree = ET.parse('luemmelbot_sim/urdf/luemmelbot_sim_mid360s.urdf').getroot()
urdf_links = {l.get('name') for l in urdf_tree.findall('link')}
check('URDF: sensor frames exist and base_link is the root', {'lidar_link', 'imu_link', 'base_link'} <= urdf_links
      and 'base_link' not in {j.find('child').get('link') for j in urdf_tree.findall('joint')})

# ---------- drive the demo circle over the real terrain ----------
ter = np.load('build/terrain.npz')
h, step, size = ter['h'], float(ter['step']), float(ter['size'])
hmin, hmax = h.min(), h.max()
span = hmax - hmin
# MuJoCo heightfields run row = y, column = x
data = (h.T - hmin) / span
rows = ' '.join(f'{v:.5f}' for v in data.ravel())
asset = f'<asset><hfield name="t" nrow="{h.shape[1]}" ncol="{h.shape[0]}" size="{size/2} {size/2} {span} 0.5" elevation="{rows}"/></asset>'
obst = ''
for (ox, oy, oz, ow, oh, yaw), kind in zip(ter['obstacles'], ter['kinds']):
    if kind == 'box':
        obst += f'<geom type="box" contype="0" conaffinity="1" pos="{ox} {oy} {oz+oh/2-.05}" euler="0 0 {math.degrees(yaw)}" size="{ow} {ow} {oh/2}"/>'
    else:
        obst += f'<geom type="cylinder" contype="0" conaffinity="1" pos="{ox} {oy} {oz+oh/2-.05}" size="{ow} {oh/2}"/>'
tm = mujoco.MjModel.from_xml_string(mjcf(f'<geom type="hfield" hfield="t" contype="0" conaffinity="1" pos="0 0 {hmin}" friction="{mu} 0.01 0.001"/>', asset, obst))
td = mujoco.MjData(tm)
tbase = tm.body('base_link').id
wheel_y = abs(nums(links['front_left_wheel'].find('pose').text)[1])
demo_spec = importlib.util.spec_from_file_location('demo', 'luemmelbot_sim/scripts/drive_demo.py')
demo = importlib.util.module_from_spec(demo_spec); demo_spec.loader.exec_module(demo)
sx, sy = ter['spawn']
td.qpos[:3] = sx, sy, z0
td.qpos[3:7] = math.cos(math.pi / 4), 0, 0, math.sin(math.pi / 4)
for i in range(3000): mujoco.mj_step(tm, td)
start = td.xpos[tbase][:2].copy()
cx, cy = start[0] - demo.RADIUS, start[1]    # facing +y, so the centre is RADIUS to the left
t_end, roll_max, pitch_max, stop_hits = 130.0, 0.0, 0.0, 0
qmin, qmax = 9.9, -9.9
path = []
droop_stop, bump_stop = -rep['wheel_droop_mm'] / 1000, rep['wheel_bump_mm'] / 1000
for i in range(int(t_end * 1000)):
    q = td.xquat[tbase]
    if i % 33 == 0:   # the controller runs at the 30 Hz of /ground_truth
        yaw = math.atan2(2 * (q[0] * q[3] + q[1] * q[2]), 1 - 2 * (q[2]**2 + q[3]**2))
        w_cmd = demo.circle_command(td.xpos[tbase][0], td.xpos[tbase][1], yaw, cx, cy)
        for j, n in enumerate(names):
            td.ctrl[j] = (demo.SPEED - w_cmd * wheel_y) / .056 if 'left' in n else (demo.SPEED + w_cmd * wheel_y) / .056
    mujoco.mj_step(tm, td)
    if i % 50 == 0:
        roll = math.atan2(2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[1]**2 + q[2]**2))
        pitch = math.asin(np.clip(2 * (q[0] * q[2] - q[3] * q[1]), -1, 1))
        roll_max, pitch_max = max(roll_max, abs(roll)), max(pitch_max, abs(pitch))
        qs = [td.joint(f'{n}_suspension').qpos[0] for n in names]
        qmin, qmax = min(qmin, min(qs)), max(qmax, max(qs))
        stop_hits += sum(v > bump_stop - .001 for v in qs)
        path.append(td.xpos[tbase][:2].copy())
path = np.array(path)
radii = np.hypot(path[:, 0] - cx, path[:, 1] - cy)
travelled = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
laps = abs(np.unwrap(np.arctan2(path[:, 1] - cy, path[:, 0] - cx))[-1] - math.atan2(path[0, 1] - cy, path[0, 0] - cx)) / (2 * math.pi)
print(f'     terrain drive: {travelled:.1f} m, {laps:.2f} laps, radius {radii.min():.2f}..{radii.max():.2f} m, roll max {math.degrees(roll_max):.1f} deg, pitch max {math.degrees(pitch_max):.1f} deg, '
      f'suspension {qmin*1000:.1f}..{qmax*1000:.1f} mm of {droop_stop*1000:.1f}..{bump_stop*1000:.1f} mm')
json.dump(dict(travelled_m=travelled, laps=laps, radius=[radii.min(), radii.max()], roll_max_deg=math.degrees(roll_max), pitch_max_deg=math.degrees(pitch_max), susp_min_mm=qmin*1000, susp_max_mm=qmax*1000,
               lidar_blocked_pct=float(100*hit.mean()), lidar_channel_blocked_pct=per.tolist()), open('build/terrain_result.json', 'w'), indent=1)
check('Terrain: stays upright and finite', np.isfinite(td.qpos).all() and roll_max < math.radians(35) and pitch_max < math.radians(35))
check('Terrain: completes a full loop', laps >= 1.0, f'{laps:.2f} laps')
check('Terrain: stays in the obstacle-free ring', radii.min() > 3.0 and radii.max() < 5.5, f'{radii.min():.2f}..{radii.max():.2f} m')
check('Terrain: never reaches the bump stop', stop_hits == 0, f'{stop_hits} samples')
check('Terrain: suspension moves over the bumps', qmax - qmin > .005, f'{(qmax-qmin)*1000:.1f} mm of travel used')

print('\nFAILED: ' + ', '.join(fails) if fails else '\nall checks passed')
sys.exit(1 if fails else 0)
