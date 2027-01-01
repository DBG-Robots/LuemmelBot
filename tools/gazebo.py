"""Builds the Gazebo and URDF models of both variants from the STEP assemblies.

    python3 tools/gazebo.py LuemmelBot-Wettbewerb.step LuemmelBot-W-Seminar.step out/

Output per variant: out/luemmelbot_<variant>/ with model.config, model.sdf, luemmelbot.urdf and meshes,
plus out/world_<variant>.sdf and out/bridge.yaml for ros_gz_bridge.

Geometry comes from the STEP files (ride height, arms level). Masses come from massen.json, sensor angles
from sensoren.json. Each wheel carrier is a vertical sliding joint with a spring, because mimic joints and
closed loops do not run on Gazebo's physics engine; arms and dampers are drawn at ride height.
"""
import json
import math
import re
import sys
from pathlib import Path

import fast_simplification
import numpy as np
import trimesh

from bilder import CFG, bbox, board_face, centre, direction, extra_parts, find, linkage, load

MASS = json.loads((Path(__file__).resolve().parent / 'massen.json').read_text())
SIM = CFG['gazebo']
PALETTE = dict(black=(.05, .05, .05), dark=(.2, .2, .2), grey=(.45, .45, .46), silver=(.7, .7, .72),
               red=(.72, .08, .08), green=(.08, .38, .16), blue=(.1, .14, .4), white=(.88, .88, .88))
CORNERS = [(c, s) for c in ('front', 'middle', 'rear') for s in ('left', 'right')]


class Mass:
    """Mass, centre of mass and inertia tensor about that centre, in kg and m."""
    def __init__(self, m=0.0, c=(0, 0, 0), i=None):
        self.m, self.c, self.i = m, np.asarray(c, float), np.zeros((3, 3)) if i is None else i

    @classmethod
    def box(cls, m, c, size):
        x, y, z = np.maximum(size, 1e-3) ** 2
        return cls(m, c, m / 12 * np.diag([y + z, x + z, x + y]))

    def __add__(self, o):
        m = self.m + o.m
        if m == 0:
            return Mass()
        c = (self.m * self.c + o.m * o.c) / m
        total = np.zeros((3, 3))
        for b in (self, o):
            d = b.c - c
            total += b.i + b.m * (d @ d * np.eye(3) - np.outer(d, d))
        return Mass(m, c, total)


def base_name(name):
    return re.sub(r'(_\d+)+$', '', name)


def grams(part):
    name = base_name(part[0])
    if name in MASS['teile']:
        return MASS['teile'][name]
    if re.search(SIM['lidar_gehaeuse'], name):
        return 0.0                                      # counted once, see lidar_g
    lo, hi = bbox([part])
    volume = min(abs(trimesh.Trimesh(part[1], part[2]).volume), np.prod(hi - lo)) / 1000
    if volume >= 0.5:                                   # lettering and the like is not worth a warning
        print(f'  no mass for "{name}", assuming {volume:.1f} g (1 g/cm3)')
    return float(volume)


def colour_name(rgb):
    return min(PALETTE, key=lambda k: sum((a - b) ** 2 for a, b in zip(PALETTE[k], rgb)))


def nums(*values):
    return ' '.join(f'{v:.6g}' for v in values)


class Variant:
    def __init__(self, key, step, out):
        self.key, self.name = key, 'luemmelbot_' + key.replace('-', '')
        self.dir = out / self.name
        (self.dir / 'meshes').mkdir(parents=True, exist_ok=True)
        self.parts = load(step)
        if key == 'w-seminar':
            self.parts += extra_parts(CFG['zusatzteile_wseminar'])

        tyres = find(self.parts, CFG['fahrwerk']['reifen'])
        if len(tyres) != 6:
            sys.exit(f'Expected 6 tyres, found {len(tyres)}.')
        centres = [centre([t]) for t in tyres]
        lo, hi = bbox([tyres[0]])
        self.radius, self.width = (hi[2] - lo[2]) / 2000, (hi[0] - lo[0]) / 1000
        self.mid = np.array([0.0, np.median([c[1] for c in centres]), np.median([c[2] for c in centres])])
        ys = sorted({round(c[1]) for c in centres})     # front is -y
        self.wheel_at = {}
        for c in centres:
            row = ('front', 'middle', 'rear')[min(range(3), key=lambda i: abs(ys[i] - c[1]))]
            self.wheel_at[(row, 'left' if c[0] > 0 else 'right')] = c
        self.inner, *_, state, droop = linkage(self.parts)
        phi_max = CFG['fahrwerk']['lenkerwinkel'][1]
        self.travel = (state(droop)[0][1] / 1000, state(phi_max)[0][1] / 1000)

    def ros(self, v):
        """STEP (mm, front -y, x left) to base_link (m, x front, y left, origin on the middle axle)."""
        v = np.asarray(v, float) - self.mid
        return np.stack([-v[..., 1], v[..., 0], v[..., 2]], -1) / 1000

    def split(self):
        """Sorts the parts into the body, six wheel carriers and six wheels."""
        groups = {'body': []}
        for corner in CORNERS:
            groups[corner, 'carrier'], groups[corner, 'wheel'] = [], []
        for part in self.parts:
            lo, hi = bbox([part])
            c = (lo + hi) / 2
            where = next((k for k, w in self.wheel_at.items()
                          if c[0] * w[0] > 0 and abs(c[0]) > self.inner + SIM['traeger_ab']
                          and abs(c[1] - w[1]) < 50 and hi[2] < w[2] + 75), None)
            if where is None:
                groups['body'].append(part)
                continue
            w = self.wheel_at[where]
            turns = re.search(SIM['dreht_mit'], part[0]) or (part[0].startswith('Body 1') and abs(c[0]) > abs(w[0]) - 17)
            groups[where, 'wheel' if turns else 'carrier'].append(part)
        return groups

    def mass_of(self, parts):
        total = Mass()
        for part in parts:
            lo, hi = bbox([part])
            size = np.abs(self.ros(hi) - self.ros(lo))
            total += Mass.box(grams(part) / 1000, self.ros((lo + hi) / 2), size)
        return total

    def meshes(self, label, parts, origin, faces):
        """One STL per colour, relative to the link origin."""
        by_colour = {}
        for _, v, f, rgb in parts:
            by_colour.setdefault(colour_name(rgb), []).append(trimesh.Trimesh(self.ros(v) - origin, f, process=False))
        total = sum(len(m.faces) for group in by_colour.values() for m in group)
        out = []
        for colour, group in sorted(by_colour.items()):
            mesh = trimesh.util.concatenate(group)
            mesh.merge_vertices()
            target = max(500, int(faces * len(mesh.faces) / total))
            if len(mesh.faces) > target:
                v, f = fast_simplification.simplify(mesh.vertices.astype(np.float32), mesh.faces,
                                                    target_reduction=1 - target / len(mesh.faces))
                mesh = trimesh.Trimesh(v, f, process=False)
            mesh.export(self.dir / 'meshes' / f'{label}_{colour}.stl')
            out.append((f'{label}_{colour}', colour))
        return out

    def sensors(self):
        """name -> (position, rpy) in base_link."""
        cfg, out = CFG['sensoren'], {}
        shells = find(self.parts, cfg['lidar']['teile'])
        window = centre([min(shells, key=lambda p: p[3].sum())])
        flipped = window[2] < centre(shells)[2]
        tilt = math.pi if flipped else 0.0
        out['lidar'] = (self.ros(window), (tilt, 0.0 if flipped else math.radians(cfg['lidar']['neigung']), 0.0))
        shield = find(self.parts, SIM['imu_teil'])
        out['imu'] = (self.ros(centre(shield)), (0.0, 0.0, 0.0))

        def pose(c, origin):
            return self.ros(origin), (0.0, math.radians(c['nach_unten']), math.radians(c['azimut']))

        c = cfg['frontkamera']
        out['cam1'] = pose(c, centre(find(self.parts, c['teil'])) + 5 * direction(c['azimut'], c['nach_unten']))
        c = cfg['armkamera']
        if any(re.search(c['teil'], p[0]) for p in self.parts):
            f = direction(c['azimut'], c['nach_unten'])
            lo, hi = bbox(find(self.parts, c['teil']))
            out['cam0'] = pose(c, (lo + hi) / 2 + f * (np.abs(f) @ (hi - lo) / 2 + 1))
        names = ('right', 'left', 'rear_right', 'rear_left')
        for name, c in zip(names, cfg['tof']):
            f = direction(c['azimut'], c['nach_unten'])
            out[f'tof_{name}'] = pose(c, board_face(find(self.parts, c['teil'])[0], f) + f)
        return out

    def collision_boxes(self, body):
        boxes = []
        for label, pattern in SIM['kollision'].items():
            hits = [p for p in body if re.search(pattern, p[0])]
            if label == 'aufbau':                      # everything that reaches above the frame, without the mast
                top = max(p[1][:, 2].max() for p in body if re.search(SIM['kollision']['rahmen'], p[0]))
                hits = [p for p in body if p[1][:, 2].max() > top + 10 and not re.search(SIM['kollision']['mast'], p[0])]
            if not hits:
                continue
            a, b = (self.ros(v) for v in bbox(hits))
            boxes.append((label, (a + b) / 2, np.abs(b - a)))
        return boxes

    def smooth_parts(self, wheel, origin):
        """Discs for the smooth parts in front of the tyre, as (label, centre, radius, length)."""
        discs = []
        for label, pattern in SIM['gleitteile'].items():
            hits = [p for p in wheel if re.search(pattern, p[0])]
            if hits:
                a, b = (self.ros(v) - origin for v in bbox(hits))
                size = np.abs(b - a)
                discs.append((label, (a + b) / 2, size[0] / 2, size[1]))
        return discs

    def wishbone_boxes(self):
        """The lower wishbones stay in the body, the underside is what touches obstacles."""
        boxes = []
        for part in find(self.parts, '^Querlenker unten'):
            a, b = (self.ros(v) for v in bbox([part]))
            boxes.append((f'lenker_{len(boxes)}', (a + b) / 2, np.abs(b - a)))
        return boxes

    def build(self):
        groups = self.split()
        body = self.mass_of(groups['body'])
        for _, g, c, size in MASS['ohne_step'][self.key]:
            body += Mass.box(g / 1000, self.ros(c), np.abs(self.ros(np.add(c, size)) - self.ros(c)))
        lidar = find(self.parts, SIM['lidar_gehaeuse'])
        lo, hi = bbox(lidar)
        body += Mass.box(SIM['lidar_g'] / 1000, self.ros((lo + hi) / 2), np.abs(self.ros(hi) - self.ros(lo)))

        links = {}
        for corner in CORNERS:
            label = '_'.join(corner)
            origin = self.ros(self.wheel_at[corner])
            wheel = self.mass_of(groups[corner, 'wheel'])
            r, w = self.radius, self.width
            side = wheel.m * (3 * r * r + w * w) / 12
            wheel = Mass(wheel.m, origin, np.diag([side, wheel.m * r * r / 2, side]))
            links[corner] = dict(origin=origin, smooth=self.smooth_parts(groups[corner, 'wheel'], origin), carrier=self.mass_of(groups[corner, 'carrier']), wheel=wheel,
                                 carrier_meshes=self.meshes(label + '_carrier', groups[corner, 'carrier'], origin, 4000),
                                 wheel_meshes=self.meshes(label + '_wheel', groups[corner, 'wheel'], origin, 8000))

        total = body.m + sum(l['carrier'].m + l['wheel'].m for l in links.values())
        unsprung = sum(l['carrier'].m + l['wheel'].m for l in links.values()) / 6
        sprung = body.m / 6
        k = sprung * (2 * math.pi * SIM['federung_hz']) ** 2
        self.spring = dict(k=k, reference=-sprung * 9.81 / k, damping=2 * SIM['daempfung'] * math.sqrt(k * sprung))
        body_meshes = self.meshes('body', groups['body'], np.zeros(3), 90000)
        boxes = self.collision_boxes(groups['body']) + self.wishbone_boxes()
        sensors = self.sensors()
        self.write_sdf(body, body_meshes, boxes, links, sensors)
        self.write_urdf(body, body_meshes, boxes, links, sensors)
        (self.dir / 'model.config').write_text(
            f'<?xml version="1.0"?>\n<model>\n  <name>LümmelBot {self.key}</name>\n  <version>1.0</version>\n'
            '  <sdf version="1.9">model.sdf</sdf>\n  <author><name>DBG-Robots</name></author>\n'
            '  <description>Six-wheel rescue robot, generated from the CAD assembly.</description>\n</model>\n')
        print(f'{self.name}: {total:.2f} kg ({body.m:.2f} body, {unsprung:.2f} per corner), '
              f'travel {self.travel[0] * 1000:.1f}/+{self.travel[1] * 1000:.1f} mm, spring {k:.0f} N/m, sensors {", ".join(sensors)}')

    # ---- SDF -----------------------------------------------------------------
    def inertial_sdf(self, mass, origin):
        i = mass.i
        return (f'<inertial><pose>{nums(*(mass.c - origin))} 0 0 0</pose><mass>{mass.m:.5g}</mass><inertia>'
                f'<ixx>{i[0, 0]:.5g}</ixx><ixy>{i[0, 1]:.5g}</ixy><ixz>{i[0, 2]:.5g}</ixz>'
                f'<iyy>{i[1, 1]:.5g}</iyy><iyz>{i[1, 2]:.5g}</iyz><izz>{i[2, 2]:.5g}</izz></inertia></inertial>')

    def visuals_sdf(self, meshes):
        out = []
        for mesh, colour in meshes:
            c = nums(*PALETTE[colour], 1)
            out.append(f'<visual name="{mesh}"><geometry><mesh><uri>model://{self.name}/meshes/{mesh}.stl</uri></mesh></geometry>'
                       f'<material><ambient>{c}</ambient><diffuse>{c}</diffuse></material></visual>')
        return '\n      '.join(out)

    def sensor_sdf(self, name, position, rpy):
        head = f'<pose>{nums(*position, *rpy)}</pose><gz_frame_id>{name}_link</gz_frame_id><always_on>true</always_on>'

        def scan(n, lo, hi):
            return f'<samples>{n}</samples><resolution>1</resolution><min_angle>{lo:.6g}</min_angle><max_angle>{hi:.6g}</max_angle>'

        def ray(h, v, near, far, noise):
            return (f'<lidar><scan><horizontal>{scan(*h)}</horizontal><vertical>{scan(*v)}</vertical></scan>'
                    f'<range><min>{near}</min><max>{far}</max><resolution>0.001</resolution></range>'
                    f'<noise><type>gaussian</type><mean>0</mean><stddev>{noise}</stddev></noise></lidar>')

        if name == 'lidar':
            c = SIM['lidar']
            lo, hi = (math.radians(a) for a in CFG['sensoren']['lidar']['vertikal'])
            return (f'<sensor name="lidar" type="gpu_lidar">{head}<topic>lidar</topic><update_rate>{c["hz"]}</update_rate>'
                    f'{ray((c["spalten"], -math.pi, math.pi), (c["zeilen"], lo, hi), c["min_m"], c["max_m"], c["rauschen_m"])}</sensor>')
        if name.startswith('tof'):
            c = CFG['sensoren']['tof_feld']
            h, v = math.radians(c['horizontal']) / 2, math.radians(c['vertikal']) / 2
            return (f'<sensor name="{name}" type="gpu_lidar">{head}<topic>tof/{name[4:]}</topic><update_rate>15</update_rate>'
                    f'{ray((8, -h, h), (8, -v, v), 0.02, c["max"] / 1000, 0.01)}</sensor>')
        if name == 'imu':
            def axes(tag, sigma, bias):
                n = f'<noise type="gaussian"><mean>0</mean><stddev>{sigma}</stddev><bias_mean>{bias}</bias_mean></noise>'
                return f'<{tag}><x>{n}</x><y>{n}</y><z>{n}</z></{tag}>'
            return (f'<sensor name="imu" type="imu">{head}<topic>imu</topic><update_rate>200</update_rate>'
                    f'<imu>{axes("angular_velocity", 0.002, 0.0001)}{axes("linear_acceleration", 0.02, 0.005)}</imu></sensor>')
        c = CFG['sensoren']['frontkamera' if name == 'cam1' else 'armkamera']
        w, h = c['seitenverhaeltnis']
        hfov = c['horizontal'] if 'horizontal' in c else c['diagonal'] * w / math.hypot(w, h)
        return (f'<sensor name="{name}" type="wide_angle_camera">{head}<topic>{name}/image_raw</topic><update_rate>15</update_rate>'
                f'<camera><horizontal_fov>{math.radians(hfov):.6g}</horizontal_fov>'
                f'<image><width>640</width><height>{640 * h // w}</height><format>R8G8B8</format></image>'
                '<clip><near>0.05</near><far>30</far></clip><lens><type>equidistant</type><scale_to_hfov>true</scale_to_hfov>'
                '<env_texture_size>512</env_texture_size></lens></camera></sensor>')

    def smooth_sdf(self, discs):
        mu = SIM['reibung_gleitteile']
        return ''.join(f'      <collision name="{label}"><pose>{nums(*c)} {math.pi / 2:.6f} 0 0</pose><geometry><cylinder><radius>{r:.4g}</radius><length>{w:.4g}</length></cylinder></geometry>\n'
                       f'        <surface><friction><ode><mu>{mu}</mu><mu2>{mu}</mu2></ode></friction></surface></collision>\n'
                       for label, c, r, w in discs)

    def write_sdf(self, body, meshes, boxes, links, sensors):
        x = ['<?xml version="1.0"?>', '<!-- Generated by tools/gazebo.py from the STEP assembly. -->',
             '<sdf version="1.9">', '  <model name="luemmelBot">', '    <link name="base_link">',
             '      ' + self.inertial_sdf(body, np.zeros(3))]
        for label, c, size in boxes:
            x.append(f'      <collision name="{label}"><pose>{nums(*c)} 0 0 0</pose><geometry><box><size>{nums(*size)}</size></box></geometry></collision>')
        x.append('      ' + self.visuals_sdf(meshes))
        x += ['      ' + self.sensor_sdf(n, *p) for n, p in sensors.items()]
        x.append('    </link>')
        s = self.spring
        for corner, l in links.items():
            n, o = '_'.join(corner), l['origin']
            x.append(f'    <link name="{n}_upright"><pose>{nums(*o)} 0 0 0</pose>{self.inertial_sdf(l["carrier"], o)}\n      {self.visuals_sdf(l["carrier_meshes"])}</link>')
            x.append(f'    <joint name="{n}_suspension_slide" type="prismatic"><parent>base_link</parent><child>{n}_upright</child>\n'
                     f'      <axis><xyz>0 0 1</xyz><limit><lower>{self.travel[0]:.5f}</lower><upper>{self.travel[1]:.5f}</upper><effort>1000</effort><velocity>5</velocity></limit>\n'
                     f'        <dynamics><damping>{s["damping"]:.4g}</damping><friction>0.05</friction><spring_reference>{s["reference"]:.5f}</spring_reference>'
                     f'<spring_stiffness>{s["k"]:.5g}</spring_stiffness></dynamics></axis></joint>')
            x.append(f'    <link name="{n}_wheel"><pose>{nums(*o)} 0 0 0</pose>{self.inertial_sdf(l["wheel"], o)}\n'
                     f'      <collision name="tyre"><pose>0 0 0 {math.pi / 2:.6f} 0 0</pose><geometry><cylinder><radius>{self.radius:.4g}</radius><length>{self.width:.4g}</length></cylinder></geometry>\n'
                     f'        <surface><friction><ode><mu>{SIM["reibung"]}</mu><mu2>{SIM["reibung"]}</mu2></ode></friction></surface></collision>\n'
                     f'{self.smooth_sdf(l["smooth"])}'
                     f'      {self.visuals_sdf(l["wheel_meshes"])}</link>')
            x.append(f'    <joint name="{n}_wheel_joint" type="revolute"><parent>{n}_upright</parent><child>{n}_wheel</child>\n'
                     f'      <axis><xyz>0 1 0</xyz><limit><effort>{SIM["rad_nm"]}</effort><velocity>{SIM["rad_rad_s"]}</velocity></limit><dynamics><damping>0.01</damping></dynamics></axis></joint>')
        joints = ''.join(f'<{side}_joint>{c}_{side}_wheel_joint</{side}_joint>' for side in ('left', 'right') for c in ('front', 'middle', 'rear'))
        track = abs(links['middle', 'left']['origin'][1] - links['middle', 'right']['origin'][1])
        x.append(f'    <plugin filename="gz-sim-diff-drive-system" name="gz::sim::systems::DiffDrive">{joints}\n'
                 f'      <wheel_separation>{track:.4g}</wheel_separation><wheel_radius>{self.radius:.4g}</wheel_radius>\n'
                 '      <odom_publish_frequency>30</odom_publish_frequency><topic>cmd_vel</topic><odom_topic>odom</odom_topic><tf_topic>/wheel_tf</tf_topic>\n'
                 '      <frame_id>wheel_odom</frame_id><child_frame_id>base_link</child_frame_id></plugin>')
        x.append('    <plugin filename="gz-sim-joint-state-publisher-system" name="gz::sim::systems::JointStatePublisher"><topic>joint_states_raw</topic></plugin>')
        x.append('    <plugin filename="gz-sim-odometry-publisher-system" name="gz::sim::systems::OdometryPublisher"><odom_frame>ground_truth_origin</odom_frame><robot_base_frame>base_link</robot_base_frame>\n'
                 '      <odom_publish_frequency>50</odom_publish_frequency><odom_topic>ground_truth</odom_topic><tf_topic>ground_truth_tf</tf_topic><dimensions>3</dimensions></plugin>')
        x += ['  </model>', '</sdf>', '']
        (self.dir / 'model.sdf').write_text('\n'.join(x))

    # ---- URDF, for robot_state_publisher and RViz ----------------------------
    def write_urdf(self, body, meshes, boxes, links, sensors):
        def inertial(m, origin):
            i = m.i
            return (f'<inertial><origin xyz="{nums(*(m.c - origin))}"/><mass value="{m.m:.5g}"/><inertia ixx="{i[0, 0]:.5g}" ixy="{i[0, 1]:.5g}" '
                    f'ixz="{i[0, 2]:.5g}" iyy="{i[1, 1]:.5g}" iyz="{i[1, 2]:.5g}" izz="{i[2, 2]:.5g}"/></inertial>')

        def visuals(ms):
            return ''.join(f'<visual><geometry><mesh filename="model://{self.name}/meshes/{m}.stl"/></geometry>'
                           f'<material name="{c}"/></visual>' for m, c in ms)

        x = ['<?xml version="1.0"?>', '<!-- Generated by tools/gazebo.py from the STEP assembly. -->', '<robot name="luemmelbot">']
        x += [f'<material name="{k}"><color rgba="{nums(*c, 1)}"/></material>' for k, c in PALETTE.items()]
        col = ''.join(f'<collision name="{n}"><origin xyz="{nums(*c)}"/><geometry><box size="{nums(*s)}"/></geometry></collision>' for n, c, s in boxes)
        x.append(f'<link name="base_link">{inertial(body, np.zeros(3))}{visuals(meshes)}{col}</link>')
        for name, (position, rpy) in sensors.items():
            x.append(f'<link name="{name}_link"/><joint name="{name}_joint" type="fixed"><parent link="base_link"/><child link="{name}_link"/>'
                     f'<origin xyz="{nums(*position)}" rpy="{nums(*rpy)}"/></joint>')
        for corner, l in links.items():
            n, o = '_'.join(corner), l['origin']
            x.append(f'<link name="{n}_upright">{inertial(l["carrier"], o)}{visuals(l["carrier_meshes"])}</link>')
            x.append(f'<joint name="{n}_suspension_slide" type="prismatic"><parent link="base_link"/><child link="{n}_upright"/><origin xyz="{nums(*o)}"/>'
                     f'<axis xyz="0 0 1"/><limit lower="{self.travel[0]:.5f}" upper="{self.travel[1]:.5f}" effort="1000" velocity="5"/></joint>')
            x.append(f'<link name="{n}_wheel">{inertial(l["wheel"], o)}{visuals(l["wheel_meshes"])}'
                     f'<collision><origin rpy="{math.pi / 2:.6f} 0 0"/><geometry><cylinder radius="{self.radius:.4g}" length="{self.width:.4g}"/></geometry></collision>'
                     + ''.join(f'<collision><origin xyz="{nums(*c)}" rpy="{math.pi / 2:.6f} 0 0"/><geometry><cylinder radius="{r:.4g}" length="{w:.4g}"/></geometry></collision>'
                               for _, c, r, w in l['smooth']) + '</link>')
            x.append(f'<joint name="{n}_wheel_joint" type="continuous"><parent link="{n}_upright"/><child link="{n}_wheel"/><axis xyz="0 1 0"/></joint>')
        x += ['</robot>', '']
        (self.dir / 'luemmelbot.urdf').write_text('\n'.join(x))


def bridge(out):
    topics = [('/clock', 'rosgraph_msgs/msg/Clock', 'gz.msgs.Clock'),
              ('/lidar/points', 'sensor_msgs/msg/PointCloud2', 'gz.msgs.PointCloudPacked'),
              ('/imu', 'sensor_msgs/msg/Imu', 'gz.msgs.IMU'), ('/odom', 'nav_msgs/msg/Odometry', 'gz.msgs.Odometry'),
              ('/ground_truth', 'nav_msgs/msg/Odometry', 'gz.msgs.Odometry'),
              ('/joint_states_raw', 'sensor_msgs/msg/JointState', 'gz.msgs.Model'),
              ('/cam0/image_raw', 'sensor_msgs/msg/Image', 'gz.msgs.Image'), ('/cam1/image_raw', 'sensor_msgs/msg/Image', 'gz.msgs.Image')]
    topics += [(f'/tof/{n}/points', 'sensor_msgs/msg/PointCloud2', 'gz.msgs.PointCloudPacked') for n in ('right', 'left', 'rear_right', 'rear_left')]
    lines = [f'- {{ros_topic_name: {t}, gz_topic_name: {t}, ros_type_name: {r}, gz_type_name: {g}, direction: GZ_TO_ROS}}' for t, r, g in topics]
    lines.append('- {ros_topic_name: /cmd_vel, gz_topic_name: /cmd_vel, ros_type_name: geometry_msgs/msg/Twist, gz_type_name: gz.msgs.Twist, direction: ROS_TO_GZ}')
    (out / 'bridge.yaml').write_text('\n'.join(lines) + '\n')


def world(out, model):
    """A flat test world with the robot in it, so the model can be started without any other package."""
    system = '<plugin filename="gz-sim-{}-system" name="gz::sim::systems::{}"/>'
    systems = ''.join('  ' + system.format(f, n) + '\n' for f, n in (
        ('physics', 'Physics'), ('user-commands', 'UserCommands'), ('scene-broadcaster', 'SceneBroadcaster'), ('imu', 'Imu')))
    plane = '<geometry><plane><normal>0 0 1</normal><size>20 20</size></plane></geometry>'
    (out / f'world_{model.split("_")[1]}.sdf').write_text(
        '<?xml version="1.0"?>\n<sdf version="1.9">\n <world name="luemmelbot_world">\n' + systems +
        '  <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>\n'
        '  <scene><ambient>0.6 0.6 0.6 1</ambient></scene>\n'
        '  <light name="sun" type="directional"><direction>-0.4 0.2 -0.9</direction><diffuse>0.8 0.8 0.8 1</diffuse></light>\n'
        f'  <model name="ground"><static>true</static><link name="link"><collision name="c">{plane}</collision>\n'
        f'   <visual name="v">{plane}<material><ambient>0.55 0.5 0.4 1</ambient><diffuse>0.55 0.5 0.4 1</diffuse></material></visual></link></model>\n'
        f'  <include><uri>model://{model}</uri><pose>0 0 0.06 0 0 0</pose></include>\n </world>\n</sdf>\n')


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    for key, step in (('wettbewerb', sys.argv[1]), ('w-seminar', sys.argv[2])):
        variant = Variant(key, step, out)
        variant.build()
        world(out, variant.name)
    bridge(out)


if __name__ == '__main__':
    main()
