"""Bilder vom Gehäuse für Website und Doku rendern.

    pip install pyvista pillow
    python cad/gehaeuse.py --render-dir /tmp/teile
    python tools/render.py /tmp/teile        # ohne Bildschirm: xvfb-run python ...
"""

import sys
from pathlib import Path

import pyvista as pv
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COL = {
    "front": "#ecd2a4", "rueckwand": "#cf5a36", "lautsprecher": "#8b9196", "arduino": "#1f7d86",
    "usb": "#c9ced2", "netzbuchse": "#23272a", "stecker_oben": "#2b2f33", "stecker_unten": "#2b2f33",
    "bewegungsmelder": "#eef0ee", "dfplayer": "#2f5fa8", "sd_karte": "#23272a", "vogel": "#cf5a36",
}
C = (58, 98, 20)


def load(d):
    m = {p.stem: pv.read(p) for p in Path(d).glob("*.stl")}
    return {k: m[k] for k in COL}


def shot(meshes, name, eye, up=(0, 1, 0), size=(1400, 1500), zoom=1.0, shift=None, focus=C):
    pl = pv.Plotter(off_screen=True, window_size=size)
    for n, m in meshes.items():
        dz = (shift or {}).get(n, 0)
        pl.add_mesh(m.translate((0, 0, dz), inplace=False), color=COL[n], ambient=0.38, diffuse=0.72,
                    specular=0.08, smooth_shading=True, split_sharp_edges=True, feature_angle=30)
    pl.add_light(pv.Light(position=(eye[0] - 200, eye[1] + 500, eye[2]), focal_point=focus, intensity=0.28))
    pl.camera_position = [eye, focus, up]
    pl.camera.zoom(zoom)
    pl.enable_anti_aliasing("ssaa")
    pl.screenshot(str(name), transparent_background=True)
    pl.close()
    im = Image.open(name)
    im = im.crop(im.getbbox())
    im.save(name, optimize=True)
    print(name, im.size)


if __name__ == "__main__":
    m = load(sys.argv[1])
    img = ROOT / "site" / "img"
    inside = {k: v for k, v in m.items() if k != "rueckwand"}
    shot(m, img / "haus.png", (-130, 150, -460))
    shot(inside, img / "innen.png", (30, 60, 480))
    el = {k: 75 for k in m if k not in ("front", "rueckwand", "vogel")}
    shot(m, img / "explosion.png", (-430, 190, -250), size=(1700, 1400),
         shift={**el, "rueckwand": 170}, focus=(58, 98, 95), zoom=0.85)
