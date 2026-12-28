"""Bilder von V2: python v2/cad/gehaeuse.py --render-dir /tmp/v2; python tools/render_v2.py /tmp/v2 [Teile-Ordner V1]"""

import sys
from pathlib import Path

import pyvista as pv
import render as r

r.COL.update(platine="#2f7d4f", attiny="#23272a", elko="#39406b", batteriehalter="#33383b", batterien="#d9a441")
IMG = r.ROOT / "site" / "img"


def teile(d):
    return {p.stem: pv.read(p) for p in Path(d).glob("*.stl")}


m = teile(sys.argv[1])
c = (34, 54, 20)
ohne = {k: v for k, v in m.items() if k not in ("rueckwand", "batterien", "batteriehalter")}
r.shot(m, IMG / "v2-haus.png", (-75, 85, -270), focus=c)
r.shot(ohne, IMG / "v2-innen.png", (15, 35, 300), focus=c)
weit = {k: 50 for k in m if k not in ("front", "rueckwand", "vogel", "batteriehalter", "batterien")}
r.shot(m, IMG / "v2-explosion.png", (-290, 110, -190), size=(1700, 1300), focus=(34, 54, 75), zoom=0.85,
       shift={**weit, "batteriehalter": 85, "batterien": 74, "rueckwand": 135})
if len(sys.argv) > 2:  # V1 und V2 im gleichen Maßstab nebeneinander
    v1 = teile(sys.argv[2])
    alle = {}
    for n, x in v1.items():
        alle[n] = x
    for n, x in m.items():
        r.COL["v2_" + n] = r.COL[n]
        alle["v2_" + n] = x.translate((-92, 0, 0), inplace=False)
    r.shot(alle, IMG / "v1-v2.png", (-160, 150, -560), focus=(12, 90, 20))
