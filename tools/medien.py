"""Packs the pictures and animations of the repository as WebP for use on websites.

    python3 tools/media.py LuemmelBot-Media.zip
"""
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageSequence

ROOT = Path(__file__).resolve().parent.parent
PICTURES = [ROOT / 'docs' / 'bilder', ROOT / 'sichtfeld' / 'bilder']
MAX_WIDTH = 1200


def webp(path):
    image = Image.open(path)
    frames, durations = [], []
    for frame in ImageSequence.Iterator(image):
        durations.append(frame.info.get('duration', 100))
        picture = frame.convert('RGB')
        if picture.width > MAX_WIDTH:
            picture = picture.resize((MAX_WIDTH, round(picture.height * MAX_WIDTH / picture.width)), Image.LANCZOS)
        frames.append(picture)
    data = io.BytesIO()
    animation = {'save_all': True, 'append_images': frames[1:], 'duration': durations, 'loop': 0} if len(frames) > 1 else {}
    frames[0].save(data, 'WEBP', quality=82, method=4, **animation)
    return data.getvalue()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with zipfile.ZipFile(sys.argv[1], 'w') as archive:
        for path in sorted(p for folder in PICTURES for p in folder.glob('*')):
            if path.suffix in ('.png', '.gif'):
                archive.writestr(path.stem + '.webp', webp(path))


if __name__ == '__main__':
    main()
