from pathlib import Path

here = Path(__file__).parent
seiten = (('template.html', 'sichtfeld.html', ''),
          ('mars.template.html', 'mars-wettbewerb.html', 'wett'),
          ('mars.template.html', 'mars-wseminar.html', 'wsem'))
for name, out, variante in seiten:
    html = (here / name).read_text().replace('/*VARIANTE*/', variante)
    for tag, src in (('/*THREE*/', 'lib/three.min.js'), ('/*ORBIT*/', 'lib/OrbitControls.js'), ('/*SENSOREN*/', 'sensoren.js'), ('/*MESH*/', 'mesh.json')):
        html = html.replace(tag, (here / src).read_text(), 1)
    (here / out).write_text(html)
