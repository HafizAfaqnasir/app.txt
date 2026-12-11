"""SCENE 03 · INDUSTRIES & PRODUCTS (480 f = 16 s).
S03-A 1-105 pharma · S03-B 106-195 devices · S03-C 196-270 biologicals · S03-D 271-375 alt. medicines · S03-E 376-480 all."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(480)
M = library()
fl = next(n for n in M["floor"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); fl.inputs["Roughness"].default_value = 0.3
box("floor", (400, 200, 0.2), loc=(16, 60, -0.1), bevel=0, m=M["floor"])
for i in range(16):
    box(f"wall_{i}", (3.6, 1.0, 14), loc=(-12 + i * 4.0, 9.0 + (i % 3) * 0.8, 7), bevel=0.04, m=M["wall"])
area("CeilingSlot", (16, 4, 13), (0, 0, 0), 2600, 70, color=(0.85, 0.92, 1.0), size_y=1.2)

X = [0, 9, 18, 27, 36]   # plinth centres
PZ = 1.2                 # plinth height
for i, x in enumerate(X):
    plinth(M, f"plinth_{i}", (x, 0, 0), size=(4.4, 3.4, PZ))
    k = area(f"key_{i}", (x - 3, -4, 7), (0, 0, 0), 900, 4.5, spec=0.15); look_at(k, (x, 0, PZ + 1))
    r = area(f"rim_{i}", (x + 2.5, 4, 4), (0, 0, 0), 450, 3.5, color=(0.75, 0.88, 1.0), size_y=0.5, spec=0.3); look_at(r, (x, 0, PZ + 1.2))

# --- A: pharmaceuticals
bottle(M, "bottle", (X[0] + 0.3, 0.3, PZ), rot_z=0.15)
bl = blister(M, "blister", (X[0] - 0.4, 0.6, PZ + 0.01), rot=(0, 0, math.radians(18)))
bl.keyframe_insert("location", frame=20); bl.location = (X[0] - 1.2, -0.6, PZ + 0.01); bl.keyframe_insert("location", frame=55)
for j, (dx, dy, rz) in enumerate(((1.4, -1.1, 0.5), (2.0, 0.1, 1.4), (0.6, -1.35, 2.6))):
    c, _, _ = capsule(M, f"cap{j}", (X[0] + dx, dy, PZ + 0.27), scale=0.5); c.rotation_euler = (math.radians(90), 0, rz)

# --- B: medical devices
monitor(M, "monitor", (X[1] + 0.6, 0.7, PZ), rot_z=-0.15)
oximeter(M, "oxi", (X[1] - 1.3, -0.8, PZ), rot_z=-0.35, scale=0.8)
thermometer(M, "thermo", (X[1] + 1.2, -0.9, PZ), rot_z=1.2)
scr = bpy.data.materials["monitor_sm"]; b_ = next(n for n in scr.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b_.inputs["Emission Strength"].default_value = 0.0; b_.inputs["Emission Strength"].keyframe_insert("default_value", frame=125)
b_.inputs["Emission Strength"].default_value = 1.8; b_.inputs["Emission Strength"].keyframe_insert("default_value", frame=150)

# --- C: biologicals (cold chain)
tray = box("tray", (2.6, 1.6, 0.18), loc=(X[2], 0.1, PZ + 0.09), bevel=0.04, m=M["satin_white"])
for j in range(3):
    vial(M, f"vial{j}", (X[2] - 0.75 + j * 0.75, 0.1, PZ + 0.18), rot_z=0.0, label=(j == 1))
frost = box("frost_slab", (3.0, 0.55, 0.12), loc=(X[2], -1.3, PZ + 0.06), bevel=0.03, m=M["frosted"])
fm = emission("frost_glow", (0.75, 0.9, 1.0, 1), 0.0)
fr = box("frost_edge", (3.02, 0.57, 0.03), loc=(X[2], -1.3, PZ + 0.135), bevel=0, m=fm)
fr.scale = (0.02, 1, 1); fr.keyframe_insert("scale", frame=205); fr.scale = (1, 1, 1); fr.keyframe_insert("scale", frame=260)
fade_emission(fm, 205, 230, 0.0, 1.2)
panel = box("cold_panel", (3.4, 0.06, 2.6), loc=(X[2], 1.25, PZ + 1.3), bevel=0.04, m=emission("cold_panel_m", (0.7, 0.85, 1.0, 1), 0.0))
fade_emission(panel.data.materials[0], 196, 225, 0.0, 1.3)
cold = area("cold_light", (X[2], -3, 5), (0, 0, 0), 500, 3, color=(0.75, 0.88, 1.0)); look_at(cold, (X[2], 0, PZ))

# --- D: alternative medicines & health products
dropper(M, "dropper", (X[3] - 0.6, 0.3, PZ), rot_z=0.2)
ct = carton(M, "carton", (X[3] + 1.0, 0.6, PZ), rot_z=-0.25)
ct.location = (X[3] + 2.6, 0.6, PZ); ct.keyframe_insert("location", frame=280)
ct.location = (X[3] + 1.0, 0.6, PZ); ct.keyframe_insert("location", frame=318)
leaves(M, "leaves", (X[3] - 0.2, -1.0, PZ + 0.01))
softgels(M, "softgels", (X[3] + 1.1, -1.0, PZ))
warm = area("warm_bounce", (X[3] - 2, -3, 3), (0, 0, 0), 250, 3, color=(1.0, 0.9, 0.78)); look_at(warm, (X[3], 0, PZ + 0.8))

# --- E: other regulated products
sealed_box(M, "sealed", (X[4], 0.0, PZ))

# --- routes: one main line, a SEPARATE branch to each plinth (never shared)
main = poly_line("main_route", [(-14, -4.2, 0.02), (44, -4.2, 0.02)], depth=0.025)
draw(main, 1, 470, 0.08, 0.98)
branch_mats = []
for i, x in enumerate(X):
    bm = emission(f"route_mat_{i}", CYAN, 9.0); branch_mats.append(bm)
    br = line(f"route_{i}", [(x - 3.0, -4.2, 0.02), (x - 1.6, -3.4, 0.02), (x - 0.4, -2.25, 0.02), (x, -1.72, 0.02), (x, -1.72, PZ - 0.05)], depth=0.025, m=bm)
    f_arrive = [12, 112, 202, 280, 380][i]
    draw(br, f_arrive, f_arrive + 30)
    # S03-E: each route glows in turn, they never join
    f = 400 + i * 12
    fade_emission(bm, f, f + 6, 9.0, 22.0); fade_emission(bm, f + 6, f + 16, 22.0, 9.0)

# --- camera: lateral journey plinth to plinth, then crane up and back
tgt = empty("tgt", (X[0], 0, PZ + 1.2))
cam = camera("CAM_S03", lens=60, fstop=3.2, focus=tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
stops = [(1, 0, -11.5, 3.8), (95, 0, -9.8, 3.4), (120, 1, -11.0, 3.6), (185, 1, -9.8, 3.3), (210, 2, -10.0, 3.4), (262, 2, -8.9, 3.2), (290, 3, -10.5, 3.4), (365, 3, -9.4, 3.2)]
for f, i, y, z in stops:
    cam.location = (X[i] - 1.2, y, z); cam.keyframe_insert("location", frame=f)
    tgt.location = (X[i], 0, PZ + 1.1); tgt.keyframe_insert("location", frame=f)
cam.location = (24, -26, 12); cam.keyframe_insert("location", frame=470)
tgt.location = (19, 0, 0.6); tgt.keyframe_insert("location", frame=470)
cam.data.lens = 60; cam.data.keyframe_insert("lens", frame=376)
cam.data.lens = 35; cam.data.keyframe_insert("lens", frame=470)
cam.data.dof.aperture_fstop = 3.2; cam.data.dof.keyframe_insert("aperture_fstop", frame=376)
cam.data.dof.aperture_fstop = 11; cam.data.dof.keyframe_insert("aperture_fstop", frame=440)
bind_camera(cam, 1)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc03_products.blend"))
