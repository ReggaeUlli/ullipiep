"""Ullipiep V2 - kleines Gehäuse in build123d.

Blick von hinten in die offene Box: x nach rechts, y nach oben, z = 0 ist die
Außenseite der Front. Bedienung wie bei V1:

    python v2/cad/gehaeuse.py               # prüfen und STL/STEP exportieren
    python v2/cad/gehaeuse.py --check-only  # nur prüfen
"""

import argparse
import itertools
import sys
from pathlib import Path

from build123d import (
    Align, Box, Circle, Compound, Cone, Cylinder, Ellipse, Polygon, Pos, Rot,
    SlotOverall, Sphere, export_step, export_stl, extrude, offset, scale,
)

OUT = Path(__file__).resolve().parent
MIN = (Align.MIN, Align.MIN, Align.MIN)
UP = (Align.CENTER, Align.CENTER, Align.MIN)

# --- Haus -----------------------------------------------------------------
W, EAVE, APEX, D = 68.0, 77.0, 111.0, 44.0
WALL, FRONT, BACK, CLR = 2.4, 2.4, 2.4, 0.3
CX, Z_BACK = W / 2, D - BACK

# --- Bauteile (mm) --------------------------------------------------------
# Lautsprecher 40 x 40, höchstens 20 tief, Löcher 32,5 (derselbe wie in der Ullibox)
SPK, SPK_DEPTH, SPK_PITCH, SPK_Y, SPK_GAP, SPK_PEG = 40.0, 20.0, 32.5, 25.0, 1.5, 2.3
# AM312: Linse je nach Händler 12 bis 13,5, Platine 10 x 8, Modul 25 lang
PIR_LENS, PIR_LEN, PIR_Y = 13.5, 25.0, 87.0
# Lochraster 56 x 25,4 mit DFPlayer am rechten Rand, Bauteile zeigen nach hinten
PCB_W, PCB_H, PCB_Y, PCB_Z = 56.0, 25.4, 48.5, FRONT + 3.0
PCB_X = W - WALL - 0.4 - PCB_W
PCB_TOP = PCB_Z + 1.6
DFP = 21.0
DFP_X, DFP_Y, DFP_Z = PCB_X + PCB_W - DFP, PCB_Y + (PCB_H - DFP) / 2, PCB_TOP + 2.5
# Batteriehalter 3 x AA: 58 x 48,3 x 17, klebt an der Rückwand
BAT_W, BAT_H, BAT_T, BAT_Y = 58.0, 48.3, 17.0, 6.0

SCREW = (CX, 99.8)                    # eine M3 x 12 oben, unten halten zwei Nasen
BOSS_D, PILOT, THROUGH, HEAD = 7.0, 2.5, 3.4, 6.6
NOSES, NOSE_W, NOSE_D = (16.0, W - 16.0), 10.0, 1.4


def house(inset=0.0):
    sk = Polygon((0, 0), (W, 0), (W, EAVE), (CX, APEX), (0, EAVE), align=None)
    return offset(sk, -inset) if inset else sk


def at(x, y, z, shape):
    return Pos(x, y, z) * shape


def bird():
    s = Rot(0, 0, 12) * Ellipse(8, 5) + Pos(-6.5, 5.2) * Circle(3.9)
    s += Polygon((-9.4, 3.4), (-9.4, 7.0), (-14.0, 4.9), align=None)
    s += Polygon((5, -2.4), (15.5, 1.6), (15.5, 6.4), (4, 3.4), align=None)
    s -= Pos(-7.6, 6.0) * Circle(0.9)
    return scale(s, 0.85)


def front():
    p = extrude(house(), Z_BACK) - Pos(0, 0, FRONT) * extrude(house(WALL), D)
    p += at(*SCREW, 0, Cylinder(BOSS_D / 2, Z_BACK, align=UP)) & extrude(house(), D)
    p -= at(*SCREW, Z_BACK - 14, Cylinder(PILOT / 2, 20, align=UP))
    # Schallöcher
    for i, j in itertools.product(range(-5, 6), repeat=2):
        x, y = 4.6 * (i + (j % 2) / 2), 4.6 * 0.866 * j
        if x * x + y * y <= 16.5 ** 2:
            p -= at(CX + x, SPK_Y + y, -1, Cylinder(1.4, 6, align=UP))
    for sx, sy in itertools.product((-1, 1), repeat=2):
        x, y = CX + sx * SPK_PITCH / 2, SPK_Y + sy * SPK_PITCH / 2
        p += at(x, y, FRONT, Cylinder(3, SPK_GAP, align=UP))
        p += at(x, y, FRONT, Cylinder(SPK_PEG / 2, SPK_GAP + 5, align=UP))
    # Bewegungsmelder: Loch und Kragen
    p += at(CX, PIR_Y, FRONT, Cylinder(PIR_LENS / 2 + 1.8, 4, align=UP)) & extrude(house(), D)
    p -= at(CX, PIR_Y, -1, Cylinder(PIR_LENS / 2 + 0.2, 12, align=UP))
    # Lochraster: vier Ecken mit Auflage
    c = 0.3
    for sx, sy in itertools.product((0, 1), repeat=2):
        x0 = PCB_X - 1.6 if sx == 0 else PCB_X + PCB_W - 6
        y0 = PCB_Y - 1.4 if sy == 0 else PCB_Y + PCB_H - 4.6
        w = 7.6 if sx == 0 else 6 + 0.4
        p += at(x0, y0, FRONT, Box(w, 6, 5.6, align=MIN))
    p -= at(PCB_X - c, PCB_Y - c, PCB_Z, Box(PCB_W + 2 * c, PCB_H + 2 * c, 9, align=MIN)) \
        & at(0, 0, 0, Box(W - WALL, APEX, D, align=MIN))
    # Schlitz für die SD-Karte
    p -= at(W - WALL - 1, DFP_Y + DFP / 2 - 7.5, DFP_Z + 0.8, Box(WALL + 3, 15, 4.4, align=MIN))
    # Taschen für die Nasen der Rückwand
    for x in NOSES:
        p -= at(x, WALL - NOSE_D - 0.3, Z_BACK - 4.4, Box(NOSE_W + 0.8, NOSE_D + 1, 2.8, align=(Align.CENTER, Align.MIN, Align.MIN)))
    p -= at(CX, 60.5, -0.01, extrude(bird(), 0.61))
    return p


def back():
    lip = extrude(house(WALL + CLR), 4) - extrude(house(WALL + CLR + 1.6), 4)
    p = Pos(0, 0, Z_BACK) * extrude(house(), BACK) + Pos(0, 0, Z_BACK - 4) * lip
    for x in NOSES:
        p += at(x, WALL - NOSE_D, Z_BACK - 4, Box(NOSE_W, NOSE_D + 1, 2, align=(Align.CENTER, Align.MIN, Align.MIN)))
    p -= at(*SCREW, Z_BACK - 5, Cylinder(BOSS_D / 2 + 0.5, 5, align=UP))
    p -= at(*SCREW, Z_BACK - 1, Cylinder(THROUGH / 2, 9, align=UP))
    p -= at(*SCREW, D - 1.7, Cone(THROUGH / 2, HEAD / 2 + 0.05, 1.71, align=UP))
    p -= at(CX, 72, Z_BACK - 1, Cylinder(4.2, 9, align=UP))
    p -= at(CX, 77, Z_BACK - 1, extrude(Rot(0, 0, 90) * SlotOverall(14, 4.2), 9))
    return p


def electronics():
    e = .05
    sp = at(CX, SPK_Y, FRONT + SPK_GAP + e, Box(SPK, SPK, 1.2, align=UP))
    sp += at(CX, SPK_Y, FRONT + SPK_GAP + 1.2, Cone(18.5, 13, 8, align=UP))
    sp += at(CX, SPK_Y, FRONT + SPK_GAP + 9, Cylinder(13, SPK_DEPTH - 9, align=UP))
    for sx, sy in itertools.product((-1, 1), repeat=2):
        sp -= at(CX + sx * SPK_PITCH / 2, SPK_Y + sy * SPK_PITCH / 2, 0, Cylinder(1.4, 40, align=UP))
    pcb = at(PCB_X, PCB_Y, PCB_Z + e, Box(PCB_W, PCB_H, 1.6, align=MIN))
    dfp = at(DFP_X, DFP_Y, DFP_Z + e, Box(DFP, DFP, 1.2, align=MIN))
    for y in (0.3, DFP - 2.8):
        dfp += at(DFP_X + 1.3, DFP_Y + y, PCB_TOP + 2 * e, Box(18.4, 2.5, 2.6, align=MIN))
    sd = at(DFP_X + 6, DFP_Y + 3, DFP_Z + 1.3, Box(DFP - 6, DFP - 6, 2, align=MIN))
    chip = at(PCB_X + 16, PCB_Y + 8, PCB_TOP + 2 * e, Box(10.2, 10.2, 8.5, align=MIN))
    elko = at(PCB_X + 7.5, PCB_Y + 6, PCB_TOP + 5.2, Rot(-90, 0, 0) * Cylinder(5, 13, align=UP))
    pir = at(CX, PIR_Y, 0.4, Cylinder(PIR_LENS / 2, 5.2, align=UP))
    pir += at(CX, PIR_Y, 0.4, Sphere(PIR_LENS / 2) & Box(30, 30, 30, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    pir += at(CX, PIR_Y, 5, Box(10, 8, PIR_LEN - 11, align=UP))
    bat = at(CX - BAT_W / 2, BAT_Y, Z_BACK - BAT_T - .1, Box(BAT_W, BAT_H, BAT_T, align=MIN))
    for i in range(3):
        bat -= at(CX, BAT_Y + 8.6 + i * 15.5, Z_BACK - BAT_T + 6.4, Box(51, 14.6, 40, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    cells = None
    for i in range(3):
        z = at(CX - 25, BAT_Y + 8.6 + i * 15.5, Z_BACK - BAT_T + 7.4, Rot(0, 90, 0) * Cylinder(7.1, 50, align=UP))
        z -= at(0, 0, Z_BACK - BAT_T + 6.3, Box(200, 200, 40, align=MIN))
        cells = z if cells is None else cells + z
    return {"lautsprecher": sp, "platine": pcb, "dfplayer": dfp, "sd_karte": sd, "attiny": chip,
            "elko": elko, "bewegungsmelder": pir, "batteriehalter": bat, "batterien": cells}


def check_fit(printed, elec):
    ok = True
    for n, p in printed.items():
        if len(p.solids()) != 1 or not p.is_valid:
            print(f"FEHLER: {n} ist kein sauberer Einzelkörper ({len(p.solids())})"); ok = False
    allp = {**printed, **elec}
    for a, b in itertools.combinations(allp, 2):
        c = allp[a] & allp[b]
        vol = sum(s.volume for s in c.solids()) if c else 0
        if vol > 0.5:
            print(f"KOLLISION {a} <-> {b}: {vol:.1f} mm³"); ok = False
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--render-dir")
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
        export_stl(printed["front"], str(OUT / "stl/v2-front.stl"))
        export_stl(Pos(0, 0, D) * (Rot(180, 0, 0) * printed["rueckwand"]), str(OUT / "stl/v2-rueckwand.stl"))
        asm = []
        for n, p in {**printed, **elec}.items():
            c = Compound(children=list(p.solids())); c.label = n; asm.append(c)
        export_step(Compound(label="ullipiep-v2", children=asm), str(OUT / "ullipiep-v2.step"))
    if args.render_dir:
        d = Path(args.render_dir); d.mkdir(parents=True, exist_ok=True)
        vogel = at(CX, 60.5, 0.05, extrude(bird(), 0.5))
        for n, p in {**printed, **elec, "vogel": vogel}.items():
            export_stl(p, str(d / f"{n}.stl"), tolerance=0.05, angular_tolerance=0.15)
