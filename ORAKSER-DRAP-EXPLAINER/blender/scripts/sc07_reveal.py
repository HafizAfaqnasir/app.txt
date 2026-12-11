"""SCENE 07 · FINAL BRAND REVEAL, 3D part (360 f = 12 s). S07-A 1-210 products gather · S07-B 211-360 lines draw the red O.
The supplied logo lockup and end card are composited in the edit (never redrawn in 3D)."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(360)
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

# hero products from every scene settle onto a gentle arc at different depths
items = []
c, _, _ = capsule(M, "h_capsule", (0, 0, 0), scale=0.9); c.rotation_euler = (math.radians(70), 0, math.radians(30)); items.append((c, (-6.2, 1.5, 1.4)))
items.append((bottle(M, "h_bottle", (0, 0, 0)), (-3.6, 0.5, -0.6)))
items.append((vial(M, "h_vial", (0, 0, 0)), (-1.3, 2.5, 0.6)))
o = oximeter(M, "h_oxi", (0, 0, 0), scale=1.0); o.rotation_euler = (math.radians(20), 0, -0.5); items.append((o, (1.4, 1.0, 1.2)))
items.append((dropper(M, "h_dropper", (0, 0, 0)), (3.7, 0.6, -0.5)))
f = facility(M, "h_fac", (0, 0, 0), scale=0.8); f.rotation_euler = (math.radians(15), 0, 0.4); items.append((f, (6.3, 2.0, 1.0)))
for i, (obj, p) in enumerate(items):
    start = (p[0] * 1.6, p[1] + 6, p[2] - 7)
    obj.location = start; obj.keyframe_insert("location", frame=1 + i * 6)
    obj.location = p; obj.keyframe_insert("location", frame=120 + i * 8)
    obj.keyframe_insert("rotation_euler", frame=120 + i * 8)
    r = obj.rotation_euler; obj.rotation_euler = (r[0], r[1], r[2] + 0.35); obj.keyframe_insert("rotation_euler", frame=360)
    # products recede (sink back) as the O is drawn
    obj.keyframe_insert("location", frame=230)
    obj.location = (p[0] * 1.15, p[1] + 5, p[2]); obj.keyframe_insert("location", frame=330)

# each product's route joins one line, then the line draws the tilted O (ellipse) at centre
O_C = (0, -3.0, 1.0)
routes = []
for i, (obj, p) in enumerate(items):
    rl = line(f"route_{i}", [(p[0], p[1] - 0.8, p[2] - 0.9), (p[0] * 0.6, p[1] - 2.0, -1.6), (p[0] * 0.2, -2.6, -1.9), (0, -3.0, -1.5)], depth=0.02)
    draw(rl, 100 + i * 8, 170 + i * 8); erase(rl, 215, 245)
a_, b_, tilt = 1.25, 1.75, math.radians(-18)
ell = []
for k in range(0, 361, 15):
    t = math.radians(k - 90)
    x, z = a_ * math.cos(t), b_ * math.sin(t)
    ell.append((O_C[0] + x * math.cos(tilt) - z * math.sin(tilt), O_C[1], O_C[2] + x * math.sin(tilt) + z * math.cos(tilt)))
stem = line("stem", [(0, -3.0, -1.5), (0, -3.0, O_C[2] - b_ + 0.02)], depth=0.02)
draw(stem, 170, 215); erase(stem, 250, 270)
O = line("the_O", ell, depth=0.035, closed=False)
draw(O, 215, 268)
# the O fills with Orakser red (a flat elliptical ring, like the logo's O)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.0, fill_type='NOTHING', location=O_C)
ringo = bpy.context.object; ringo.name = "red_O"
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={"value": -0.22}) if False else None
bpy.ops.object.mode_set(mode='OBJECT')
me = ringo.data; bm_ = __import__("bmesh").new(); bm_.from_mesh(me)
import bmesh
outer = list(bm_.verts); inner = [bm_.verts.new((v.co.x * 0.62, v.co.y * 0.62, 0)) for v in outer]
bm_.verts.ensure_lookup_table()
n = len(outer)
for k in range(n):
    bm_.faces.new((outer[k], outer[(k + 1) % n], inner[(k + 1) % n], inner[k]))
bm_.to_mesh(me); bm_.free()
ringo.rotation_euler = (math.radians(90), tilt * -1, 0); ringo.scale = (a_, b_, 1)
red = mat("red_O_m", RED, rough=0.35, coat=0.6, emit=RED, emit_str=0.0)
red.blend_method = 'BLEND'
b = next(n for n in red.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs["Alpha"].default_value = 0.0; b.inputs["Alpha"].keyframe_insert("default_value", frame=262)
b.inputs["Alpha"].default_value = 1.0; b.inputs["Alpha"].keyframe_insert("default_value", frame=290)
b.inputs["Emission Strength"].default_value = 0.0; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=262)
b.inputs["Emission Strength"].default_value = 1.2; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=290)
assign(ringo, red)
fade_emission(bpy.data.materials["line_cyan"], 285, 320, 9.0, 0.0)

key, rim = studio_rig(center=(0, 0, 0.5), key=1500, rim=700, scale=1.6)
tgt = empty("tgt", (0, 0, 0.5))
cam = camera("CAM_S07", lens=50, fstop=2.8, focus=tgt)
cam_move(cam, tgt, [(1, (0, -11, 1.0)), (210, (0, -17, 2.0)), (360, (0, -15.5, 1.5))])
tgt.keyframe_insert("location", frame=200); tgt.location = O_C; tgt.keyframe_insert("location", frame=250)
cam.data.keyframe_insert("lens", frame=1); cam.data.lens = 35; cam.data.keyframe_insert("lens", frame=210)
bind_camera(cam, 1)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc07_reveal.blend"))
