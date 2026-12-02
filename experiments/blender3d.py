"""TB companion, full 3D version, built and animated in Blender (3.0), rendered on the CPU (Cycles).

A man from the south of Yemen, from the owner's reference photos: masr in the T4 Kashmiri shawl (mauve-grey, dark-red
embroidery), navy shirt, striped shawl over both shoulders with white tassels, striped ma'awaz with tassels, beige
sandals. No face, on purpose. Animation: walk cycle (1-24), turn to the viewer (25-34),
wave + blink (35-74), turn back (75-84). Transparent PNG frames with a soft floor shadow.

Run: blender -b -P blender3d.py -- OUTDIR
"""
import math
import sys

import bpy

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/tb3d"


def lin(c):
    """sRGB 0-255 -> Blender linear RGBA."""
    return tuple(((v / 255) ** 2.2) for v in c) + (1.0,)


# ------------------------------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 64
sc.cycles.use_adaptive_sampling = True
sc.cycles.blur_glossy = 1.0
sc.cycles.use_denoising = False                        # the Ubuntu build's denoiser returns black
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 420, 520
sc.render.image_settings.file_format = "OPEN_EXR"        # linear light; tonemapped to PNG by exr2png.py
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"
try:                                                    # apt Blender may lack the colour config: Standard is fine
    sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "Medium High Contrast"
except TypeError:
    pass
sc.frame_start, sc.frame_end = 1, 84
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = lin((40, 48, 56))
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

MATS = {}


def mat(name, color, rough=0.55, sheen=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Sheen"].default_value = sheen
    MATS[name] = m
    return m


def plaid_mat():
    """Ma'awaz plaid: navy cloth, green bands round the body, white and red bands across."""
    m = bpy.data.materials.new("maawaz"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.8; p.inputs["Sheen"].default_value = 0.5
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    ang = N.new("ShaderNodeMath"); ang.operation = "ARCTAN2"; L.new(sep.outputs[1], ang.inputs[0]); L.new(sep.outputs[0], ang.inputs[1])

    def band(src, k, width):
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = k; L.new(src, mul.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(mul.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width; L.new(fr.outputs[0], lt.inputs[0])
        return lt.outputs[0]

    vb = band(ang.outputs[0], 2.2, 0.22)        # around the body
    hb = band(sep.outputs[2], 7.0, 0.14)        # across
    m1 = N.new("ShaderNodeMixRGB"); m1.inputs[1].default_value = lin((34, 52, 110)); m1.inputs[2].default_value = lin((40, 150, 96))
    L.new(vb, m1.inputs[0])
    m2 = N.new("ShaderNodeMixRGB"); m2.inputs[2].default_value = lin((230, 230, 218)); L.new(m1.outputs[0], m2.inputs[1]); L.new(hb, m2.inputs[0])
    both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; L.new(vb, both.inputs[0]); L.new(hb, both.inputs[1])
    m3 = N.new("ShaderNodeMixRGB"); m3.inputs[2].default_value = lin((180, 40, 44)); L.new(m2.outputs[0], m3.inputs[1]); L.new(both.outputs[0], m3.inputs[0])
    L.new(m3.outputs[0], p.inputs["Base Color"])
    return m


def checker_mat(name, a, b, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    ch = N.new("ShaderNodeTexChecker"); ch.inputs["Color1"].default_value = lin(a); ch.inputs["Color2"].default_value = lin(b)
    ch.inputs["Scale"].default_value = scale
    tc = N.new("ShaderNodeTexCoord"); m.node_tree.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.85; p.inputs["Sheen"].default_value = 0.5
    m.node_tree.links.new(ch.outputs["Color"], p.inputs["Base Color"])
    return m


def masr_mat():
    """Masr cloth: saffron yellow with red diagonal stripes and small green woven dots."""
    m = bpy.data.materials.new("masr"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.8; p.inputs["Sheen"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = 5.0
    wv.inputs["Distortion"].default_value = 1.5; L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, lin((238, 178, 36)); e[1].position, e[1].color = 0.62, lin((238, 178, 36))
    for pos, col in ((0.64, (190, 34, 40)), (0.80, (190, 34, 40)), (0.86, (250, 212, 90)), (0.93, (30, 130, 70))):
        el = e.new(pos); el.color = lin(col)
    cr.color_ramp.interpolation = "CONSTANT"
    L.new(wv.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], p.inputs["Base Color"])
    return m


def stripes_mat(name, base, bands, axis=2, rough=0.8):
    """Cloth with straight stripes: bands = [(colour, repeats per metre, width 0..1, offset 0..1)] along one axis."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = rough; p.inputs["Sheen"].default_value = 0.6
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
    prev = None
    for col, k, width, off in bands:
        mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"; mul.inputs[1].default_value = k
        mul.inputs[2].default_value = off; Lk.new(sep.outputs[axis], mul.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; Lk.new(mul.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width; Lk.new(fr.outputs[0], lt.inputs[0])
        mix = N.new("ShaderNodeMixRGB"); mix.inputs[2].default_value = lin(col); Lk.new(lt.outputs[0], mix.inputs[0])
        if prev is None:
            mix.inputs[1].default_value = lin(base)
        else:
            Lk.new(prev, mix.inputs[1])
        prev = mix.outputs[0]
    Lk.new(prev, p.inputs["Base Color"])
    return m


SKIN = mat("skin", (196, 136, 92), 0.5, 0.2)
NAVY = mat("navyshirt", (36, 54, 124), 0.7, 0.4)
BELT = mat("belt", (36, 34, 44), 0.5)
TASSEL = mat("tassel", (246, 246, 248), 0.9, 0.8)
SANDAL = mat("sandal", (196, 186, 168), 0.6)
MASR = mat("masr", (138, 116, 114), 0.85, 0.7)                 # T4 Kashmiri shawl: dusty mauve-grey
EMB = mat("embroidery", (132, 30, 44), 0.6, 0.5)                # dark-red embroidery
EMB_DARK = mat("embroidery_dark", (74, 38, 36), 0.6, 0.5)
LILAC = mat("lilac", (118, 108, 150), 0.7)
MAAWAZ = stripes_mat("maawaz", (50, 48, 62), [((156, 156, 170), 9.0, 0.10, 0.0), ((118, 108, 150), 9.0, 0.06, 0.45),
                                                ((156, 156, 170), 27.0, 0.05, 0.3)], axis=2)
SHAWL = stripes_mat("shawl", (62, 58, 76), [((104, 100, 120), 14.0, 0.18, 0.0), ((146, 144, 158), 14.0, 0.06, 0.5)], axis=0)


# ------------------------------------------------------------------------------------------ building helpers
WORLD = {}   # empty name -> world position at rest


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o)
    _parent(o, loc, parent)
    WORLD[name] = loc
    return o


def _parent(o, loc, parent):
    if parent is None:
        o.location = loc
    else:
        pl = WORLD[parent.name]
        o.parent = parent; o.location = (loc[0] - pl[0], loc[1] - pl[1], loc[2] - pl[2])


def solid(kind, name, loc, scale, material, parent, bevel=0.0, rot=(0, 0, 0), smooth=True, **kw):
    add = {"cube": bpy.ops.mesh.primitive_cube_add, "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
           "cyl": bpy.ops.mesh.primitive_cylinder_add, "cone": bpy.ops.mesh.primitive_cone_add,
           "torus": bpy.ops.mesh.primitive_torus_add}[kind]
    if kind == "sphere":
        kw.setdefault("segments", 32); kw.setdefault("ring_count", 16)
    if kind in ("cyl", "cone"):
        kw.setdefault("vertices", 40)
    add(location=(0, 0, 0), **kw)
    o = bpy.context.active_object; o.name = name
    o.scale = scale; o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "ANGLE"
    if smooth:
        bpy.ops.object.shade_smooth(); o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(40)
    o.data.materials.append(material)
    _parent(o, loc, parent)
    return o


def ribbon(name, pts, depth, material, parent, origin, extrude=0.0):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = depth; cu.bevel_resolution = 4; cu.extrude = extrude
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    o.data.materials.append(material)
    _parent(o, origin, parent)
    return o


# ------------------------------------------------------------------------------------------ the character (front = -Y)
root = empty("root", (0, 0, 0))
hips = empty("hips", (0, 0, 0.95), root)
legA = empty("legA", (0.12, 0, 0.95), hips); legB = empty("legB", (-0.12, 0, 0.95), hips)
for leg, x in ((legA, 0.12), (legB, -0.12)):
    solid("cyl", "shin" + leg.name, (x, 0, 0.55), (0.065, 0.065, 0.42), SKIN, leg)
    solid("sphere", "foot" + leg.name, (x, -0.07, 0.07), (0.065, 0.12, 0.04), SKIN, leg)
    solid("cube", "sandal" + leg.name, (x, -0.05, 0.025), (0.08, 0.15, 0.025), SANDAL, leg, bevel=0.02)
    solid("cube", "strap" + leg.name, (x, -0.09, 0.08), (0.075, 0.05, 0.03), SANDAL, leg, bevel=0.02)

# ma'awaz: dark with thin silver/lilac stripes, white tassels down the front edge and round the hem
skirt = empty("skirt", (0, 0, 0.95), hips)
solid("cone", "maawaz", (0, 0, 0.6), (1, 1, 1), MAAWAZ, skirt, radius1=0.36, radius2=0.29, depth=0.72)
edge = math.radians(-60)                                          # the front overlap edge, a little to one side
for k in range(9):
    z = 0.9 - k * 0.085; r = 0.29 + (0.36 - 0.29) * (0.96 - z) / 0.72 + 0.012
    solid("cone", f"edgetassel{k}", (r * math.cos(edge), r * math.sin(edge), z - 0.03), (1, 1, 1), TASSEL, skirt,
          radius1=0.022, radius2=0.004, depth=0.06)
for k in range(18):
    a = 2 * math.pi * k / 18
    solid("cone", f"hemtassel{k}", (0.365 * math.cos(a), 0.365 * math.sin(a), 0.22), (1, 1, 1), TASSEL, skirt,
          radius1=0.02, radius2=0.004, depth=0.055)
solid("cyl", "hizam", (0, 0, 0.94), (0.3, 0.285, 0.035), BELT, hips)
solid("cone", "ornament", (0.0, -0.3, 0.86), (1, 1, 1), TASSEL, hips, radius1=0.035, radius2=0.012, depth=0.1)
solid("sphere", "ornamentbead", (0.0, -0.3, 0.92), (0.022, 0.022, 0.022), LILAC, hips)

# navy shirt
torso = empty("torso", (0, 0, 1.0), hips)
solid("cube", "shirt", (0, 0, 1.23), (0.29, 0.19, 0.28), NAVY, torso, bevel=0.08)
solid("cube", "placket", (0, -0.188, 1.24), (0.02, 0.008, 0.24), mat("navydark", (24, 36, 88), 0.7), torso, bevel=0.006)
for z in (1.1, 1.2, 1.3, 1.4):
    solid("sphere", f"button{z}", (0, -0.2, z), (0.012, 0.008, 0.012), mat("button", (20, 24, 40), 0.3), torso)
solid("cube", "collarA", (0.07, -0.15, 1.5), (0.07, 0.035, 0.03), NAVY, torso, bevel=0.012, rot=(0, math.radians(22), 0))
solid("cube", "collarB", (-0.07, -0.15, 1.5), (0.07, 0.035, 0.03), NAVY, torso, bevel=0.012, rot=(0, math.radians(-22), 0))

# shawl over both shoulders: across the back, hanging down both sides of the front, tassels on every edge
solid("cube", "shawlback", (0, 0.192, 1.3), (0.27, 0.014, 0.24), SHAWL, torso, bevel=0.01)
for side in (1, -1):
    x = 0.185 * side
    solid("cube", f"shawltop{side}", (x, 0, 1.515), (0.09, 0.2, 0.016), SHAWL, torso, bevel=0.01)
    solid("cube", f"shawlfront{side}", (x, -0.196, 1.22), (0.09, 0.012, 0.3), SHAWL, torso, bevel=0.01)
    for k in range(8):                                            # outer edge tassels
        z = 1.47 - k * 0.075
        solid("sphere", f"st{side}{k}", (x + 0.095 * side, -0.205, z), (0.016, 0.016, 0.024), TASSEL, torso)
    for k in range(5):                                            # bottom fringe
        solid("cone", f"sb{side}{k}", (x - 0.072 + k * 0.036, -0.2, 0.9), (1, 1, 1), TASSEL, torso,
              radius1=0.016, radius2=0.004, depth=0.05)

armA = empty("armA", (0.37, 0, 1.44), torso); armB = empty("armB", (-0.37, 0, 1.44), torso)
for arm, x in ((armA, 0.37), (armB, -0.37)):
    solid("sphere", "shoulder" + arm.name, (x, 0, 1.44), (0.1, 0.1, 0.1), NAVY, arm)
    solid("cyl", "sleeve" + arm.name, (x, 0, 1.2), (0.085, 0.085, 0.25), NAVY, arm)
    solid("sphere", "hand" + arm.name, (x, 0, 0.9), (0.072, 0.068, 0.085), SKIN, arm)

# head with no face, on purpose
head = empty("head", (0, 0, 1.56), torso)
solid("cyl", "neck", (0, 0, 1.58), (0.085, 0.085, 0.07), SKIN, head)
solid("sphere", "face", (0, 0, 1.83), (0.25, 0.24, 0.29), SKIN, head)
for x in (0.245, -0.245):
    solid("sphere", f"ear{x}", (x, 0.02, 1.84), (0.035, 0.055, 0.065), SKIN, head)
eyes = []

# masr in the T4 shawl: mauve-grey wraps, dark-red embroidered border with loops, a paisley on the front
solid("torus", "wrap1", (0, 0, 2.0), (1, 1, 1), MASR, head, major_radius=0.265, minor_radius=0.078)
solid("torus", "wrap2", (0, 0.01, 2.09), (1, 1, 1), MASR, head, rot=(math.radians(8), 0, 0), major_radius=0.245, minor_radius=0.072)
solid("torus", "wrap3", (0, 0.0, 2.17), (1, 1, 1), MASR, head, rot=(math.radians(-6), math.radians(5), 0), major_radius=0.2, minor_radius=0.066)
solid("sphere", "crown", (0, 0, 2.17), (0.21, 0.2, 0.1), MASR, head)
solid("torus", "border", (0, 0, 1.95), (1, 1, 1), EMB, head, major_radius=0.305, minor_radius=0.024)
for k in range(30):                                               # embroidered loops along the border
    a = 2 * math.pi * k / 30
    solid("sphere", f"loop{k}", (0.338 * math.cos(a), 0.338 * math.sin(a), 1.985), (0.02, 0.02, 0.026),
          EMB if k % 2 else EMB_DARK, head)
pais = empty("paisley", (0.08, -0.31, 2.08), head)                # teardrop with a curled tip
solid("sphere", "paisleybody", (0.08, -0.316, 2.07), (0.05, 0.015, 0.04), EMB, pais, rot=(0, math.radians(30), 0))
solid("sphere", "paisleytip", (0.125, -0.31, 2.115), (0.018, 0.012, 0.018), EMB, pais)
solid("sphere", "paisleyeye", (0.075, -0.33, 2.065), (0.018, 0.006, 0.016), EMB_DARK, pais)
tail = empty("tail", (0.14, 0.22, 2.04), head)
ribbon("tailcloth", [(0, 0, 0), (0.03, 0.08, -0.15), (0.05, 0.1, -0.35), (0.06, 0.09, -0.48)], 0.012, MASR, tail,
       (0.14, 0.22, 2.04), extrude=0.05)
solid("sphere", "tailend", (0.2, 0.31, 1.56), (0.05, 0.02, 0.03), EMB, tail)

# ------------------------------------------------------------------------------------------ lights, floor, camera
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = energy; d.color = color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(d.name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = rot
    tr = o.constraints.new("TRACK_TO"); tr.target = target; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"


target = empty("target", (0, 0, 1.15))
light("AREA", (-3, -4, 5), 900, (1.0, 0.95, 0.88), 3.0)          # warm key, upper left
light("AREA", (4, -3, 2), 250, (0.75, 0.85, 1.0), 3.0)            # cool fill
light("AREA", (1.5, 4, 3), 700, (0.3, 1.0, 0.7), 1.5)             # TB-green rim from behind

bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
floor = bpy.context.active_object; floor.is_shadow_catcher = True

cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 120
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
d = (0.42, -0.86, 0.26); n = math.sqrt(sum(v * v for v in d)); dist = 10.0
cam.location = tuple(t + dist * v / n for t, v in zip((0, 0, 1.15), d))
tr = cam.constraints.new("TRACK_TO"); tr.target = target; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"


# ------------------------------------------------------------------------------------------ animation
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def key(o, path, value, f):
    setattr(o, path, value) if not isinstance(value, tuple) else None
    if isinstance(value, tuple):
        getattr(o, path)[:] = value
    o.keyframe_insert(path, frame=f)


R = math.radians
for f in range(1, 85):
    heading, leg, arm, bob, twist, tail_back, wave, blink, tilt = R(90), 0.0, 0.0, 0.0, 0.0, R(10), None, False, 0.0
    if f <= 24:                                                   # walk
        t = (f - 1) / 24; s = math.sin(2 * math.pi * t)
        leg, arm = R(20) * s, R(26) * s
        bob = 0.03 * (1 - abs(s)); twist = R(6) * s
        tail_back = R(38) + R(10) * math.sin(4 * math.pi * t)
    elif f <= 34:                                                 # turn to the viewer
        k = ease((f - 25) / 9)
        heading = R(90) * (1 - k); tail_back = R(38) * (1 - k) + R(10) * k
    elif f <= 74:                                                 # wave and blink
        heading = 0.0; g = f - 35
        up = ease(g / 6) * (1 - ease((g - 32) / 8))
        wave = up * (R(-150) + R(18) * math.sin(2 * math.pi * g / 8)) if up else 0.0
        blink = f in (50, 51, 66)
        tilt = R(7) * up
        bob = 0.008 * math.sin(2 * math.pi * g / 20)
    else:                                                         # turn back to walking direction
        k = ease((f - 75) / 9)
        heading = R(90) * k; tail_back = R(10) + R(28) * k
    key(root, "rotation_euler", (0, 0, heading), f)
    key(root, "location", (0, 0, bob), f)
    key(legA, "rotation_euler", (leg, 0, 0), f); key(legB, "rotation_euler", (-leg, 0, 0), f)
    key(skirt, "rotation_euler", (-leg * 0.35, R(3) * math.sin(leg), 0), f)
    key(armA, "rotation_euler", (-arm, wave or 0.0, 0), f); key(armB, "rotation_euler", (arm, 0, 0), f)
    key(torso, "rotation_euler", (0, 0, twist), f)
    key(head, "rotation_euler", (0, tilt, -twist * 0.6), f)
    key(tail, "rotation_euler", (tail_back, 0, 0), f)
    for e in eyes:
        key(e, "scale", (1, 1, 0.12 if blink else 1.0), f)

for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

bpy.ops.wm.save_as_mainfile(filepath=OUT.rstrip("/") + "/tb_companion.blend")
sc.render.filepath = OUT.rstrip("/") + "/frame_"
if "--still" in sys.argv:
    for f in (1, 7, 40):
        sc.frame_set(f); sc.render.filepath = OUT.rstrip("/") + f"/still_{f:03d}"; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
