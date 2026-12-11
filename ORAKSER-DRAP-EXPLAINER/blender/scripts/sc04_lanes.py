"""SCENE 04 · REGULATORY SERVICES (720 f = 24 s).
S04-A 1-120 split · S04-B..I 121-660 one lane each (67.5 f) · S04-J 661-720 all lanes, separate paths."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(720)
M = library()
fl = next(n for n in M["floor"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); fl.inputs["Roughness"].default_value = 0.3
box("floor", (200, 200, 0.2), loc=(0, 60, -0.1), bevel=0, m=M["floor"])
for i in range(14):
    box(f"wall_{i}", (2.8, 1.0, 12), loc=(-18 + i * 2.9, 15 + (i % 2) * 0.6, 6), bevel=0.04, m=M["wall"])
area("CeilingSlot", (0, 8, 11), (0, 0, 0), 2200, 30, color=(0.85, 0.92, 1.0), size_y=1.5, spec=0.2)

N, W = 8, 2.4
XS = [(-(N - 1) / 2 + i) * W for i in range(N)]
TILE_Y, OBJ_Y = 8.6, 6.6
# rails between lanes
for i in range(N + 1):
    x = (-(N) / 2 + i) * W
    box(f"rail_{i}", (0.05, 22, 0.06), loc=(x, 0, 0.03), bevel=0, m=M["alu"])

lane_mats, accent = [], []
for i, x in enumerate(XS):
    lm = emission(f"lane_{i}", CYAN, 8.0); lane_mats.append(lm)
    # single line arrives, then SPLITS into 8 parallel lanes (staggered 4 f)
    pts = [(0, -12, 0.02), (0, -5.5, 0.02), (x * 0.35, -3.2, 0.02), (x, -0.8, 0.02), (x, 2, 0.02), (x, TILE_Y - 0.25, 0.02)]
    ln = line(f"lane_line_{i}", pts, depth=0.022, m=lm)
    draw(ln, 30 + i * 4, 105 + i * 4)
    # frosted glass tile, edge-lit by its own lane
    tile = box(f"tile_{i}", (1.9, 0.08, 2.8), loc=(x, TILE_Y, 1.45), bevel=0.03, m=M["frosted"])
    strip = box(f"tile_strip_{i}", (1.9, 0.1, 0.03), loc=(x, TILE_Y, 0.04), bevel=0, m=lm)
    glow = area(f"tile_glow_{i}", (x, TILE_Y + 0.6, 1.4), (math.radians(90), 0, 0), 0, 1.8, color=(0.7, 0.88, 1.0), spec=0.0)
    glow.rotation_euler = (math.radians(-90), 0, 0)
    light_energy(glow, 60 + i * 4, 110 + i * 4, 0, 60)
    # small pedestal for the emblem
    plinth(M, f"ped_{i}", (x, OBJ_Y, 0), size=(1.7, 1.5, 0.5))
    am = emission(f"accent_{i}", CYAN, 0.0); accent.append(am)

PZ = 0.5
def lane_frame(i): return int(121 + 67.5 * i + 34)   # lane centre frame

# 1 Product registration: bottle + dossier whose spine lights
b = bottle(M, "reg_bottle", (XS[0] - 0.35, OBJ_Y + 0.15, PZ), label=True); b.scale = (0.55,) * 3
d = dossier(M, "reg_dossier", (XS[0] + 0.35, OBJ_Y - 0.1, PZ), rot_z=0.3, thick=0.35); d.scale = (0.5,) * 3
bpy.data.objects["reg_dossier_spine"].data.materials[0] = accent[0]
# 2 Enlistment: carton + slim folder
c = carton(M, "enl_carton", (XS[1] - 0.3, OBJ_Y + 0.1, PZ), rot_z=-0.2); c.scale = (0.6,) * 3
f2 = box("enl_folder", (0.8, 1.05, 0.06), loc=(XS[1] + 0.4, OBJ_Y - 0.15, PZ + 0.03), rot=(0, 0, 0.25), bevel=0.01, m=M["leather"])
tab = box("enl_tab", (0.25, 0.06, 0.065), loc=(XS[1] + 0.55, OBJ_Y + 0.38, PZ + 0.03), rot=(0, 0, 0.25), bevel=0, m=accent[1])
# 3 Medical device registration: oximeter on a class-coded base
base = box("dev_base", (1.1, 1.1, 0.12), loc=(XS[2], OBJ_Y, PZ + 0.06), bevel=0.03, m=M["alu"])
for k, (sx, sy, dx, dy) in enumerate(((1.12, 0.03, 0, 0.545), (1.12, 0.03, 0, -0.545), (0.03, 1.12, 0.545, 0), (0.03, 1.12, -0.545, 0))):
    box(f"dev_edge_{k}", (sx, sy, 0.02), loc=(XS[2] + dx, OBJ_Y + dy, PZ + 0.12), bevel=0, m=accent[2])
ox = oximeter(M, "dev_oxi", (XS[2], OBJ_Y, PZ + 0.13), rot_z=-0.4, scale=0.6)
# 4 Manufacturing licence: facility miniature, windows light
fac = facility(M, "fac", (XS[3], OBJ_Y, PZ), rot_z=0.2, scale=0.55)
for o in bpy.data.objects:
    if o.name.startswith("fac_win"): o.data.materials[0] = accent[3]
# 5 Import licence: container + warehouse
ctr = container(M, "imp_ctr", (XS[4] - 0.1, OBJ_Y - 0.15, PZ), rot_z=0.15, scale=0.55)
wh = box("imp_wh", (0.9, 0.7, 0.55), loc=(XS[4] + 0.2, OBJ_Y + 0.45, PZ + 0.275), bevel=0.02, m=M["satin_white"])
whd = box("imp_door", (0.4, 0.02, 0.32), loc=(XS[4] + 0.2, OBJ_Y + 0.09, PZ + 0.16), bevel=0, m=accent[4])
# 6 Renewals & variations: calendar, page turns
cal = calendar(M, "cal", (XS[5], OBJ_Y, PZ), rot_z=0.0); cal.scale = (0.8,) * 3
bpy.data.objects["cal_head"].data.materials[0] = accent[5]
pg2 = bpy.data.objects["cal_page"]
# 7 Documentation: neat stack, dividers light
ds = doc_stack(M, "docs", (XS[6], OBJ_Y, PZ), n=7, rot_z=0.1); ds.scale = (0.5,) * 3
for o in bpy.data.objects:
    if o.name.startswith("docs_tab"): o.data.materials[0] = accent[6]
# 8 Consultancy & assistance: pen across an open folder
fo = box("con_folder", (1.2, 0.9, 0.04), loc=(XS[7], OBJ_Y, PZ + 0.02), bevel=0.01, m=M["leather"])
pp = box("con_paper", (1.05, 0.78, 0.01), loc=(XS[7], OBJ_Y, PZ + 0.045), bevel=0, m=M["paper"])
pn = pen(M, "con_pen", (XS[7], OBJ_Y - 0.05, PZ + 0.05), rot_z=0.5); pn.scale = (0.5,) * 3
pnl = box("con_line", (0.7, 0.012, 0.004), loc=(XS[7] - 0.05, OBJ_Y + 0.2, PZ + 0.052), bevel=0, m=accent[7])

# gestures, timed to each lane's moment
for i in range(N):
    f = lane_frame(i)
    fade_emission(accent[i], f - 22, f - 4, 0.0, 7.0)
d.keyframe_insert("rotation_euler", frame=lane_frame(0) - 25); d.rotation_euler = (0, 0, 0.05); d.keyframe_insert("rotation_euler", frame=lane_frame(0))
f2.keyframe_insert("location", frame=lane_frame(1) - 25); f2.location.x -= 0.25; f2.keyframe_insert("location", frame=lane_frame(1))
ox.keyframe_insert("location", frame=lane_frame(2) - 25); ox.location.z += 0.15; ox.keyframe_insert("location", frame=lane_frame(2))
ctr.keyframe_insert("location", frame=lane_frame(4)); ctr.location.x -= 0.5; ctr.keyframe_insert("location", frame=lane_frame(4) - 28)
pg2.keyframe_insert("rotation_euler", frame=lane_frame(5) - 25); pg2.rotation_euler = (math.radians(-80), 0, 0); pg2.keyframe_insert("rotation_euler", frame=lane_frame(5))
ds.keyframe_insert("location", frame=lane_frame(6)); ds.location.z += 0.6; ds.keyframe_insert("location", frame=lane_frame(6) - 26)
pn.keyframe_insert("rotation_euler", frame=lane_frame(7)); pn.rotation_euler = (0, 0, -0.2); pn.keyframe_insert("rotation_euler", frame=lane_frame(7) - 26)

# S04-J: all lanes pulse once, then lane 3 (medical devices) brightens -> exit to Scene 05
for i, lm in enumerate(lane_mats):
    fade_emission(lm, 668, 676, 8.0, 18.0); fade_emission(lm, 676, 690, 18.0, 8.0)
fade_emission(lane_mats[2], 700, 718, 8.0, 26.0)

key = area("Key", (-6, -6, 9), (0, 0, 0), 2200, 8, spec=0.3); look_at(key, (0, 6, 0.5))
rim = area("Rim", (4, 16, 5), (0, 0, 0), 900, 10, color=(0.75, 0.88, 1.0), size_y=1, spec=0.3); look_at(rim, (0, 6, 1))

# --- cameras
tA = empty("tA", (0, 4, 0.6))
cA = camera("CAM_S04A", lens=24, fstop=8, focus=tA)
cam_move(cA, tA, [(1, (0, -17, 13)), (120, (0, -12.5, 4.5))])
bind_camera(cA, 1)

tL = empty("tL", (XS[0], OBJ_Y, PZ + 0.5))
cL = camera("CAM_S04L", lens=38, fstop=3.5, focus=tL)
c = cL.constraints.new('TRACK_TO'); c.target = tL; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
for i in range(N):
    for f, dx in ((lane_frame(i) - 30, -0.25), (lane_frame(i) + 30, 0.25)):
        cL.location = (XS[i] + dx - 0.7, OBJ_Y - 5.6, 1.75); cL.keyframe_insert("location", frame=f)
        tL.location = (XS[i] + dx, OBJ_Y + 0.5, PZ + 0.75); tL.keyframe_insert("location", frame=f)
bind_camera(cL, 121)

tJ = empty("tJ", (0, 14, 0.4))
cJ = camera("CAM_S04J", lens=40, fstop=8, focus=tJ)
cam_move(cJ, tJ, [(661, (0, -10, 2.4)), (720, (0, -7.5, 2.0))])
bind_camera(cJ, 661)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc04_lanes.blend"))
