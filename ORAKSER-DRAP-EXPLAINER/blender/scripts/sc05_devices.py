"""SCENE 05 · MEDICAL DEVICE REGULATORY JOURNEY (480 f = 16 s).
S05-A 1-120 classes · S05-B 121-255 local / import tracks · S05-C 256-480 licence -> enlistment (A) / registration (B, C, D)."""
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(480)
M = library()
fl = next(n for n in M["floor"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); fl.inputs["Roughness"].default_value = 0.3
box("floor", (200, 200, 0.2), loc=(0, 40, -0.1), bevel=0, m=M["floor"])
for i in range(12):
    box(f"wall_{i}", (3.2, 1.0, 12), loc=(-17 + i * 3.1, 12 + (i % 2) * 0.7, 6), bevel=0.04, m=M["wall"])

# establishment licence platform
SZ = 0.32
slab = box("licence_slab", (13.5, 5.2, SZ), loc=(0, 0, SZ / 2), bevel=0.05, m=mat("slab_white", (0.62, 0.66, 0.72, 1), rough=0.35, coat=0.3))
lic_m = emission("licence_edge", CYAN, 0.0)
for k, (sx, sy, dx, dy) in enumerate(((13.5, 0.05, 0, -2.6), (13.5, 0.05, 0, 2.6), (0.05, 5.2, -6.75, 0), (0.05, 5.2, 6.75, 0))):
    box(f"lic_edge_{k}", (sx, sy, 0.04), loc=(dx, dy, SZ + 0.005), bevel=0, m=lic_m)
fade_emission(lic_m, 262, 290, 0.0, 9.0)

XS = [-4.8, -1.6, 1.6, 4.8]
PY, PH = 0.6, 0.9
for i, x in enumerate(XS):
    plinth(M, f"ped_{i}", (x, PY, SZ), size=(2.3, 2.3, PH))
TOP = SZ + PH
# Class A: tongue depressor + bandage roll
cyl("bandage", 0.42, 0.55, loc=(XS[0] - 0.35, PY + 0.2, TOP + 0.275), m=M["paper"], bevel=0.03)
box("depressor", (1.4, 0.18, 0.04), loc=(XS[0] + 0.25, PY - 0.45, TOP + 0.02), rot=(0, 0, 0.3), bevel=0.06, segs=4, m=mat("wood_light", (0.62, 0.48, 0.32, 1), rough=0.7))
# Class B: thermometer + oximeter
thermometer(M, "thermo", (XS[1] + 0.3, PY - 0.3, TOP), rot_z=1.0)
oximeter(M, "oxi", (XS[1] - 0.45, PY + 0.25, TOP), rot_z=-0.3, scale=0.7)
# Class C: infusion pump
pump(M, "pump", (XS[2], PY + 0.1, TOP), rot_z=0.0).scale = (0.75,) * 3
# Class D: abstract implantable device form
implant(M, "implant", (XS[3], PY, TOP)).scale = (0.9,) * 3

# class plates (aluminium, engraved letters) rise in turn
for i, (x, letter) in enumerate(zip(XS, "ABCD")):
    pl = box(f"plate_{letter}", (0.9, 0.08, 0.6), loc=(x, PY - 1.25, TOP - 0.15), bevel=0.02, m=M["alu"])
    tx = text(f"letter_{letter}", letter, 0.42, loc=(x, PY - 1.30, TOP - 0.17), m=M["line"], extrude=0.01)
    for o in (pl, tx):
        z1 = o.location.z
        o.location.z = z1 - 0.9; o.keyframe_insert("location", frame=10 + i * 16)
        o.location.z = z1 + 0.15; o.keyframe_insert("location", frame=40 + i * 16)

# feeding tracks: LOCAL (factory, left) and IMPORT (container, right)
facility(M, "factory", (-9.6, -5.6, 0), rot_z=0.4, scale=0.9)
container(M, "ctr", (9.6, -5.6, 0), rot_z=-0.35, scale=0.9)
local = line("track_local", [(-8.7, -4.6, 0.02), (-8.2, -3.6, 0.02), (-7.6, -2.0, 0.02), (-6.85, -1.4, SZ + 0.02)], depth=0.03)
imp = line("track_import", [(8.7, -4.6, 0.02), (8.2, -3.6, 0.02), (7.6, -2.0, 0.02), (6.85, -1.4, SZ + 0.02)], depth=0.03)
draw(local, 140, 200); draw(imp, 160, 220)

# from the licence: Class A -> ENLISTMENT (dashed) · Classes B, C, D -> REGISTRATION (solid)
P0 = (0, -2.0, SZ + 0.02)
for i, x in enumerate(XS):
    pts = [(0, -2.0), (x * 0.5, -1.95), (x, -1.4), (x, PY - 1.18)]
    if i == 0:   # dashed: short segments drawn one after another
        segs = 10
        for k in range(segs):
            t0, t1 = k / segs, (k + 0.55) / segs
            a = (P0[0] + (x - P0[0]) * t0, -2.0 + (PY - 1.18 + 2.0) * t0 * 0.0 - 0.0, SZ + 0.02)
        path = [(0, -2.0, SZ + 0.02), (x, -2.0, SZ + 0.02), (x, PY - 1.18, SZ + 0.02)]
        L = sum(math.dist(path[j], path[j + 1]) for j in range(2))
        def at(d):
            for j in range(2):
                seg = math.dist(path[j], path[j + 1])
                if d <= seg:
                    t = d / seg; return tuple(path[j][c] + (path[j + 1][c] - path[j][c]) * t for c in range(3))
                d -= seg
            return path[-1]
        n = 16
        for k in range(n):
            d0, d1 = L * k / n, L * (k + 0.55) / n
            dl = poly_line(f"enlist_dash_{k}", [at(d0), at(d1)], depth=0.03)
            draw(dl, 300 + k * 4, 304 + k * 4)
    else:
        rl = poly_line(f"register_{i}", [(0, -2.0, SZ + 0.02), (x, -2.0, SZ + 0.02), (x, PY - 1.18, SZ + 0.02)], depth=0.03)
        draw(rl, 330 + (i - 1) * 10, 380 + (i - 1) * 10)

key = area("Key", (-5, -8, 12), (0, 0, 0), 2600, 9, spec=0.06); look_at(key, (0, 0, 0.5))
rim = area("Rim", (4, 10, 6), (0, 0, 0), 900, 12, color=(0.75, 0.88, 1.0), size_y=1, spec=0.08); look_at(rim, (0, 0, 1))
area("CeilingSlot", (0, 4, 12), (0, 0, 0), 1500, 25, color=(0.85, 0.92, 1.0), size_y=1.2, spec=0.0)

# cameras
tA = empty("tA", (-4.8, PY, TOP + 0.6))
cA = camera("CAM_S05A", lens=45, fstop=4, focus=tA)
cam_move(cA, tA, [(1, (-6.5, -8.5, 2.6)), (120, (4.5, -8.5, 2.6))])
tA.keyframe_insert("location", frame=1); tA.location = (4.8, PY, TOP + 0.6); tA.keyframe_insert("location", frame=120)
bind_camera(cA, 1)

tB = empty("tB", (0, -1.5, 0.3))
cB = camera("CAM_S05B", lens=28, fstop=8, focus=tB)
cam_move(cB, tB, [(121, (0, -18, 4.5)), (255, (0, -13.5, 15))])
bind_camera(cB, 121)

tC = empty("tC", (0, -0.9, 0.3))
cC = camera("CAM_S05C", lens=28, fstop=8, focus=tC)
c = cC.constraints.new('TRACK_TO'); c.target = tC; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
for f, deg in ((256, -90), (480, -78)):
    a = math.radians(deg); r = 9.5
    cC.location = (r * math.cos(a), r * math.sin(a) - 0.9, 17.5); cC.keyframe_insert("location", frame=f)
bind_camera(cC, 256)

# anchors for 2D labels (exported after save, by labels_anchor.py)
for nm, p in {"LOCAL": (-9.6, -6.6, 0.1), "IMPORT": (9.6, -6.6, 0.1), "LICENCE": (0, -2.45, SZ),
              "ENLIST": (XS[0], -2.35, SZ), "REGISTER": (XS[2], -2.35, SZ),
              "A": (XS[0], PY - 1.3, TOP + 0.5), "B": (XS[1], PY - 1.3, TOP + 0.5), "C": (XS[2], PY - 1.3, TOP + 0.5), "D": (XS[3], PY - 1.3, TOP + 0.5)}.items():
    empty("ANCHOR_" + nm, p)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc05_devices.blend"))
