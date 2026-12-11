"""SCENE 02 · UNDERSTANDING DRAP (360 f = 12 s). S02-A 1-120, S02-B 121-255, S02-C 256-360."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(360)
M = library()
st = M["stone"]; b_ = next(n for n in st.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b_.inputs["Base Color"].default_value=(0.30,0.33,0.38,1); b_.inputs["Roughness"].default_value=0.5
nz = st.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=160; bp_ = st.node_tree.nodes.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value=0.025
st.node_tree.links.new(nz.outputs[0], bp_.inputs["Height"]); st.node_tree.links.new(bp_.outputs[0], b_.inputs["Normal"])
fl = next(n for n in M["floor"].node_tree.nodes if n.type=="BSDF_PRINCIPLED"); fl.inputs["Roughness"].default_value=0.26
FL = 0.0
floor = box("floor", (300, 300, 0.2), loc=(0, 0, -0.1), bevel=0, m=M["floor"])

# gallery walls (far, soft)
for i in range(18):
    a = math.radians(-60 + i * 14)
    r = 26
    box(f"wall_{i}", (5, 1.2, 16), loc=(r * math.sin(a), r * math.cos(a), 8), rot=(0, 0, -a), bevel=0.04, m=M["wall"])
slot = area("CeilingSlot", (0, 0, 16), (0, 0, 0), 2500, 30, color=(0.85, 0.92, 1.0), size_y=1.0)

# monolith: three chamfered slabs + cyan accent bands that light in turn
slabs, bands = [], []
for i, (w, h) in enumerate(((2.5, 2.6), (2.38, 2.6), (2.26, 2.6))):
    z = sum(x[1] for x in ((2.5, 2.6), (2.38, 2.6), (2.26, 2.6))[:i]) + i * 0.08
    sl = box(f"slab_{i}", (w, w, h), loc=(0, 0, z + h / 2), bevel=0.09, segs=4, m=M["stone"]); slabs.append(sl)
    bm = emission(f"band_{i}", CYAN, 0.0)
    bd = box(f"band_{i}", (w + 0.02, w + 0.02, 0.05), loc=(0, 0, z + h + 0.02), bevel=0, m=bm); bands.append(bm)
for i, f in enumerate((262, 290, 318)):
    fade_emission(bands[i], f, f + 14, 0.0, 6.0)

# the line arrives along the floor and wraps a ring around the base
ring_r = 2.2
pts = [(-30, -6, 0.02), (-14, -5, 0.02), (-5, -3.2, 0.02)] + [(ring_r * math.cos(math.radians(a)), ring_r * math.sin(math.radians(a)), 0.02) for a in range(-130, 231, 20)]
L = line("the_line", pts, depth=0.03)
draw(L, 1, 95, 0.2, 1.0)

# satellite plinths + products (introduce Scene 03)
sat = [("bottle", 50), ("vial", 120), ("oxi", 200), ("dropper", 300)]
products = {}
for i, (kind, ang) in enumerate(sat):
    a = math.radians(ang); r = 7.5
    x, y = r * math.cos(a), r * math.sin(a)
    plinth(M, f"plinth_{kind}", (x, y, 0), size=(2.2, 2.2, 1.0))
    if kind == "bottle": products[kind] = bottle(M, "bottle", (x, y, 1.0), rot_z=a + 1.57)
    if kind == "vial": products[kind] = vial(M, "vial", (x, y, 1.0), rot_z=a + 1.57); vial(M, "vial2", (x + 0.5, y - 0.4, 1.0), label=False)
    if kind == "oxi": products[kind] = oximeter(M, "oxi", (x, y, 1.0), rot_z=a + 1.2)
    if kind == "dropper": products[kind] = dropper(M, "dropper", (x, y, 1.0), rot_z=a + 1.57)
    # line from the ring to each plinth, in cadence with the spoken list
    bx, by = ring_r * math.cos(a), ring_r * math.sin(a)
    sl = poly_line(f"spoke_{kind}", [(bx, by, 0.02), (x - 1.15 * math.cos(a), y - 1.15 * math.sin(a), 0.02), (x - 1.15 * math.cos(a), y - 1.15 * math.sin(a), 1.0)], depth=0.022)
    f0 = 135 + i * 26
    draw(sl, f0, f0 + 24)
    sp = area(f"spot_{kind}", (x * 0.8, y * 0.8 - 1, 5.5), (0, 0, 0), 0, 2.2); look_at(sp, (x, y, 1.6))
    light_energy(sp, f0 + 10, f0 + 30, 0, 350)

# the line leaves the top of the monolith (exit to Scene 03)
top_z = 3 * 2.6 + 0.3
ex = line("exit_line", [(1.13, -1.13, top_z - 0.15), (3.5, -2.2, top_z + 0.6), (9, -3, top_z + 1.0), (20, -3, top_z + 1.0)], depth=0.03)
draw(ex, 330, 360)

key, rim = studio_rig(center=(0, 0, 3), key=1400, rim=700, scale=1.6)

# cameras
tA = empty("tA", (0, 0, 2.6))
cA = camera("CAM_S02A", lens=24, fstop=5.6, focus=tA)
cam_move(cA, tA, [(1, (-15, -13, 0.9)), (120, (-10.5, -9.5, 2.0))])
bind_camera(cA, 1)

tB = empty("tB", (0, 0, 2.2))
cB = camera("CAM_S02B", lens=40, fstop=5.6, focus=tB)
c = cB.constraints.new('TRACK_TO'); c.target = tB; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
for f, deg in ((121, -115), (255, -80)):
    a = math.radians(deg); cB.location = (17 * math.cos(a), 17 * math.sin(a), 4.2); cB.keyframe_insert("location", frame=f)
bind_camera(cB, 121)

tC = empty("tC", (0, 0, 1.2))
cC = camera("CAM_S02C", lens=85, fstop=4.0, focus=tC)
cam_move(cC, tC, [(256, (0, -23, 2.8)), (360, (0, -22, 5.6))])
tC.keyframe_insert("location", frame=256); tC.location = (0, 0, 7.4); tC.keyframe_insert("location", frame=350)
bind_camera(cC, 256)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc02_drap.blend"))
