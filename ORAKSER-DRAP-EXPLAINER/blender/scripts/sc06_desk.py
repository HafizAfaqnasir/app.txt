"""SCENE 06 · THE ORAKSER SERVICE WORKFLOW (540 f = 18 s).
S06-A 1-120 consultation · S06-B 121-240 documentation · S06-C 241-375 application assistance · S06-D 376-540 follow-up."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from props import *

s = new_scene(540)
M = library()
wm = M["walnut"]; nt = wm.node_tree; bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.2; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.15, 2.5, 1); tc = nt.nodes.new("ShaderNodeTexCoord")
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.05, 0.022, 0.01, 1); cr.color_ramp.elements[1].color = (0.16, 0.075, 0.035, 1)
nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0]); nt.links.new(wv.outputs[1], cr.inputs[0]); nt.links.new(cr.outputs[0], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.32
w = s.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.006, 0.012, 0.024, 1)

# desk: walnut top with a white Corian front band
desk = box("desk", (16, 7.5, 0.3), loc=(0, 1.0, -0.15), bevel=0.04, m=M["walnut"])
band = box("desk_band", (16.02, 0.6, 0.31), loc=(0, -2.5, -0.15), bevel=0.04, m=M["corian"])
# soft background: far wall with a large diffused window (out of focus)
box("back_wall", (60, 0.5, 30), loc=(0, 14, 5), bevel=0, m=mat("wall_warm", (0.05, 0.07, 0.10, 1), rough=0.9))
win = box("window", (14, 0.1, 8), loc=(-6, 13.6, 5.5), bevel=0, m=emission("window_glow", (1.0, 0.95, 0.88, 1), 2.2))
for i in range(4):
    box(f"mullion_{i}", (0.25, 0.12, 8), loc=(-12.5 + i * 4.4, 13.5, 5.5), bevel=0, m=mat("mullion", (0.02, 0.03, 0.05, 1), rough=0.6))
sun = area("WindowKey", (-9, 9, 7), (0, 0, 0), 2600, 9, color=(1.0, 0.94, 0.86), spec=0.4); look_at(sun, (0, 0, 0))
fill = area("Bounce", (6, -8, 5), (0, 0, 0), 300, 8, color=(0.9, 0.93, 1.0), spec=0.1); look_at(fill, (0, 0, 0))
light_energy(sun, 515, 540, 2600, 900)
fade_emission(bpy.data.materials["window_glow"], 515, 540, 2.2, 0.6)

ST = [-5.2, -1.75, 1.75, 5.2]  # stations
cs = area("CalSpot", (ST[3] - 1, -3, 4), (0, 0, 0), 250, 2.5, spec=0.2); look_at(cs, (ST[3], 0.3, 0.6))
# props on the desk
lap_b = box("laptop_base", (3.0, 2.1, 0.08), loc=(-4.4, 2.6, 0.04), rot=(0, 0, 0.18), bevel=0.04, m=M["alu"])
lap_l = box("laptop_lid", (3.0, 2.1, 0.06), loc=(-4.4, 2.6, 0.11), rot=(0, 0, 0.18), bevel=0.04, m=M["alu"])
note = box("notepad", (1.6, 2.1, 0.08), loc=(ST[0], -0.3, 0.04), rot=(0, 0, -0.1), bevel=0.01, m=M["paper"])
bt = bottle(M, "desk_bottle", (ST[0] + 1.25, 0.4, 0), rot_z=0.2); bt.scale = (0.42,) * 3
pn = pen(M, "desk_pen", (ST[0] - 0.1, -0.5, 0.08), rot_z=0.35); pn.scale = (0.6,) * 3
# documentation: three blank documents slide out and stack (no fake content)
docs = []
for i in range(3):
    d = box(f"doc_{i}", (1.6, 2.2, 0.03), loc=(ST[1], 0.0, 0.02 + i * 0.04), rot=(0, 0, 0.04 * i), bevel=0.004, segs=1, m=M["paper"])
    t = box(f"doc_tab_{i}", (0.28, 0.09, 0.032), loc=(ST[1] + 0.5 - i * 0.4, 1.12, 0.02 + i * 0.04), bevel=0.003, segs=1, m=M["line_soft"])
    for o in (d, t):
        z = o.location.z; y = o.location.y
        o.location = (o.location.x - 1.5, y + 2.6, z + 0.6); o.keyframe_insert("location", frame=130 + i * 14)
        o.location = (o.location.x + 1.5, y, z); o.keyframe_insert("location", frame=160 + i * 14)
# application assistance: folder closes over a stack, then a ribbon of line wraps it
fb = box("folder_base", (1.9, 2.5, 0.03), loc=(ST[2], 0.0, 0.015), bevel=0.01, m=M["leather"])
ds = doc_stack(M, "fdocs", (ST[2], 0.0, 0.03), n=2)
ds.scale = (0.95, 0.95, 1)
hinge = empty("folder_hinge", (ST[2] - 0.95, 0.0, 0.13))
lid = box("folder_lid", (1.9, 2.5, 0.03), loc=(ST[2] - 1.9, 0.0, 0.03), bevel=0.01, m=M["leather"])
parent(lid, hinge); lid.location = (-0.95, 0, 0)
hinge.rotation_euler = (0, math.radians(-4), 0); hinge.keyframe_insert("rotation_euler", frame=255)
hinge.rotation_euler = (0, math.radians(178), 0); hinge.keyframe_insert("rotation_euler", frame=300)
rib = line("ribbon", [(ST[2] - 1.0, -1.3, 0.18), (ST[2] + 1.0, -1.3, 0.18), (ST[2] + 1.0, 1.3, 0.18), (ST[2] - 1.0, 1.3, 0.18)], depth=0.018, closed=True)
rib.data.splines[0].bezier_points.foreach_set("handle_left_type", ['VECTOR'.encode()] * 0) if False else None
for bp in rib.data.splines[0].bezier_points: bp.handle_left_type = bp.handle_right_type = 'VECTOR'
draw(rib, 300, 350)
# follow-up: calendar flips a page
cal = calendar(M, "cal", (ST[3], 0.3, 0), rot_z=-0.25)
pg = bpy.data.objects["cal_page"]
pg.keyframe_insert("rotation_euler", frame=430); pg.rotation_euler = (math.radians(-95), 0, 0); pg.keyframe_insert("rotation_euler", frame=460)

# the line: runs along the desk front, stopping at each station; engraved 01-04 appear
L = line("desk_line", [(-9, -1.9, 0.02), (ST[0] - 1.0, -1.9, 0.02), (ST[1], -1.9, 0.02), (ST[2], -1.9, 0.02), (ST[3], -1.9, 0.02), (ST[3] + 1.6, -1.9, 0.02)], depth=0.02)
for f0, f1, a, b in ((5, 80, 0.0, 0.22), (125, 190, 0.22, 0.47), (245, 300, 0.47, 0.72), (385, 450, 0.72, 0.98)):
    draw(L, f0, f1, a, b)
for i, (x, f) in enumerate(zip(ST, (70, 185, 290, 445))):
    nm = emission(f"num_m_{i}", CYAN, 0.0)
    text(f"num_{i}", f"0{i + 1}", 0.32, loc=(x - 0.95, -1.55, 0.005), rot=(0, 0, 0), m=nm, align='CENTER')
    fade_emission(nm, f, f + 20, 0.0, 5.0)

# camera: desk-level lateral track, holding at each station, then pull back
tgt = empty("tgt", (ST[0], 0, 0.5))
cam = camera("CAM_S06", lens=50, fstop=2.8, focus=tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
for f, i, dx in ((1, 0, -0.6), (110, 0, 0.3), (135, 1, -0.3), (230, 1, 0.3), (255, 2, -0.3), (365, 2, 0.3), (390, 3, -0.3), (470, 3, 0.2)):
    cam.location = (ST[i] + dx - 0.4, -7.2, 1.7); cam.keyframe_insert("location", frame=f)
    tgt.location = (ST[i] + dx, 0.0, 0.5); tgt.keyframe_insert("location", frame=f)
cam.location = (0.5, -15.5, 4.8); cam.keyframe_insert("location", frame=540)
tgt.location = (0, 0.3, 0.2); tgt.keyframe_insert("location", frame=540)
cam.data.dof.aperture_fstop = 2.8; cam.data.dof.keyframe_insert("aperture_fstop", frame=470)
cam.data.dof.aperture_fstop = 9; cam.data.dof.keyframe_insert("aperture_fstop", frame=520)
bind_camera(cam, 1)

save(os.path.join(os.path.dirname(__file__), "..", "scenes", "sc06_desk.blend"))
