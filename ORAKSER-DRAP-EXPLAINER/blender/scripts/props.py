"""Reusable hero props (original, generic designs). Each builder returns a root Empty; the object rests on z=0 of the root."""
import bpy, math, os, random
from lib import *

TEX = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "textures")


def img_mat(name, file, rough=0.45, emit=0.0, coat=0.2):
    m, b = bpy.data.materials.new(name), None
    m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(os.path.join(TEX, file)))
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value = coat
    if emit:
        nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def screen_plane(name, w, h, loc, rot, m):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    o = bpy.data.objects.new(name, me); link(o); o.location = loc; o.rotation_euler = rot; assign(o, m)
    return o


def _root(name, loc, rot_z=0.0):
    r = empty(name, loc); r.rotation_euler = (0, 0, rot_z); return r


def _band(name, r, z0, z1, m, segs=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, vertices=segs, location=(0, 0, (z0 + z1) / 2), end_fill_type='NOTHING')
    o = bpy.context.object; o.name = name; smooth(o); assign(o, m)
    o.rotation_euler = (0, 0, math.radians(12))  # label centre faces -Y (camera side), measured
    return o


def capsule(M, name="capsule", loc=(0, 0, 0), scale=1.0):
    R, Rc, T = 0.5, 0.525, 0.025
    bp = arc(R, -0.55, 0, 90, 16) + [(R, 0.45), (R - T, 0.45)] + list(reversed(arc(R - T, -0.55, 0, 90, 16)))
    cp = [(0, 0.55 + Rc)] + [(Rc * math.sin(math.radians(a)), 0.55 + Rc * math.cos(math.radians(a))) for a in range(6, 91, 6)]
    cp += [(Rc, -0.15), (Rc - T, -0.15), (Rc - T, 0.55)] + [((Rc - T) * math.sin(math.radians(a)), 0.55 + (Rc - T) * math.cos(math.radians(a))) for a in range(90, -1, -6)]
    root = _root(name, loc)
    b = lathe(name + "_body", bp, m=M["cap_cyan"]); c = lathe(name + "_cap", cp, m=M["satin_white"])
    for o in (b, c): parent(o, root)
    root.scale = (scale,) * 3
    return root, b, c


def bottle(M, name="bottle", loc=(0, 0, 0), rot_z=0.0, label=True):
    """Amber 60 ml-style bottle, ~3.1 units tall."""
    root = _root(name, loc, rot_z)
    prof = [(0, 0.0), (0.78, 0.0), (0.88, 0.06), (0.9, 0.18), (0.9, 2.05), (0.86, 2.25), (0.7, 2.45), (0.5, 2.55), (0.46, 2.62), (0.46, 2.82), (0.5, 2.84), (0.5, 2.9),
            (0.42, 2.9), (0.40, 2.6), (0.82, 2.2), (0.84, 0.2), (0.7, 0.08), (0, 0.08)]
    g = lathe(name + "_glass", prof, m=M["amber"]); parent(g, root)
    cap = cyl(name + "_cap", 0.56, 0.5, loc=(0, 0, 3.08), m=M["satin_white"], segs=96, bevel=0.04); parent(cap, root)
    # ribbing
    for i in range(48):
        a = 2 * math.pi * i / 48
        rb = box(f"{name}_rib{i}", (0.03, 0.03, 0.42), loc=(0.565 * math.cos(a), 0.565 * math.sin(a), 3.08), bevel=0, m=M["satin_white"]); parent(rb, root)
    if label:
        lb = _band(name + "_label", 0.905, 0.55, 1.95, img_mat(name + "_labelmat", "label_bottle.png", rough=0.55)); parent(lb, root)
    return root


def blister(M, name="blister", loc=(0, 0, 0), rot=(0, 0, 0), n=(5, 2)):
    root = _root(name, loc); root.rotation_euler = rot
    w, h = 0.55 * n[0] + 0.3, 0.6 * n[1] + 0.3
    foil = box(name + "_foil", (w, h, 0.04), loc=(0, 0, 0.02), bevel=0.01, m=M["silver"]); parent(foil, root)
    for i in range(n[0]):
        for j in range(n[1]):
            x = -w / 2 + 0.3 + 0.55 * i + 0.12; y = -h / 2 + 0.3 + 0.6 * j + 0.15
            dome = sphere(f"{name}_d{i}{j}", 0.24, loc=(x, y, 0.04), m=M["glass"]); dome.scale = (1, 1, 0.45); parent(dome, root)
            tab = sphere(f"{name}_t{i}{j}", 0.19, loc=(x, y, 0.08), m=M["satin_white"]); tab.scale = (1, 1, 0.38); parent(tab, root)
    return root


def vial(M, name="vial", loc=(0, 0, 0), rot_z=0.0, label=True):
    root = _root(name, loc, rot_z)
    prof = [(0, 0), (0.42, 0), (0.46, 0.05), (0.46, 1.25), (0.38, 1.38), (0.25, 1.45), (0.25, 1.55), (0.3, 1.58), (0.3, 1.66), (0.22, 1.66), (0.2, 1.4), (0.4, 1.22), (0.41, 0.06), (0, 0.06)]
    g = lathe(name + "_glass", prof, m=M["glass"]); parent(g, root)
    st = cyl(name + "_stopper", 0.27, 0.16, loc=(0, 0, 1.72), m=M["rubber"]); parent(st, root)
    cr = cyl(name + "_crimp", 0.315, 0.16, loc=(0, 0, 1.64), m=M["alu"], bevel=0.02); parent(cr, root)
    lm = bpy.data.materials.get("vial_liquid") or mat("vial_liquid", (0.75, 0.88, 0.95, 1), rough=0.1, trans=0.5, ior=1.33, emit=(0.4, 0.7, 0.9, 1), emit_str=0.15)
    liq = cyl(name + "_liquid", 0.39, 0.9, loc=(0, 0, 0.52), m=lm); parent(liq, root)
    if label:
        lb = _band(name + "_label", 0.465, 0.35, 0.95, img_mat(name + "_lm", "label_vial.png", rough=0.5)); parent(lb, root)
    return root


def dropper(M, name="dropper", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    prof = [(0, 0), (0.6, 0), (0.66, 0.06), (0.66, 1.6), (0.55, 1.8), (0.3, 1.9), (0.3, 2.05), (0.26, 2.05), (0.26, 1.9), (0.6, 1.6), (0.6, 0.08), (0, 0.08)]
    g = lathe(name + "_glass", prof, m=M["frosted"]); parent(g, root)
    collar = cyl(name + "_collar", 0.34, 0.35, loc=(0, 0, 2.2), m=M["leather"], bevel=0.03); parent(collar, root)
    bulb = sphere(name + "_bulb", 0.27, loc=(0, 0, 2.62), m=M["rubber"]); bulb.scale = (1, 1, 1.5); parent(bulb, root)
    lb = _band(name + "_label", 0.665, 0.35, 1.3, img_mat(name + "_lm", "label_dropper.png", rough=0.7, coat=0)); parent(lb, root)
    return root


def carton(M, name="carton", loc=(0, 0, 0), rot_z=0.0, size=(1.3, 0.75, 2.0)):
    root = _root(name, loc, rot_z)
    b = box(name + "_box", size, loc=(0, 0, size[2] / 2), bevel=0.012, segs=2, m=M["card"]); parent(b, root)
    front = bpy.data.meshes.new(name + "_front")
    w, h = size[0] * 0.98, size[2] * 0.98
    front.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
    uv = front.uv_layers.new();
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    fo = bpy.data.objects.new(name + "_frontface", front); link(fo); fo.location = (0, -size[1] / 2 - 0.002, size[2] * 0.01)
    assign(fo, img_mat(name + "_fm", "carton_front.png", rough=0.8, coat=0)); parent(fo, root)
    return root


def softgels(M, name="softgels", loc=(0, 0, 0), n=5):
    root = _root(name, loc); random.seed(3)
    for i in range(n):
        s = sphere(f"{name}_{i}", 0.2, loc=(random.uniform(-0.6, 0.6), random.uniform(-0.4, 0.4), 0.13), m=M["softgel"])
        s.scale = (1.6, 1, 0.75); s.rotation_euler = (0, 0, random.uniform(0, 3)); parent(s, root)
    return root


def leaves(M, name="leaves", loc=(0, 0, 0), n=6):
    root = _root(name, loc); random.seed(11)
    for i in range(n):
        bpy.ops.mesh.primitive_plane_add(size=1)
        o = bpy.context.object; o.name = f"{name}_{i}"
        o.scale = (0.18, 0.5, 1); o.location = (random.uniform(-0.5, 0.5), random.uniform(-0.3, 0.3), 0.02 + i * 0.01)
        o.rotation_euler = (random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), random.uniform(0, 3.1))
        md = o.modifiers.new("sd", 'SIMPLE_DEFORM'); md.deform_method = 'BEND'; md.angle = 0.6; md.deform_axis = 'Y'
        sub = o.modifiers.new("sub", 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
        assign(o, M["leaf"]); parent(o, root)
    return root


def oximeter(M, name="oximeter", loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    root = _root(name, loc, rot_z)
    body = box(name + "_body", (1.0, 1.6, 0.9), loc=(0, 0, 0.45), bevel=0.32, segs=6, m=M["plastic"]); parent(body, root)
    clip = box(name + "_clip", (0.9, 1.3, 0.25), loc=(0, 0.05, 0.98), bevel=0.11, segs=4, m=M["rubber"]); parent(clip, root)
    scr = screen_plane(name + "_screen", 0.62, 0.42, (0, -0.25, 0.902), (0, 0, 0), img_mat(name + "_sm", "screen_wave.png", rough=0.1, emit=1.6)); parent(scr, root)
    root.scale = (scale,) * 3
    return root


def thermometer(M, name="thermo", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    b = box(name + "_body", (0.32, 2.4, 0.18), loc=(0, 0, 0.09), bevel=0.08, segs=5, m=M["plastic"]); parent(b, root)
    tip = cyl(name + "_tip", 0.05, 0.5, loc=(0, -1.4, 0.09), rot=(math.radians(90), 0, 0), m=M["silver"]); parent(tip, root)
    scr = box(name + "_scr", (0.2, 0.45, 0.01), loc=(0, 0.45, 0.185), bevel=0.02, m=M["screen"]); parent(scr, root)
    return root


def monitor(M, name="monitor", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    b = box(name + "_body", (2.6, 0.7, 1.9), loc=(0, 0, 1.05), bevel=0.15, segs=5, m=M["plastic"]); parent(b, root)
    bezel = box(name + "_bezel", (2.2, 0.05, 1.45), loc=(0, -0.36, 1.12), bevel=0.06, m=M["screen"]); parent(bezel, root)
    scr = screen_plane(name + "_scr", 2.05, 1.25, (0, -0.392, 1.12), (math.radians(90), 0, 0), img_mat(name + "_sm", "screen_wave.png", rough=0.08, emit=1.8)); parent(scr, root)
    foot = box(name + "_foot", (1.6, 0.9, 0.12), loc=(0, 0, 0.06), bevel=0.05, m=M["rubber"]); parent(foot, root)
    return root


def pump(M, name="pump", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    b = box(name + "_body", (1.5, 1.1, 2.2), loc=(0, 0, 1.1), bevel=0.18, segs=5, m=M["plastic"]); parent(b, root)
    door = box(name + "_door", (1.1, 0.06, 1.0), loc=(0, -0.56, 0.75), bevel=0.05, m=M["glass"]); parent(door, root)
    scr = screen_plane(name + "_scr", 1.0, 0.5, (0, -0.562, 1.7), (math.radians(90), 0, 0), img_mat(name + "_sm", "screen_wave.png", rough=0.08, emit=1.4)); parent(scr, root)
    for i, x in enumerate((-0.35, 0, 0.35)):
        bt = cyl(f"{name}_btn{i}", 0.09, 0.05, loc=(x, -0.57, 1.3), rot=(math.radians(90), 0, 0), m=M["line_soft"]); parent(bt, root)
    return root


def implant(M, name="implant", loc=(0, 0, 0)):
    """Abstract titanium device form (no real product)."""
    root = _root(name, loc)
    b = box(name + "_body", (1.2, 0.35, 1.5), loc=(0, 0, 0.9), bevel=0.17, segs=8, m=M["titanium"]); parent(b, root)
    hd = box(name + "_head", (0.7, 0.36, 0.35), loc=(0, 0, 1.8), bevel=0.1, segs=4, m=M["glass"]); parent(hd, root)
    stand = cyl(name + "_stand", 0.06, 0.25, loc=(0, 0, 0.12), m=M["silver"]); parent(stand, root)
    return root


def sealed_box(M, name="sealed", loc=(0, 0, 0)):
    root = _root(name, loc)
    b = box(name + "_b", (1.5, 1.5, 1.5), loc=(0, 0, 0.75), bevel=0.04, m=M["satin_white"]); parent(b, root)
    for z in (0.75,):
        band = box(name + "_band", (1.52, 0.2, 1.52), loc=(0, 0, z), bevel=0.01, m=M["line_soft"]); parent(band, root)
    return root


def plinth(M, name, loc, size=(3, 3, 1.2), top_m=None):
    p = box(name, size, loc=(loc[0], loc[1], loc[2] + size[2] / 2), bevel=0.05, m=top_m or M["plinth"])
    return p


def dossier(M, name="dossier", loc=(0, 0, 0), rot_z=0.0, thick=0.5):
    root = _root(name, loc, rot_z)
    cv = box(name + "_cover", (1.6, 2.1, thick), loc=(0, 0, thick / 2), bevel=0.03, m=M["leather"]); parent(cv, root)
    pg = box(name + "_pages", (1.5, 2.02, thick - 0.08), loc=(0.04, 0, thick / 2), bevel=0.01, m=M["paper"]); parent(pg, root)
    sp = box(name + "_spine", (0.06, 2.12, thick + 0.01), loc=(-0.8, 0, thick / 2), bevel=0.01, m=M["line"]); parent(sp, root)
    return root


def doc_stack(M, name="docs", loc=(0, 0, 0), n=6, rot_z=0.0):
    root = _root(name, loc, rot_z); random.seed(5)
    for i in range(n):
        p = box(f"{name}_{i}", (1.6, 2.2, 0.035), loc=(random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), 0.02 + i * 0.045), bevel=0.005, segs=1, m=M["paper"])
        p.rotation_euler = (0, 0, random.uniform(-0.03, 0.03)); parent(p, root)
        if i % 2 == 1:
            tb = box(f"{name}_tab{i}", (0.25, 0.1, 0.036), loc=(0.55 - i * 0.12, 1.12, 0.02 + i * 0.045), bevel=0.005, segs=1, m=M["line_soft"]); parent(tb, root)
    return root


def facility(M, name="facility", loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    """White architectural miniature of a clean manufacturing facility."""
    root = _root(name, loc, rot_z)
    parts = [((2.6, 1.6, 0.8), (0, 0, 0.4)), ((1.2, 1.2, 1.3), (-0.8, 0.1, 0.65)), ((0.3, 0.3, 1.8), (1.0, 0.4, 0.9))]
    for i, (sz, lc) in enumerate(parts):
        b = box(f"{name}_{i}", sz, loc=lc, bevel=0.03, m=M["satin_white"]); parent(b, root)
    for i in range(6):
        w = box(f"{name}_win{i}", (0.28, 0.02, 0.16), loc=(-0.1 + i * 0.4 - 0.6, -0.81, 0.45), bevel=0, m=M["line_soft"]); parent(w, root)
    root.scale = (scale,) * 3
    return root


def container(M, name="container", loc=(0, 0, 0), rot_z=0.0, scale=1.0):
    root = _root(name, loc, rot_z)
    b = box(name + "_b", (2.4, 1.0, 1.0), loc=(0, 0, 0.5), bevel=0.02, m=mat(name + "_m", (0.02, 0.08, 0.16, 1), rough=0.45, metal=0.6)); parent(b, root)
    for i in range(14):
        r = box(f"{name}_r{i}", (0.04, 1.02, 0.92), loc=(-1.1 + i * 0.17, 0, 0.5), bevel=0, m=M["alu"]); parent(r, root)
    root.scale = (scale,) * 3
    return root


def calendar(M, name="calendar", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    base = box(name + "_base", (1.2, 0.6, 0.1), loc=(0, 0, 0.05), bevel=0.02, m=M["alu"]); parent(base, root)
    pg = box(name + "_page", (1.1, 0.04, 1.0), loc=(0, 0, 0.6), bevel=0.01, m=M["paper"]); pg.rotation_euler = (math.radians(-12), 0, 0); parent(pg, root)
    hd = box(name + "_head", (1.1, 0.08, 0.18), loc=(0, -0.05, 1.12), bevel=0.02, m=M["line_soft"]); parent(hd, root)
    return root


def pen(M, name="pen", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    b = cyl(name + "_barrel", 0.08, 1.9, loc=(0, 0, 0.08), rot=(0, math.radians(90), 0), m=M["leather"]); parent(b, root)
    c = cyl(name + "_cap", 0.085, 0.7, loc=(0.7, 0, 0.08), rot=(0, math.radians(90), 0), m=M["silver"]); parent(c, root)
    nib = cyl(name + "_nib", 0.05, 0.25, loc=(-1.05, 0, 0.08), rot=(0, math.radians(90), 0), m=mat(name + "gold", (0.8, 0.6, 0.3, 1), rough=0.2, metal=1)); parent(nib, root)
    return root


def folder(M, name="folder", loc=(0, 0, 0), rot_z=0.0):
    root = _root(name, loc, rot_z)
    a = box(name + "_back", (2.0, 2.6, 0.04), loc=(0, 0, 0.02), bevel=0.01, m=M["leather"]); parent(a, root)
    return root
