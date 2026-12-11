"""SCENE 01 · THE OPENING (300 f = 10 s). Shots S01-A (1-105), S01-B (106-195), S01-C (196-300)."""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from mathutils import Vector

random.seed(7)
s = new_scene(300)
M = library()

# --- backdrop: soft navy glow behind the capsule (no pure black)
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 160, 0), rotation=(math.radians(90), 0, 0))
bd = bpy.context.object; bd.name = "backdrop"
m = bpy.data.materials.new("backdrop_glow"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); gr = nt.nodes.new('ShaderNodeTexGradient')
cr = nt.nodes.new('ShaderNodeValToRGB'); gr.gradient_type = 'SPHERICAL'
mp.inputs['Scale'].default_value = (0.009, 0.012, 1);
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0])
nt.links.new(gr.outputs[1], cr.inputs[0]); nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
cr.color_ramp.elements[0].color = (0.002, 0.004, 0.009, 1); cr.color_ramp.elements[1].color = (0.012, 0.03, 0.065, 1)
em.inputs[1].default_value = 1.0
assign(bd, m)

# --- capsule (two halves with wall thickness), axis along local Z
R, Rc, T = 0.5, 0.525, 0.025
body_prof = arc(R, -0.55, 0, 90, 16)  # hemisphere bottom, centre z=-0.55
body_prof += [(R, 0.45)] + [(R - T, 0.45)] + list(reversed(arc(R - T, -0.55, 0, 90, 16)))
cap_prof = [(p[0] * Rc / R, -p[1] + 0.0) for p in arc(R, -0.55, 0, 90, 16)]  # top hemisphere, centre z=+0.55
cap_prof = list(reversed([(r, z) for r, z in cap_prof]))
cap_prof = [(0, 0.55 + Rc)] + [(Rc * math.sin(math.radians(a)), 0.55 + Rc * math.cos(math.radians(a))) for a in range(6, 91, 6)]
cap_prof += [(Rc, -0.15), (Rc - T, -0.15)] + [(Rc - T, 0.55)] + [((Rc - T) * math.sin(math.radians(a)), 0.55 + (Rc - T) * math.cos(math.radians(a))) for a in range(90, -1, -6)]
body = lathe("capsule_body", body_prof, m=M["cap_cyan"])
cap = lathe("capsule_cap", cap_prof, m=M["satin_white"])
seam = cyl("seam_ring", Rc + 0.004, 0.02, loc=(0, 0, -0.15), m=M["satin_white"])
parent(seam, cap)
grp = empty("capsule_grp")
for o in (body, cap): parent(o, grp)
grp.rotation_euler = (math.radians(-62), math.radians(18), math.radians(-30))
grp.keyframe_insert("rotation_euler", frame=1)
grp.rotation_euler = (math.radians(-62), math.radians(18), math.radians(-5))
grp.keyframe_insert("rotation_euler", frame=110)
grp.keyframe_insert("rotation_euler", frame=200)
# separation along local Z (frames 110-170)
for o, dz in ((cap, 0.55), (body, -0.35)):
    o.keyframe_insert("location", frame=110)
    o.location = (0, 0, dz); o.keyframe_insert("location", frame=172)

# --- the line: from the capsule seam, curving down and away along the gallery floor (+X)
FL = -2.6
L = line("the_line", [(0.15, 0, -0.05), (1.4, -0.4, -0.9), (3.0, -0.6, FL + 0.02), (8, -0.5, FL + 0.02), (18, -0.3, FL + 0.02), (34, -0.3, FL + 0.02), (60, -0.3, FL + 0.02)],
         depth=0.018)
draw(L, 168, 205, 0.0, 0.07)
draw(L, 205, 300, 0.10, 0.46)

# --- particles: spill from the seam, drift, then fold into the line's first stretch
pm = emission("particle", CYAN, 14.0)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.011, subdivisions=1)
proto = bpy.context.object; proto.name = "particle_proto"; assign(proto, pm); proto.hide_render = True
seam_w = Vector((0.0, 0.0, 0.0))
line_pts = [Vector((0.15, 0, -0.05)).lerp(Vector((1.6, -0.45, -1.1)), t) for t in [i / 179 for i in range(180)]]
for i in range(180):
    p = bpy.data.objects.new(f"pt_{i:03d}", proto.data); link(p)
    a = random.uniform(0, 2 * math.pi); h = random.uniform(-0.25, 0.25)
    start = seam_w + Vector((0.05 * math.cos(a), 0.05 * math.sin(a), h * 0.3))
    drift = seam_w + Vector((random.uniform(0.3, 1.3) * math.cos(a), random.uniform(0.3, 1.3) * math.sin(a) - 0.3, random.uniform(-0.6, 0.6)))
    f_in = 120 + random.randint(0, 20)
    p.location = start; p.scale = (0.01, 0.01, 0.01)
    p.keyframe_insert("location", frame=f_in); p.keyframe_insert("scale", frame=f_in)
    p.scale = (1, 1, 1); p.keyframe_insert("scale", frame=f_in + 8)
    p.location = drift; p.keyframe_insert("location", frame=150 + random.randint(0, 10))
    tgt = line_pts[i]
    fa = 172 + int(i / 180 * 25)
    p.location = tgt; p.keyframe_insert("location", frame=fa)
    p.keyframe_insert("scale", frame=fa)
    p.scale = (0.01, 0.01, 0.01); p.keyframe_insert("scale", frame=fa + 4)
    visible(p, f_in, fa + 6)

# --- gallery architecture (revealed in S01-C)
floor = box("floor", (500, 300, 0.2), loc=(40, 140, FL - 0.1), bevel=0, m=M["floor"])
for i in range(14):
    x = 4 + i * 4.2 + random.uniform(-0.4, 0.4)
    h = random.choice((9, 11, 13))
    box(f"wall_{i:02d}", (2.6, 0.8 + random.uniform(0, 0.8), h), loc=(x, 4.5 + random.uniform(0, 2.5), FL + h / 2), bevel=0.03, m=M["wall"])
visible(floor, 190)
for o in bpy.data.objects:
    if o.name.startswith('wall_'): visible(o, 190)
# ceiling slot light (gallery motivation for the rim)
slot = area("CeilingSlot", (30, 1.5, 9), (0, 0, 0), 900, 60, color=(0.8, 0.9, 1.0), size_y=0.6)
washes = [area(f"Wash_{i}", (6 + i * 9, 3.5, 7.5), (math.radians(-25), 0, 0), 0, 5, color=(0.85, 0.92, 1.0)) for i in range(5)]

# --- lights (start in darkness: rim first, then key)
key, rim = studio_rig(center=(0, 0, 0), key=520, rim=260, scale=1.0)
light_energy(rim, 1, 30, 0, 260)
light_energy(key, 14, 70, 0, 520)
light_energy(slot, 190, 240, 0, 900)
for w in washes: light_energy(w, 190, 230, 0, 700)

# --- cameras
tgt1 = empty("tgt1", (0, 0, 0))
c1 = camera("CAM_S01A", lens=100, fstop=2.4, focus=tgt1)
cam_move(c1, tgt1, [(1, (0.6, -10.5, 0.6)), (105, (0.5, -9.7, 0.5))])
# S01-B: micro orbit 12°
for f, ang in ((106, 0), (195, 12)):
    r = 9.7 + ang * 0.25; a = math.radians(-90 + ang)
    c1.location = (r * math.cos(a) + 0.5, r * math.sin(a), 0.5 + ang * 0.03); c1.keyframe_insert("location", frame=f)
tgt1.keyframe_insert("location", frame=150)
tgt1.location = (0.6, -0.2, -0.05); tgt1.keyframe_insert("location", frame=195)
bind_camera(c1, 1)

tgt2 = empty("tgt2", (6, 0, FL + 0.6))
c2 = camera("CAM_S01C", lens=35, fstop=4.0, focus=tgt2)
cam_move(c2, tgt2, [(196, (0.5, -5.5, FL + 1.1)), (300, (16, -4.2, FL + 1.0))])
tgt2.keyframe_insert("location", frame=196)
tgt2.location = (22, 0.5, FL + 1.4); tgt2.keyframe_insert("location", frame=300)
bind_camera(c2, 196)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc01_opening.blend"))
