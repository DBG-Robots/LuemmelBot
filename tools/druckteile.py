"""Renders one overview picture of all printed parts from the STL files in cad/druckteile.

    python3 tools/druckteile.py
"""
import re

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

from animationen import OUT, View
from bilder import ROOT

COLUMNS = 7
TILE = (300, 250)
COLOURS = {'PETG': (0.80, 0.14, 0.14), 'TPU': (0.20, 0.20, 0.22), 'PLA': (0.55, 0.57, 0.60)}


def main():
    files = sorted((ROOT / 'cad' / 'druckteile').glob('*.stl'))
    rows = -(-len(files) // COLUMNS)
    sheet = Image.new('RGB', (COLUMNS * TILE[0], rows * (TILE[1] + 40)), (250, 250, 250))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for i, path in enumerate(files):
        name, quantity, material = re.fullmatch(r'(.+)_(\d+)x_([A-Z]+)', path.stem).groups()
        mesh = trimesh.load(path)
        part = [(name, np.asarray(mesh.vertices), np.asarray(mesh.faces), np.array(COLOURS[material]))]
        x, y = i % COLUMNS * TILE[0], i // COLUMNS * (TILE[1] + 40)
        sheet.paste(View(part, 35, 45, TILE).render(part), (x, y))
        draw.text((x + TILE[0] / 2, y + TILE[1] + 14), f'{name}  {quantity}x', fill=(20, 20, 20), font=font, anchor='mm')
    sheet.save(OUT / 'druckteile.png')


if __name__ == '__main__':
    main()
