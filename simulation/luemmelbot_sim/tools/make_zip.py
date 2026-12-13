"""Zip the package and tools for copying to the laptop, keeping the scripts executable on Linux."""
import os, stat, zipfile

out = 'luemmelbot_sim_package.zip'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root in ('luemmelbot_sim', 'tools'):
        for d, _, files in os.walk(root):
            if '__pycache__' in d:
                continue
            for f in files:
                p = os.path.join(d, f).replace(os.sep, '/')
                i = zipfile.ZipInfo.from_file(p, p)
                i.external_attr = (stat.S_IFREG | (0o755 if '/scripts/' in p else 0o644)) << 16
                i.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(i, open(p, 'rb').read())
    z.write('luemmelbot_sim_preview.png')
    z.write('rmrc_courses_preview.png')
z = zipfile.ZipFile(out)
print(len(z.namelist()), 'files', round(os.path.getsize(out) / 1e6, 1), 'MB', 'bad:', z.testzip())
