"""Zwitscherbox V1 - druckbares Gehäuse in build123d.

Blickrichtung: von HINTEN in die offene Box, so wie man sie zusammenbaut.
    x = links -> rechts, y = unten -> oben, z = 0 ist die Außenseite der Front,
    z wächst nach hinten zur Rückwand.

Jedes Bauteil ist als Platzhalter-Volumen dabei. check_fit() schneidet alles
miteinander und bricht ab, sobald etwas kollidiert.

    python cad/gehaeuse.py               # prüfen und STL/STEP exportieren
    python cad/gehaeuse.py --check-only  # nur prüfen
"""

import argparse
import itertools
import sys
from pathlib import Path

from build123d import (
    Align, Box, Circle, Compound, Cone, Cylinder, Ellipse, Polygon, Pos,
    Rot, SlotOverall, Sphere, export_step, export_stl, extrude, offset,
)

OUT = Path(__file__).resolve().parent
MIN = (Align.MIN, Align.MIN, Align.MIN)
UP = (Align.CENTER, Align.CENTER, Align.MIN)

# --- Haus -----------------------------------------------------------------
W, EAVE, APEX = 116.0, 140.0, 198.0   # Breite, Traufe, Giebel
D = 42.0                              # Tiefe über alles
WALL, FRONT, BACK = 2.4, 2.4, 2.4
CLR = 0.3                             # Luft zwischen gedruckten Teilen
CX = W / 2

# --- Bauteile (mm) --------------------------------------------------------
# Lautsprecher 3 Zoll, 4 Ohm 3 W: 77,8 x 77,8 x 25,5, Löcher 60 mm auseinander
SPK, SPK_DEPTH, SPK_PITCH, SPK_Y = 77.8, 25.5, 60.0, 47.0
SPK_GAP, SPK_PEG = 1.5, 3.0
# Arduino Uno R3: 68,6 x 53,4, USB-Buchse steht links 6,3 mm über
UNO_X, UNO_Y, UNO_Z = WALL + 6.6, 89.0, FRONT + 5.0
UNO_HOLES = [(13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)]
USB_Y = UNO_Y + 38.1
# HC-SR501: 32 x 24, Löcher 28 mm auseinander (M2), Linse 23 mm
PIR_Y, PIR_LENS, PIR_PITCH, PIR_Z = 160.0, 23.0, 28.0, FRONT + 3.6
# DFPlayer Mini: ca. 21 x 21, SD-Schacht zeigt nach rechts und nach vorne
DFP, DFP_X, DFP_Y, DFP_Z = 21.0, W - WALL - 21.4, 98.0, FRONT + 5.0

# Schrauben Rückwand: M3 x 12 Senkkopf
SCREWS = [(8, 7.5), (W - 8, 7.5), (W - 7.5, 130), (7.2, 82.5), (CX, 184.5)]
BOSS_D, PILOT, THROUGH, HEAD = 7.0, 2.5, 3.4, 6.6
Z_BACK = D - BACK


def house(inset=0.0):
    sk = Polygon((0, 0), (W, 0), (W, EAVE), (CX, APEX), (0, EAVE), align=None)
    return offset(sk, -inset) if inset else sk


def at(x, y, z, shape):
    return Pos(x, y, z) * shape


def bird():
    """Kleiner Vogel als flache Gravur auf der Front (von vorne: Blick nach rechts)."""
    s = Rot(0, 0, 12) * Ellipse(8, 5) + Pos(-6.5, 5.2) * Circle(3.9)
    s += Polygon((-9.4, 3.4), (-9.4, 7.0), (-14.0, 4.9), align=None)      # Schnabel
    s += Polygon((5, -2.4), (15.5, 1.6), (15.5, 6.4), (4, 3.4), align=None)  # Schwanz
    s -= Pos(-7.6, 6.0) * Circle(0.9)                                    # Auge
    return s


def front():
    p = extrude(house(), D - BACK) - Pos(0, 0, FRONT) * extrude(house(WALL), D)
    # Rückwand-Dome über die ganze Tiefe
    for x, y in SCREWS:
        p += at(x, y, 0, Cylinder(BOSS_D / 2, Z_BACK, align=UP))
    p = p & extrude(house(), D)
    for x, y in SCREWS:
        p -= at(x, y, Z_BACK - 14, Cylinder(PILOT / 2, 20, align=UP))
    # Schallöcher: 6er-Raster in einem Kreis
    r, pitch = 31.0, 7.0
    for i, j in itertools.product(range(-6, 7), repeat=2):
        x, y = pitch * (i + (j % 2) / 2), pitch * 0.866 * j
        if x * x + y * y <= r * r:
            p -= at(CX + x, SPK_Y + y, -1, Cylinder(2.1, 6, align=UP))
    # Lautsprecher: Auflage + Zapfen
    for sx, sy in itertools.product((-1, 1), repeat=2):
        x, y = CX + sx * SPK_PITCH / 2, SPK_Y + sy * SPK_PITCH / 2
        p += at(x, y, FRONT, Cylinder(4, SPK_GAP, align=UP))
        p += at(x, y, FRONT, Cylinder(SPK_PEG / 2, SPK_GAP + 5, align=UP))
    # Uno
    for hx, hy in UNO_HOLES:
        p += at(UNO_X + hx, UNO_Y + hy, FRONT, Cylinder(2.9, 5, align=UP))
        p -= at(UNO_X + hx, UNO_Y + hy, 1.4, Cylinder(1.05, 10, align=UP))
    p -= at(-1, USB_Y - 6.75, UNO_Z + 0.8, Box(WALL + 2, 13.5, 13, align=MIN))
    # Bewegungsmelder
    p -= at(CX, PIR_Y, -1, Cylinder(PIR_LENS / 2 + 0.4, 6, align=UP))
    for s in (-1, 1):
        x = CX + s * PIR_PITCH / 2
        p += at(x, PIR_Y, FRONT, Cylinder(2.1, 3.6, align=UP))
        p += at(x, PIR_Y, FRONT, Cylinder(0.85, 7, align=UP))
    # DFPlayer: Rahmen mit Auflage, rechts offen zum Kartenschlitz
    o = 1.6
    frame = at(DFP_X - o, DFP_Y - o, FRONT, Box(DFP + o, DFP + 2 * o, 7.5, align=MIN))
    frame -= at(DFP_X - 0.2, DFP_Y - 0.2, DFP_Z, Box(DFP + 9, DFP + 0.4, 9, align=MIN))
    frame -= at(DFP_X + 1.2, DFP_Y + 1.2, FRONT, Box(DFP + 9, DFP - 2.4, 9, align=MIN))
    p += frame
    p -= at(W - WALL - 1, DFP_Y + DFP / 2 - 7.5, DFP_Z - 3.6, Box(WALL + 3, 15, 4.4, align=MIN))
    # Vogel, 0,6 mm tief in die Front
    p -= at(CX, 116, -0.01, extrude(bird(), 0.61))
    return p


def back():
    lip = extrude(house(WALL + CLR), 3) - extrude(house(WALL + CLR + 1.8), 3)
    p = Pos(0, 0, Z_BACK) * extrude(house(), BACK) + Pos(0, 0, Z_BACK - 3) * lip
    for x, y in SCREWS:
        p -= at(x, y, Z_BACK - 4, Cylinder(BOSS_D / 2 + 0.5, 4, align=UP))
        p -= at(x, y, Z_BACK - 1, Cylinder(THROUGH / 2, 9, align=UP))
        p -= at(x, y, D - 1.7, Cone(THROUGH / 2, HEAD / 2 + 0.05, 1.71, align=UP))
    # Schlüsselloch zum Aufhängen
    p -= at(CX, 158, Z_BACK - 1, Cylinder(4.2, 9, align=UP))
    p -= at(CX, 163, Z_BACK - 1, extrude(Rot(0, 0, 90) * SlotOverall(14, 4.2), 9))
    # Lüftungs-/Schallschlitze
    for i in range(-3, 4):
        p -= at(CX + i * 9, 47, Z_BACK - 1, extrude(Rot(0, 0, 90) * SlotOverall(34, 3), 9))
    return p


def electronics():
    sp = at(CX, SPK_Y, FRONT + SPK_GAP + .05, Box(SPK, SPK, 1.2, align=UP))
    sp += at(CX, SPK_Y, FRONT + SPK_GAP + 1.2, Cone(36, 20, 12, align=UP))
    sp += at(CX, SPK_Y, FRONT + SPK_GAP + 13, Cylinder(20, SPK_DEPTH - 13, align=UP))
    for sx, sy in itertools.product((-1, 1), repeat=2):
        sp -= at(CX + sx * 30, SPK_Y + sy * 30, 0, Cylinder(1.9, 40, align=UP))
    uno = at(UNO_X, UNO_Y, UNO_Z + .05, Box(68.6, 53.4, 1.6, align=MIN))
    for hx, hy in UNO_HOLES:
        uno -= at(UNO_X + hx, UNO_Y + hy, 0, Cylinder(1.6, 40, align=UP))
    usb = at(UNO_X - 6.3, USB_Y - 6, UNO_Z + 1.65, Box(16, 12, 10.9, align=MIN))
    jack = at(UNO_X - 1.8, UNO_Y + 3.2, UNO_Z + 1.65, Box(14, 9, 10.9, align=MIN))
    # Buchsenleisten mit eingesteckten Dupont-Steckern (8,5 + 14 mm) und Kabelbogen
    h1 = at(UNO_X + 18, UNO_Y + 49.4, UNO_Z + 1.65, Box(47, 2.6, 27, align=MIN))
    h2 = at(UNO_X + 27, UNO_Y + 1.2, UNO_Z + 1.65, Box(38, 2.6, 27, align=MIN))
    pir = at(CX, PIR_Y, PIR_Z + .05, Box(32.5, 24.3, 1.6, align=UP))
    for s in (-1, 1):
        pir -= at(CX + s * 14, PIR_Y, 0, Cylinder(1.0, 40, align=UP))
    pir += at(CX, PIR_Y, FRONT + .05, Box(23.2, 23.2, 3.6, align=UP))
    pir += at(CX, PIR_Y, 1, Cylinder(PIR_LENS / 2, 3, align=UP))
    pir += at(CX, PIR_Y, 1, Sphere(PIR_LENS / 2) & Box(40, 40, 40, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    pir += at(CX, PIR_Y - 9, PIR_Z + 1.6, Box(10, 3, 20, align=UP))
    dfp = at(DFP_X, DFP_Y, DFP_Z + .05, Box(DFP, DFP, 1.4, align=MIN))
    dfp += at(DFP_X + 5, DFP_Y + 3, DFP_Z - 2.2, Box(DFP - 5, DFP - 6, 2.3, align=MIN))
    for y in (1.2, DFP - 3.8):
        dfp += at(DFP_X + 1.5, DFP_Y + y, DFP_Z + 1.4, Box(18, 2.6, 22, align=MIN))
    card = at(DFP_X + 10, DFP_Y + 5, DFP_Z - 1.8, Box(15, 11, 1, align=MIN))
    return {
        "lautsprecher": sp, "arduino": uno, "usb": usb, "netzbuchse": jack,
        "stecker_oben": h1, "stecker_unten": h2, "bewegungsmelder": pir,
        "dfplayer": dfp, "sd_karte": card,
    }


def check_fit(printed, elec):
    ok = True
    for n, p in printed.items():
        if len(p.solids()) != 1 or not p.is_valid:
            print(f"FEHLER: {n} ist kein sauberer Einzelkörper"); ok = False
    allp = {**printed, **elec}
    skip = {frozenset(("dfplayer", "sd_karte")), frozenset(("arduino", "usb"))}
    for a, b in itertools.combinations(allp, 2):
        if frozenset((a, b)) in skip:
            continue
        c = allp[a] & allp[b]
        vol = sum(s.volume for s in c.solids()) if c else 0
        if vol > 0.5:
            print(f"KOLLISION {a} <-> {b}: {vol:.1f} mm³"); ok = False
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--render-dir", help="Einzelteile für tools/render.py hierhin legen")
    args = ap.parse_args()
    printed = {"front": front(), "rueckwand": back()}
    elec = electronics()
    for n, p in printed.items():
        b = p.bounding_box().size
        print(f"{n}: {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm, {p.volume / 1000:.0f} cm³")
    if not check_fit(printed, elec):
        sys.exit(1)
    print("Passprüfung ok")
    if not args.check_only:
        (OUT / "stl").mkdir(exist_ok=True)
        export_stl(printed["front"], str(OUT / "stl/front.stl"))  # Front liegt schon auf z = 0
        flat = Pos(0, 0, D) * (Rot(180, 0, 0) * printed["rueckwand"])
        export_stl(flat, str(OUT / "stl/rueckwand.stl"))
        asm = []
        for n, p in {**printed, **elec}.items():
            c = Compound(children=list(p.solids())); c.label = n; asm.append(c)
        export_step(Compound(label="zwitscherbox", children=asm), str(OUT / "zwitscherbox.step"))
    if args.render_dir:
        d = Path(args.render_dir); d.mkdir(parents=True, exist_ok=True)
        vogel = at(CX, 116, 0.05, extrude(bird(), 0.5))  # nur fürs Bild: Gravur ausgemalt
        for n, p in {**printed, **elec, "vogel": vogel}.items():
            export_stl(p, str(d / f"{n}.stl"), tolerance=0.05, angular_tolerance=0.15)
