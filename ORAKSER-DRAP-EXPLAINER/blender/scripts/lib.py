"""Shared toolkit for every Orakser scene: render settings, materials, the cyan line, lights, cameras, modelling helpers.
Blender 4.0 (EEVEE legacy). Scenes are built in 'studio units' (a capsule is ~2 units long) so shadows and DOF behave."""
import bpy, bmesh, math, random
from mathutils import Vector

FPS = 30
CYAN = (0.022, 0.40, 0.75, 1)       # #25A9E0 in linear
RED = (0.84, 0.012, 0.018, 1)       # #EC1C24 in linear
NAVY = (0.0035, 0.0085, 0.020, 1)
WHITE = (0.90, 0.92, 0.94, 1)


# ---------------------------------------------------------------- scene / render
def new_scene(frames, res=(1920, 1080)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, frames
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    try:
        s.render.engine = 'BLENDER_EEVEE'
    except TypeError as e:
        print(e)
    e = s.eevee
    e.taa_render_samples = 24
    e.use_gtao = True; e.gtao_distance = 1.5; e.gtao_factor = 1.0
    e.use_ssr = True; e.use_ssr_refraction = True; e.ssr_quality = 0.5; e.use_ssr_halfres = True
    e.use_bloom = True; e.bloom_threshold = 1.2; e.bloom_intensity = 0.06; e.bloom_radius = 5.0
    e.bloom_color = (0.6, 0.85, 1.0)
    e.use_soft_shadows = True; e.shadow_cube_size = '1024'; e.shadow_cascade_size = '2048'
    e.use_motion_blur = False
    s.render.film_transparent = False
    vs = s.view_settings
    for view in ("AgX", "Filmic"):
        try:
            vs.view_transform = view; break
        except TypeError:
            pass
    for look in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            vs.look = look; break
        except TypeError:
            pass
    vs.exposure = 0.0
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    w = bpy.data.worlds.new("World"); s.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = NAVY; bg.inputs[1].default_value = 1.0
    return s


# ---------------------------------------------------------------- materials
def _principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def _set(b, key, val):
    if key in b.inputs:
        b.inputs[key].default_value = val

def mat(name, color, rough=0.4, metal=0.0, coat=0.0, trans=0.0, ior=1.45, emit=None, emit_str=0.0, alpha=1.0, sss=0.0):
    m, b = _principled(name)
    _set(b, "Base Color", color); _set(b, "Roughness", rough); _set(b, "Metallic", metal)
    _set(b, "Coat Weight", coat); _set(b, "Transmission Weight", trans); _set(b, "IOR", ior)
    _set(b, "Subsurface Weight", sss)
    if emit:
        _set(b, "Emission Color", emit); _set(b, "Emission Strength", emit_str)
    if trans > 0:
        m.use_screen_refraction = True; m.blend_method = 'HASHED'; m.shadow_method = 'HASHED'
    if alpha < 1:
        _set(b, "Alpha", alpha); m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    return m

def emission(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = color; em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], o.inputs[0])
    return m

def library():
    """Named material set shared by all scenes (one visual language)."""
    return dict(
        floor=mat("floor_navy_gloss", (0.006, 0.014, 0.03, 1), rough=0.18, coat=0.3),
        wall=mat("wall_navy_matte", (0.022, 0.045, 0.085, 1), rough=0.8),
        plinth=mat("plinth_navy", (0.012, 0.026, 0.055, 1), rough=0.55),
        stone=mat("stone_white", (0.72, 0.75, 0.78, 1), rough=0.6),
        satin_white=mat("satin_white", (0.85, 0.87, 0.88, 1), rough=0.32, coat=0.4, sss=0.05),
        cap_cyan=mat("capsule_cyan", (0.03, 0.32, 0.62, 1), rough=0.22, coat=0.6, sss=0.15),
        alu=mat("brushed_alu", (0.80, 0.82, 0.85, 1), rough=0.28, metal=1.0),
        silver=mat("silver", (0.62, 0.66, 0.70, 1), rough=0.22, metal=1.0),
        titanium=mat("titanium", (0.55, 0.55, 0.57, 1), rough=0.35, metal=1.0),
        glass=mat("glass_clear", (0.95, 0.97, 1.0, 1), rough=0.03, trans=1.0, ior=1.5),
        frosted=mat("glass_frosted", (0.92, 0.95, 1.0, 1), rough=0.35, trans=1.0, ior=1.5),
        amber=mat("glass_amber", (0.55, 0.16, 0.02, 1), rough=0.06, trans=0.85, ior=1.5),
        rubber=mat("rubber_grey", (0.06, 0.065, 0.07, 1), rough=0.75),
        plastic=mat("abs_white", (0.82, 0.84, 0.86, 1), rough=0.38),
        screen=mat("screen_dark", (0.004, 0.006, 0.01, 1), rough=0.08, coat=1.0),
        paper=mat("paper_white", (0.86, 0.87, 0.86, 1), rough=0.9),
        card=mat("card_kraft", (0.42, 0.27, 0.14, 1), rough=0.85),
        leather=mat("leather_navy", (0.012, 0.02, 0.04, 1), rough=0.55, coat=0.2),
        walnut=mat("walnut", (0.12, 0.05, 0.022, 1), rough=0.45, coat=0.3),
        corian=mat("corian_white", (0.80, 0.80, 0.78, 1), rough=0.25),
        leaf=mat("leaf_dry", (0.10, 0.12, 0.03, 1), rough=0.7, sss=0.2),
        softgel=mat("softgel_gold", (0.6, 0.30, 0.03, 1), rough=0.08, trans=0.6, ior=1.45),
        line=emission("line_cyan", CYAN, 9.0),
        line_soft=emission("line_cyan_soft", CYAN, 3.0),
        draw_white=emission("draw_white", (1, 1, 1, 1), 2.5),
        red=mat("orakser_red", RED, rough=0.3, coat=0.5, emit=RED, emit_str=0.6),
    )


# ---------------------------------------------------------------- objects
def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o

def lathe(name, profile, segs=72, m=None, loc=(0, 0, 0)):
    """Revolve [(r, z), ...] around Z. r=0 points become poles."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(segs): bm.faces.new((a[0], b[i], b[(i + 1) % segs]))
        elif len(b) == 1:
            for i in range(segs): bm.faces.new((a[i], b[0], a[(i + 1) % segs]))
        else:
            for i in range(segs): bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; link(o); smooth(o)
    me.validate()
    bpy.context.view_layer.objects.active = o
    if m: assign(o, m)
    return o

def arc(r, z0, a0, a1, n=12, zscale=1.0):
    return [(r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z0 - zscale * r * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def box(name, size, loc=(0, 0, 0), bevel=0.02, segs=3, m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        md = o.modifiers.new("bev", 'BEVEL'); md.width = bevel; md.segments = segs; md.limit_method = 'ANGLE'
        smooth(o)
        try:
            o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(35)
        except AttributeError:
            pass
    if m: assign(o, m)
    return o

def cyl(name, r, h, loc=(0, 0, 0), m=None, segs=64, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=segs, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if bevel:
        md = o.modifiers.new("bev", 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    smooth(o)
    try:
        o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(35)
    except AttributeError:
        pass
    if m: assign(o, m)
    return o

def sphere(name, r, loc=(0, 0, 0), m=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; smooth(o)
    if m: assign(o, m)
    return o

def text(name, body, size=0.3, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), m=None, extrude=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); o.location = loc; o.rotation_euler = rot; link(o)
    if m: o.data.materials.append(m)
    return o

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.location = loc; link(o); return o

def parent(child, par):
    child.parent = par; return child


# ---------------------------------------------------------------- the line
def line(name, pts, depth=0.012, m=None, closed=False, resolution=24):
    """Smooth cyan guide line through points; animate with draw()/travel()."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = depth; cu.bevel_resolution = 4; cu.resolution_u = resolution
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); link(o)
    cu.materials.append(m or bpy.data.materials["line_cyan"])
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = 'SPLINE'
    cu.bevel_factor_end = 0.0
    return o

def poly_line(name, pts, depth=0.012, m=None):
    """Straight-segment line (for lanes and diagrams)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = depth; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    o = bpy.data.objects.new(name, cu); link(o)
    cu.materials.append(m or bpy.data.materials["line_cyan"])
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = 'SPLINE'; cu.bevel_factor_end = 0.0
    return o

def draw(o, f0, f1, start=0.0, end=1.0):
    """Line grows from 'start' to 'end' between frames f0..f1 (eased)."""
    cu = o.data
    cu.bevel_factor_end = start; cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = end; cu.keyframe_insert("bevel_factor_end", frame=f1)
    return o

def erase(o, f0, f1):
    cu = o.data
    cu.bevel_factor_start = 0; cu.keyframe_insert("bevel_factor_start", frame=f0)
    cu.bevel_factor_start = 1; cu.keyframe_insert("bevel_factor_start", frame=f1)


# ---------------------------------------------------------------- animation
def key(o, path, frame, value, interp=None):
    setattr(o, path, value) if not isinstance(value, (tuple, list, Vector)) else setattr(o, path, value)
    o.keyframe_insert(path, frame=frame)

def visible(o, f_on, f_off=None):
    """Hard show/hide for render (keyframed)."""
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
    o.hide_render = False; o.keyframe_insert("hide_render", frame=f_on)
    if f_off:
        o.hide_render = True; o.keyframe_insert("hide_render", frame=f_off)
    for fc in (o.animation_data.action.fcurves if o.animation_data else []):
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def fade_emission(m, f0, f1, s0, s1):
    em = next(n for n in m.node_tree.nodes if n.type in ('EMISSION', 'BSDF_PRINCIPLED'))
    sock = em.inputs["Strength"] if em.type == 'EMISSION' else em.inputs["Emission Strength"]
    sock.default_value = s0; sock.keyframe_insert("default_value", frame=f0)
    sock.default_value = s1; sock.keyframe_insert("default_value", frame=f1)

def light_energy(l, f0, f1, e0, e1):
    l.data.energy = e0; l.data.keyframe_insert("energy", frame=f0)
    l.data.energy = e1; l.data.keyframe_insert("energy", frame=f1)


# ---------------------------------------------------------------- lights & cameras
def area(name, loc, rot, energy, size, color=(1, 1, 1), shape='RECTANGLE', size_y=None, spec=1.0):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = color; ld.specular_factor = spec
    ld.shape = shape; ld.size = size; ld.size_y = size_y or size
    ld.use_contact_shadow = True
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; link(o)
    return o

def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def studio_rig(center=(0, 0, 0), key=600, rim=250, scale=1.0, warm=False):
    """Lighting bible: big soft key high camera-left, cool rim from behind, no fill."""
    c = Vector(center)
    k = area("Key", c + Vector((-3.5, -2.0, 5.5)) * scale, (0, 0, 0), key * scale * scale, 5 * scale,
             color=(1.0, 0.96, 0.9) if warm else (1, 1, 1))
    look_at(k, c)
    r = area("Rim", c + Vector((2.5, 4.5, 2.5)) * scale, (0, 0, 0), rim * scale * scale, 4 * scale, color=(0.75, 0.88, 1.0),
             shape='RECTANGLE', size_y=0.6 * scale)
    look_at(r, c)
    return k, r

def camera(name, lens=50, fstop=None, focus=None, clip=(0.05, 400)):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start, cd.clip_end = clip
    cd.sensor_width = 36
    o = bpy.data.objects.new(name, cd); link(o)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        if focus is not None:
            if isinstance(focus, bpy.types.Object):
                cd.dof.focus_object = focus
            else:
                cd.dof.focus_distance = focus
    return o

def cam_move(cam, target, keys):
    """keys: [(frame, (x,y,z)), ...]; camera always tracks 'target' (an Empty, which can itself be keyed)."""
    c = cam.constraints.new('TRACK_TO'); c.target = target; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    for f, p in keys:
        cam.location = p; cam.keyframe_insert("location", frame=f)
    return cam

def bind_camera(cam, frame):
    s = bpy.context.scene
    mk = s.timeline_markers.new(cam.name, frame=frame); mk.camera = cam
    if frame <= 1:
        s.camera = cam

def ease_all(interp='BEZIER', easing='AUTO'):
    for a in bpy.data.actions:
        for fc in a.fcurves:
            if fc.data_path == "hide_render":
                continue
            for k in fc.keyframe_points:
                k.interpolation = interp
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'


def save(path):
    ease_all()
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("SAVED", path)
