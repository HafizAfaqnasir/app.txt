"""SCENE 06B · PROTECTING THE PRODUCT · INTELLECTUAL PROPERTY (150 f = 5 s).
1-50 TRADEMARK (line under the brand name) · 51-100 DESIGN (white outline of the bottle) · 101-150 PATENT (capsule becomes a technical drawing)."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(150)
M = library()
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 160, 0), rotation=(math.radians(90), 0, 0))
bd = bpy.context.object
m = bpy.data.materials.new("backdrop_glow"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; cr = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Scale'].default_value = (0.009, 0.012, 1)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0]); nt.links.new(gr.outputs[1], cr.inputs[0])
nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
cr.color_ramp.elements[0].color = (0.002, 0.004, 0.009, 1); cr.color_ramp.elements[1].color = (0.012, 0.03, 0.065, 1)
assign(bd, m)

pl = plinth(M, "plinth", (0, 0, -1.2), size=(7, 3.2, 1.2))
BX = -1.3
bt = bottle(M, "ip_bottle", (BX, 0.2, 0), rot_z=0.0)
# 1 TRADEMARK: the line underlines the brand name on the label (arc in front of the bottle)
R = 0.93
arc_pts = [(BX + R * math.sin(math.radians(a)), 0.2 - R * math.cos(math.radians(a)), 1.355) for a in range(-34, 35, 4)]
tm = line("tm_line", arc_pts, depth=0.012)
draw(tm, 6, 40)
# 2 DESIGN: white outline lifts off the bottle's silhouette (drawn in a plane in front)
prof = [(0.9, 0.0), (0.9, 2.05), (0.86, 2.25), (0.7, 2.45), (0.5, 2.55), (0.46, 2.62), (0.46, 2.82), (0.56, 2.84), (0.56, 3.33), (0, 3.33)]
right = [(BX + r * 1.04, 0.2 - 1.1, z * 1.02) for r, z in prof]
left = [(BX - r * 1.04, 0.2 - 1.1, z * 1.02) for r, z in reversed(prof)]
outline = poly_line("design_outline", [(BX, 0.2 - 1.1, 0)] + right + left[1:] + [(BX, 0.2 - 1.1, 0)], depth=0.008, m=M["draw_white"])
draw(outline, 52, 95)
# 3 PATENT: capsule (exploded halves) becomes a clean white technical line drawing with numbered leaders
cap_root, cb, cc = capsule(M, "ip_capsule", (2.2, 0.0, 1.6), scale=0.9)
cap_root.rotation_euler = (0, math.radians(90), math.radians(-20))
cc.location = (0, 0, 0.35); cb.location = (0, 0, -0.25)
wire_m = M["draw_white"]
for src in (cb, cc):
    w = src.copy(); w.data = src.data.copy(); link(w); w.parent = cap_root; w.location = src.location
    md = w.modifiers.new("wf", 'WIREFRAME'); md.thickness = 0.012; md.use_replace = True
    w.data.materials.clear(); w.data.materials.append(wire_m)
    visible(w, 106)
    visible(src, 1, 112)
for k, (p0, p1) in enumerate((((2.2, -0.4, 2.1), (2.9, -0.9, 2.9)), ((1.4, -0.4, 1.5), (0.7, -0.9, 2.4)), ((3.0, -0.4, 1.3), (3.8, -0.9, 1.9)), ((2.2, -0.4, 1.1), (2.6, -0.9, 0.5)))):
    ld = poly_line(f"leader_{k}", [p0, p1], depth=0.006, m=wire_m)
    draw(ld, 112 + k * 5, 124 + k * 5)
    t = text(f"num_{k}", str(k + 1), 0.22, loc=(p1[0] + (0.15 if p1[0] > p0[0] else -0.15), p1[1], p1[2] + 0.12), m=wire_m)
    visible(t, 124 + k * 5)

key, rim = studio_rig(center=(0, 0, 1.5), key=900, rim=450, scale=1.2)
tgt = empty("tgt", (BX + 0.2, 0, 1.4))
cam = camera("CAM_S06B", lens=100, fstop=4, focus=tgt)
cam_move(cam, tgt, [(1, (BX - 0.3, -9.5, 1.6)), (50, (BX - 0.1, -11, 1.8)), (100, (0.0, -14, 2.0)), (150, (0.6, -16, 2.1))])
tgt.keyframe_insert("location", frame=50); tgt.location = (0.5, 0, 1.6); tgt.keyframe_insert("location", frame=110)
cam.data.keyframe_insert("lens", frame=60); cam.data.lens = 60; cam.data.keyframe_insert("lens", frame=120)
bind_camera(cam, 1)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc06b_ip.blend"))
