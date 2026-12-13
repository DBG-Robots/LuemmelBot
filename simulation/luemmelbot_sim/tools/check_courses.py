"""Put the robot in every RMRC course in MuJoCo: does it fit, settle, and how far does a straight drive get?

The physics numbers come from models/<lidar>_cylinder.sdf, the courses from the same generator the launch file uses.
Fit and stability are pass/fail. Straight-drive progress is information, as most lanes need steering or skill.
"""
import importlib.util, json, math, sys, xml.etree.ElementTree as ET
import numpy as np, mujoco

spec = importlib.util.spec_from_file_location('rmrc', 'luemmelbot_sim/scripts/rmrc_courses.py')
rmrc = importlib.util.module_from_spec(spec); spec.loader.exec_module(rmrc)
rep = json.load(open('build/report.json'))
nums = lambda t: [float(x) for x in t.split()]
fails = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))
    if not ok: fails.append(name)


model = ET.parse('luemmelbot_sim/models/mid360s_cylinder.sdf').getroot().find('model')
links = {l.get('name'): l for l in model.findall('link')}
joints = {j.get('name'): j for j in model.findall('joint')}
names = [f'{c}_{s}' for c in ('front', 'middle', 'rear') for s in ('left', 'right')]
ROBOT_GEOM = 'contype="1" conaffinity="0"'
ENV_GEOM = 'contype="0" conaffinity="1"'


def inertial(l):
    i = l.find('inertial'); ii = i.find('inertia')
    g = lambda k: float(ii.find(k).text)
    c = nums(i.find('pose').text)[:3]
    return f'<inertial pos="{c[0]} {c[1]} {c[2]}" mass="{float(i.find("mass").text)}" fullinertia="{g("ixx")} {g("iyy")} {g("izz")} {g("ixy")} {g("ixz")} {g("iyz")}"/>'


def robot_xml():
    boxes = ''
    for c in links['base_link'].findall('collision'):
        p = nums(c.find('pose').text); sz = nums(c.find('geometry/box/size').text)
        boxes += f'<geom type="box" {ROBOT_GEOM} pos="{p[0]} {p[1]} {p[2]}" size="{sz[0]/2} {sz[1]/2} {sz[2]/2}"/>'
    body, acts = '', ''
    for n in names:
        up, wh = links[f'{n}_upright'], links[f'{n}_wheel']
        susp, wj = joints[f'{n}_suspension_slide'], joints[f'{n}_wheel_joint']
        upos, wpos = nums(up.find('pose').text)[:3], nums(wh.find('pose').text)[:3]
        d = susp.find('axis/dynamics'); lim = susp.find('axis/limit')
        tyre = wh.find('collision')
        r, wid = float(tyre.find('geometry/cylinder/radius').text), float(tyre.find('geometry/cylinder/length').text)
        mu = float(tyre.find('surface/friction/ode/mu').text)
        boxes_up = ''
        for col in up.findall('collision'):
            sp, ss = nums(col.find('pose').text), nums(col.find('geometry/box/size').text)
            boxes_up += f'<geom type="box" {ROBOT_GEOM} pos="{sp[0]} {sp[1]} {sp[2]}" size="{ss[0]/2} {ss[1]/2} {ss[2]/2}"/>'
        body += f'''<body name="{n}_upright" pos="{upos[0]} {upos[1]} {upos[2]}">{inertial(up)}
          <joint name="{n}_suspension" type="slide" axis="0 0 1" limited="true" range="{lim.find("lower").text} {lim.find("upper").text}" stiffness="{d.find("spring_stiffness").text}" springref="{d.find("spring_reference").text}" damping="{d.find("damping").text}" frictionloss="{d.find("friction").text}"/>
          {boxes_up}
          <body name="{n}_wheel" pos="{wpos[0]-upos[0]} {wpos[1]-upos[1]} {wpos[2]-upos[2]}">{inertial(wh)}
            <joint name="{n}_wheel_joint" type="hinge" axis="0 1 0" damping="{wj.find("axis/dynamics/damping").text}"/>
            <geom name="{n}_tyre" type="cylinder" {ROBOT_GEOM} euler="90 0 0" size="{r} {wid/2}" friction="{mu} 0.01 0.001"/>
          </body></body>'''
        lim_e = wj.find('axis/limit/effort').text
        acts += f'<velocity name="{n}_drive" joint="{n}_wheel_joint" kv="5" forcerange="-{lim_e} {lim_e}"/>'
    return boxes + body, acts


ROBOT_BODY, ACTS = robot_xml()


def xy(R):
    return ' '.join(f'{R[i][0]:.6f}' for i in range(3)) + ' ' + ' '.join(f'{R[i][1]:.6f}' for i in range(3))


def build(course):
    env = ''
    for it in course.items:
        if not it['collide']:
            continue
        p = ' '.join(f'{v:.6f}' for v in it['pos'])
        if it['kind'] == 'cyl':
            env += f'<geom type="cylinder" {ENV_GEOM} pos="{p}" size="{it["radius"]} {it["length"]/2}" friction="0.8 0.01 0.001"/>'
        elif it['kind'] == 'box':
            s = it['size']
            env += f'<geom type="box" {ENV_GEOM} pos="{p}" xyaxes="{xy(it["R"])}" size="{s[0]/2:.6f} {s[1]/2:.6f} {s[2]/2:.6f}" friction="0.8 0.01 0.001"/>'
        else:
            env += (f'<body pos="{p}" xyaxes="{xy(it["R"])}"><joint type="hinge" axis="0 0 1" damping="0.0005"/>'
                    f'<geom type="cylinder" {ENV_GEOM} size="{it["radius"]} {it["length"]/2}" mass="{it["mass"]}" friction="{it["mu"]} 0.01 0.001"/></body>')
    sp = course.spawn
    return f'''<mujoco><option timestep="0.001" integrator="implicitfast" gravity="0 0 -9.81"/>
    <worldbody><geom type="plane" {ENV_GEOM} size="10 10 .1" friction="0.8 0.01 0.001"/>{env}
    <body name="base_link" pos="{sp['x']} {sp['y']} {sp['z']}"><freejoint name="root"/>{inertial(links['base_link'])}{ROBOT_BODY}</body>
    </worldbody><actuator>{ACTS}</actuator></mujoco>'''


def quat(sp):
    cr, sr = math.cos(sp['roll'] / 2), math.sin(sp['roll'] / 2)
    cp, spt = math.cos(sp['pitch'] / 2), math.sin(sp['pitch'] / 2)
    cy, sy = math.cos(sp['yaw'] / 2), math.sin(sp['yaw'] / 2)
    return (cr * cp * cy + sr * spt * sy, sr * cp * cy - cr * spt * sy, cr * spt * cy + sr * cp * sy, cr * cp * sy - sr * spt * cy)


def angles(q):
    roll = math.atan2(2 * (q[0] * q[1] + q[2] * q[3]), 1 - 2 * (q[1]**2 + q[2]**2))
    pitch = math.asin(np.clip(2 * (q[0] * q[2] - q[3] * q[1]), -1, 1))
    return math.degrees(roll), math.degrees(pitch)


# ---------- the 30 cm rule ----------
width_level, width_rest = rep['robot_width_level_m'], 2 * rep['wheel_outer_y_rest_m']
check('Robot fits a 300 mm lane with arms level, its widest pose', width_level <= rmrc.DIM['lane_width'], f'{width_level*1000:.1f} mm wide, hubs included')
print(f'     collision width at rest {width_rest*1000:.1f} mm; widest real clearance {(.3-width_level)/2*1000:.1f} mm each side')

results = []
RUNS = [(c, s, None) for c, (ss, _) in rmrc.COURSES.items() for s in ss]
RUNS += [('elevated_ramps', 'horizontal', 7), ('labyrinth', 'flat', 3)]
for cname, setting, seed in RUNS:
    course = rmrc.generate(cname, setting, seed)
    m = mujoco.MjModel.from_xml_string(build(course))
    d = mujoco.MjData(m)
    base = m.body('base_link').id
    # pipes come first in the state vector, so address the robot's joint by name
    d.qpos[m.jnt_qposadr[m.joint('root').id] + 3:m.jnt_qposadr[m.joint('root').id] + 7] = quat(course.spawn)
    mujoco.mj_forward(m, d)
    start = d.xpos[base].copy()
    max_pen = 0.0
    for i in range(2500):
        mujoco.mj_step(m, d)
        if i < 5 and d.ncon:
            max_pen = max(max_pen, -float(d.contact.dist.min()))
    rest = d.xpos[base].copy()
    r0, p0 = angles(d.xquat[base])
    settled_move = np.linalg.norm(rest[:2] - start[:2])
    susp = [d.joint(f'{n}_suspension').qpos[0] for n in names]
    # drive straight ahead along the robot's own heading
    q = d.xquat[base]
    heading = np.array([1 - 2 * (q[2]**2 + q[3]**2), 2 * (q[1] * q[2] + q[0] * q[3])])
    heading /= np.linalg.norm(heading)
    d.ctrl[:] = 3.0
    best, tipped = 0.0, False
    for i in range(16000):
        mujoco.mj_step(m, d)
        if i % 100 == 0:
            best = max(best, float((d.xpos[base][:2] - rest[:2]) @ heading))
            r, p = angles(d.xquat[base])
            tipped = tipped or abs(r) > 60 or abs(p) > 75
    finite = bool(np.isfinite(d.qpos).all())
    results.append(dict(course=cname, setting=setting, seed=seed, spawn_penetration_mm=max_pen * 1000, settle_move_mm=settled_move * 1000, roll=r0, pitch=p0,
                        rest_z=float(rest[2]), susp_mm=[round(v * 1000, 1) for v in susp], straight_m=best, tipped=tipped, finite=finite))
    tag = f'{cname}/{setting}' + (f'/seed {seed}' if seed is not None else '')
    # a 30 cm start zone is shorter than the 386 mm robot, so on elevated ramps it may shift onto the first tiles
    ok = finite and max_pen < .015 and settled_move < (.06 if cname == 'elevated_ramps' else .03)
    check(f'{tag:34s} spawns clear and settles', ok, f'moved {settled_move*1000:.1f} mm, tilt {r0:+.1f}/{p0:+.1f} deg, penetration {max_pen*1000:.1f} mm')
    print(f'       straight drive reached {best:.2f} m' + (', then tipped over' if tipped else ''))
    sys.stdout.flush()
json.dump(results, open('build/course_results.json', 'w'), indent=1)

# ---------- what step can it climb from a standing start? ----------
saved = dict(rmrc.DIM)
print('     step climbing, driving straight at 8 rad/s (rule for stairs: 76-90 mm):')
climb = {}
for rise_mm in (40, 50, 56, 60, 70, 76, 85, 90):
    rmrc.DIM['stair_rise'] = rise_mm / 1000
    course = rmrc.generate('stairs')
    m = mujoco.MjModel.from_xml_string(build(course))
    d = mujoco.MjData(m)
    base = m.body('base_link').id
    for i in range(1500): mujoco.mj_step(m, d)
    x0 = d.xpos[base][0]
    d.ctrl[:] = 8.0
    top = 0.0
    for i in range(10000):
        mujoco.mj_step(m, d)
        top = max(top, float(d.xpos[base][2]))
    climb[rise_mm] = bool(top > d.xpos[base][2] * 0 + rise_mm / 1000 + .06)
    print(f'       {rise_mm} mm rise: base reached z = {top*1000:.0f} mm, {"climbed the first step" if climb[rise_mm] else "stopped at the first step"}')
rmrc.DIM.update(saved)
json.dump(climb, open('build/climb_results.json', 'w'))
a, b = rmrc.generate('elevated_ramps', '', 1), rmrc.generate('elevated_ramps', '', 2)
check('Elevated ramps: a new seed gives a different layout', [i['pos'] for i in a.items] != [i['pos'] for i in b.items])
c1 = rmrc.generate('elevated_ramps', '', 1)
check('Elevated ramps: the same seed repeats exactly', [i['pos'] for i in a.items] == [i['pos'] for i in c1.items])
tops = []
for seed in range(1, 6):
    for it in rmrc.generate('elevated_ramps', '', seed).items:
        if it['kind'] == 'box' and it['size'][0] == rmrc.DIM['tile'] and it['size'][1] == rmrc.DIM['tile']:
            n = it['R']
            tops.append(it['pos'][2] + it['size'][2] / 2 * n[2][2] - rmrc.DIM['pallet_height'])
check('Elevated ramps: tile heights stay in the 5-15 cm rule', min(tops) >= .05 - 1e-6 and max(tops) <= .15 + 1e-6, f'{min(tops)*1000:.0f} to {max(tops)*1000:.0f} mm')

# ---------- layouts match the rulebook rules ----------
ov = rmrc.DIM['bottleneck_factor'] * math.hypot(rep['robot_length_m'], rep['robot_width_level_m'])
ic = rmrc.generate('incline_center')
ends = sorted(i['pos'][0] for i in ic.items if i['kind'] == 'box' and i['colour'] == rmrc.OSB and abs(i['R'][0][0]) < .01 and abs(i['pos'][1]) < .31 and i['size'][0] > .25 and i['size'][0] < .31)
check('Center: bottleneck between the inner end walls is 120 % of the robot diagonal', abs(ends[-1] - ends[0] - ov) < .03, f'{(ends[-1]-ends[0])*1000:.0f} mm, rule {ov*1000:.0f} mm')
ramps = [i for i in rmrc.generate('ramps_crossover').items if i['kind'] == 'box' and i['colour'] == rmrc.OSB and i['size'][2] < .1 and i['size'][0] < .2]
check('Ramps: 15 cm tiles, two across the lane, eight along each straight', len(ramps) == 32, f'{len(ramps)} tiles')
al = rmrc.generate('align')
fields = [i for i in al.items if i['colour'] == rmrc.GREY and i['size'][1] > .9]
check('Align: wide end fields reach past the rails on one side', len(fields) == 2 and all(abs(i['pos'][1]) > .1 for i in fields))
hs = [len([i for i in rmrc.generate('hurdle_terrain', s).items if i['kind'] == 'tube']) for s in ('single', 'double')]
check('Hurdles: four single pipes, or a double stack up and two singles down', hs == [4, 4], str(hs))
kr = [i for i in rmrc.generate('k_rails').items if i['colour'] == rmrc.YELLOW]
check('K-rails: zigzag beams plus cross beams', len(kr) == 7, f'{len(kr)} beams')
lab = rmrc.generate('labyrinth')
check('Labyrinth: round obstacles and a sensor crate are present', sum(i['kind'] == 'cyl' for i in lab.items) == 3 and sum(i['colour'] == rmrc.WOOD for i in lab.items) == 1)
print('\nFAILED: ' + ', '.join(fails) if fails else '\nall course checks passed')
sys.exit(1 if fails else 0)
