"""Renders the animations, assembly steps and component overview from the competition STEP.

    python3 tools/animationen.py LuemmelBot-Wettbewerb.step
"""
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from bilder import CFG, ROOT, Robot, corner_parts, linkage, load, posed

OUT = ROOT / 'docs' / 'bilder'
BACKGROUND = np.array([0.98, 0.98, 0.98])
FASTENER = re.compile(r'DIN|ISO|^Insert|chraube')
STEPS = [  # one picture per step of docs/build; the first matching step takes a part
    r'^(MakerBeam|Makerbeam|Grundplatte)',
    r'^(Akku)',
    r'^(Querlenker|rod|Rod|Shaft|Spring|Housing|Bushing|Abstandsclip|Ausfederpuffer|Motor|2232|22GPT|Body)',
    r'^(Reifen|Wheel|Radkappe|Radgleiter)',
    r'^(Shield|EduArt|Status-LED|Not-Aus|Wippschalter|Kabelclip|solid|YC_)',
    r'^(Seitenscheibe|Heckscheibe|Deckscheibe|Trennwand|LiDAR|OUT_SHELL|M12|ToF|Frontkamera|Kamerahalter|Eckwinkel)',
    r'^(Armsockel|Drehkranz|Drehritzel|Haltering|Kugellager|Servokorb|Oberarm|Unterarm|Handwurzel|Hand|Greif|Schieber|Hals'
    r'|Antriebsdeckel|Nabenkappe|Kamera A)',
    r'^(Eckbogen)',
]


class View:
    """Orthographic view; azimuth 0 looks from the front (-y)."""

    def __init__(self, parts, azimuth, elevation, size, span=None, centre=None):
        a, e = np.radians(azimuth), np.radians(elevation)
        self.back = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
        self.right = np.array([np.cos(a), np.sin(a), 0])
        self.up = np.cross(self.back, self.right)
        v = np.vstack([p[1] for p in parts])
        self.centre = (v.min(0) + v.max(0)) / 2 if centre is None else centre
        d = v - self.centre
        fitted = 2 * max(np.abs(d @ self.right).max(), np.abs(d @ self.up).max() * size[0] / size[1])
        self.span, self.size = span or fitted * 1.06, size

    def pixel(self, point):
        d = point - self.centre
        return (self.size[0] * (0.5 + d @ self.right / self.span),
                self.size[1] * 0.5 - d @ self.up / self.span * self.size[0])

    def render(self, parts, ss=2):
        robot = Robot(parts)
        ids = np.concatenate([np.full(len(p[2]), i) for i, p in enumerate(parts)])
        w, h = self.size[0] * ss, self.size[1] * ss
        gx, gy = np.meshgrid((np.arange(w) + 0.5) / w - 0.5, 0.5 - (np.arange(h) + 0.5) / h)
        origins = (self.centre + self.back * 2000 + (gx * self.span)[..., None] * self.right
                   + (gy * self.span * h / w)[..., None] * self.up)
        prim, depth = robot.cast(origins.reshape(-1, 3), np.tile(-self.back, (w * h, 1)))
        prim, depth = prim.reshape(h, w), depth.reshape(h, w)
        mask = prim >= 0
        image = np.tile(BACKGROUND, (h, w, 1))
        n = robot.normals[prim[mask]]
        n = np.where((n @ self.back)[:, None] < 0, -n, n)
        key = self.back + 0.6 * self.up - 0.5 * self.right
        key /= np.linalg.norm(key)
        light = 0.45 + 0.4 * np.clip(n @ key, 0, 1) + 0.2 * np.clip(n @ self.back, 0, 1)
        image[mask] = np.clip(robot.colours[prim[mask]] * light[:, None] + 0.04, 0, 1)
        part = np.where(mask, ids[np.maximum(prim, 0)], -1)
        depth = np.where(mask, depth, 1e4)
        edge = np.zeros((h, w), bool)
        for axis in (0, 1):
            edge |= (part != np.roll(part, 1, axis)) | (np.abs(depth - np.roll(depth, 1, axis)) > 6)
        image[edge & mask] *= 0.6
        return Image.fromarray((image * 255).astype(np.uint8)).resize(self.size, Image.LANCZOS)


def gif(frames, path, duration):
    palette = frames[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    quantized = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    quantized[0].save(path, save_all=True, append_images=quantized[1:], duration=duration, loop=0)


def there_and_back(frames, path):
    n = len(frames) - 2
    gif(frames + frames[::-1], path, [700] + [70] * n + [900] + [70] * n + [700, 70])


def turntable(parts):
    v = np.vstack([p[1] for p in parts])
    centre = (v.min(0) + v.max(0)) / 2
    span = np.linalg.norm((v.max(0) - v.min(0))[:2]) * 1.05
    gif([View(parts, a, 25, (640, 540), span, centre).render(parts) for a in range(0, 360, 6)], OUT / 'drehung.gif', 80)


def suspension(parts):
    inner, z_low, z_up, _, state, droop = linkage(parts)
    groups = corner_parts(parts, inner)
    bump = CFG['fahrwerk']['lenkerwinkel'][1]
    angles = droop + (bump - droop) * (1 - np.cos(np.linspace(0, np.pi, 18))) / 2
    poses = [posed(groups, a, inner, z_low, z_up, state) for a in angles]
    view = View(poses[0] + poses[-1], -15, 12, (720, 560))
    there_and_back([view.render(p) for p in poses], OUT / 'federung.gif')


def gripper(parts):
    hand = [p for p in parts if re.match(r'^(Greif|Schieber|Hals|Hand_|Hand mit|Antriebsdeckel)', p[0])]

    def pose(closed):
        out = []
        for name, v, f, c in hand:
            side = 0
            if name.startswith(('Schieber links', 'Hals links')):
                side = 1
            elif name.startswith('Schieber rechts'):
                side = -1
            elif name.startswith(('Greiffinger', 'Greifpolster')):
                side = -np.sign(v[:, 0].mean())
            if name.startswith('Greifritzel'):          # rack travel on a 10 mm pitch radius
                c0 = (v.min(0) + v.max(0)) / 2
                a = 30 * closed / 10
                turn = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
                v = (v - c0) @ turn + c0
            v = v + [30 * closed * side, 0, 0]
            out.append((name, v, f, c))
        return out

    open_pose = [p for p in pose(0) if not p[0].startswith('Antriebsdeckel')]
    view = View(open_pose, 180, 70, (720, 480))
    frames = [view.render([p for p in pose(t) if not p[0].startswith('Antriebsdeckel')])
              for t in (1 - np.cos(np.linspace(0, np.pi, 16))) / 2]
    there_and_back(frames, OUT / 'greifer.gif')


LABELS = [('Battery', r'^Akkupack'), ('Drive motors', r'^2232U_SR'), ('Gearboxes', r'^22GPT'),
          ('Raspberry Pi shield', r'^EduArt'), ('Emergency stop', r'^Not-Aus, Pilzkopf'), ('Rocker switch', r'^Wippschalter'),
          ('Status LED', r'^Status-LED, Linse'), ('Front camera', r'^Frontkamera Objektiv'), ('LiDAR', r'^OUT_SHELL'),
          ('Time-of-flight sensors', r'^ToF hinten links'), ('Arm turntable', r'^Drehkranz')]


def components(parts):
    shown = [p for p in parts if not re.search(r'^(Seitenscheibe|Heckscheibe|Deckscheibe|LiDAR-Kaefigkuppel|Reifen|Radkappe|Eckbogen)',
                                               p[0])]
    size = (1400, 1000)
    view = View(shown, 55, 38, size)
    picture = view.render(shown)
    found = [(text, [p for p in shown if re.match(pattern, p[0])]) for text, pattern in LABELS]
    found = [(text, hits[0]) for text, hits in found if hits]
    rows = (len(found) + 2) // 3
    image = Image.new('RGB', (size[0], size[1] + rows * 44 + 20), (250, 250, 250))
    image.paste(picture, (0, 0))
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    placed = []
    for number, (text, part) in enumerate(found, 1):
        x, y = view.pixel((part[1].min(0) + part[1].max(0)) / 2)
        while any(np.hypot(x - px, y - py) < 36 for px, py in placed):
            x += 38
        placed.append((x, y))
        cx, cy = 40 + (number - 1) // rows * size[0] // 3, size[1] + 24 + (number - 1) % rows * 44
        for px, py in ((x, y), (cx, cy)):
            draw.ellipse([px - 17, py - 17, px + 17, py + 17], fill=(255, 255, 255), outline=(20, 20, 20), width=3)
            draw.text((px, py), str(number), fill=(20, 20, 20), font=font, anchor='mm')
        draw.text((cx + 30, cy), text, fill=(20, 20, 20), font=font, anchor='lm')
    image.save(OUT / 'bauteile.png')


def assembly(parts):
    """Cumulative pictures of the assembly; new parts in colour, earlier ones pale."""
    parts = [p for p in parts if not FASTENER.search(p[0])]
    step_of = {}
    for name, *_ in parts:
        step_of[name] = next((i for i, pattern in enumerate(STEPS) if re.match(pattern, name)), None)
    unknown = sorted({n for n, s in step_of.items() if s is None})
    if unknown:
        print('Parts without an assembly step, shown in the last one:', unknown)
    step_of = {n: len(STEPS) - 1 if s is None else s for n, s in step_of.items()}
    view = View(parts, 40, 32, (1200, 900))
    for step in range(len(STEPS)):
        shown = [(n, v, f, c if step_of[n] == step else 0.45 * c.mean() + 0.55 + 0 * c)
                 for n, v, f, c in parts if step_of[n] <= step]
        view.render(shown).save(OUT / f'schritt-{step + 1}.png')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    parts = load(sys.argv[1])
    turntable(parts)
    suspension(parts)
    gripper(parts)
    components(parts)
    assembly(parts)


if __name__ == '__main__':
    main()
