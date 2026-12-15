import bpy, math, sys
from mathutils import Vector

SCENE = sys.argv[sys.argv.index('--scene') + 1] if '--scene' in sys.argv else 'studio'
SAMPLES = int(sys.argv[sys.argv.index('--samples') + 1]) if '--samples' in sys.argv else 96
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else '/tmp/render/out.png'
EXPO = float(sys.argv[sys.argv.index('--expo') + 1]) if '--expo' in sys.argv else -0.4
RES = tuple(int(v) for v in sys.argv[sys.argv.index('--res') + 1].split('x')) if '--res' in sys.argv else (1600, 900)

# ---------- reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# ---------- materials ----------
def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emis=None, estr=0.0, bump_layers=False, spec=0.5):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if coat:
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.05
    if emis:
        p.inputs['Emission Color'].default_value = (*emis, 1)
        p.inputs['Emission Strength'].default_value = estr
    if bump_layers:
        # subtle FDM layer lines along world Z + fine noise
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2*math.pi/0.0012
        nt.links.new(sep.outputs['Z'], mul.inputs[0])
        sin = nt.nodes.new('ShaderNodeMath'); sin.operation = 'SINE'
        nt.links.new(mul.outputs[0], sin.inputs[0])
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 400
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
        nt.links.new(sin.outputs[0], add.inputs[0])
        sc = nt.nodes.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 0.3
        nt.links.new(noise.outputs['Fac'], sc.inputs[0]); nt.links.new(sc.outputs[0], add.inputs[1])
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08; bump.inputs['Distance'].default_value = 0.0004
        nt.links.new(add.outputs[0], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    return m

CARAMEL = mat('caramel', (0.26, 0.105, 0.035), rough=0.55, bump_layers=True)
CREAM = mat('cream', (0.72, 0.6, 0.43), rough=0.5, bump_layers=True)
DARK = mat('darkplastic', (0.025, 0.025, 0.028), rough=0.45)
ALU = mat('alu', (0.75, 0.75, 0.77), rough=0.3, metal=1.0)
STEEL = mat('steel', (0.6, 0.6, 0.62), rough=0.25, metal=1.0)
RUBBER = mat('rubber', (0.015, 0.015, 0.015), rough=0.85)
GLASS = mat('glassblack', (0.0, 0.0, 0.0), rough=0.05, coat=1.0)
RED = mat('red', (0.6, 0.03, 0.02), rough=0.35, coat=0.6)
CARD = mat('cardboard', (0.33, 0.19, 0.08), rough=0.85)
TAPE = mat('tape', (0.55, 0.42, 0.25), rough=0.25)
LED = mat('led', (0.1, 0.5, 0.7), emis=(0.3, 0.85, 1.0), estr=6)

def eye_mat():
    m = bpy.data.materials.new('eye')
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    p.inputs['Roughness'].default_value = 0.25
    p.inputs['Coat Weight'].default_value = 0.3
    p.inputs['Coat Roughness'].default_value = 0.12
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1/0.064, 1/0.064, 1)
    mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    # location is applied after scale in Mapping (POINT): out = (in*scale)+loc
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load('/tmp/render/eye.png')
    img.extension = 'CLIP'
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    nt.links.new(img.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 5.0
    return m
EYE = eye_mat()

# ---------- helpers ----------
def smooth(o, sub=0):
    for poly in o.data.polygons:
        poly.use_smooth = True
    if sub:
        md = o.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    return o

def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def sphere(loc, scale, m, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, radius=1, location=loc)
    o = bpy.context.active_object; o.scale = scale
    return assign(smooth(o), m)

def cyl(loc, r, depth, m, rot=(0, 0, 0), verts=64, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    smooth(o)
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    return assign(o, m)

def box(loc, size, m, rot=(0, 0, 0), bevel=0.003):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3
    smooth(o)
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    return assign(o, m)

def link(p1, p2, r, m, bevel=0.0):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return cyl((p1 + p2) / 2, r, d.length, m, rot=rot, bevel=bevel)

def screw(loc, normal, r=0.0035):
    n = Vector(normal).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(n).to_euler()
    cyl(Vector(loc) + n * 0.0008, r, 0.0016, STEEL, rot=rot, verts=16)

def boolean(target, cutter, op='DIFFERENCE'):
    md = target.modifiers.new('bool', 'BOOLEAN'); md.operation = op; md.object = cutter
    md.solver = 'EXACT'
    cutter.hide_render = True; cutter.hide_viewport = True

# ---------- robot ----------
HEAD_ROT = {'carry': (math.radians(14), math.radians(-5), math.radians(12)), 'reach': (math.radians(28), math.radians(8), math.radians(22))}
def build_robot(pose='carry'):
    # omni base
    cyl((0, 0, 0.055), 0.165, 0.07, DARK, bevel=0.012)
    cyl((0, 0, 0.094), 0.15, 0.012, CARAMEL, bevel=0.004)
    cyl((0, 0, 0.055), 0.168, 0.022, RUBBER, bevel=0.006)  # bumper ring
    for i in range(3):
        a = math.radians(90 + i * 120)
        c = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.042))
        tang = Vector((-math.sin(a), math.cos(a), 0))
        rot = Vector((0, 0, 1)).rotation_difference(Vector((math.cos(a), math.sin(a), 0))).to_euler()
        cyl(c, 0.042, 0.03, ALU, rot=rot, verts=48)
        # rollers around omni wheel
        for k in range(10):
            t = k / 10 * 2 * math.pi
            radial = Vector((0, 0, 1)) * math.cos(t) + tang * math.sin(t)
            rp = c + radial * 0.042
            rr = Vector((0, 0, 1)).rotation_difference((Vector((0, 0, 1)) * -math.sin(t) + tang * math.cos(t)).normalized()).to_euler()
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=rp, rotation=rr)
            o = bpy.context.active_object; o.scale = (0.008, 0.008, 0.014)
            assign(smooth(o), RUBBER)
    # torso
    torso = sphere((0, 0, 0.225), (0.125, 0.105, 0.15), CARAMEL)
    belly = sphere((0, -0.03, 0.215), (0.095, 0.085, 0.12), CREAM)
    # cut belly to only show at front: keep belly protruding slightly
    belly.location.y = -0.032
    for zz, sc in ((0.30, (1.08, 0.91)), (0.135, (0.98, 0.83))):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.0016, major_segments=96, minor_segments=8, location=(0, 0, zz))
        t = bpy.context.active_object; t.scale = (sc[0], sc[1], 1); assign(smooth(t), DARK)
    cyl((0, -0.112, 0.27), 0.011, 0.012, RED, rot=(math.radians(90), 0, 0), verts=32, bevel=0.002)
    cyl((0, -0.105, 0.27), 0.016, 0.006, DARK, rot=(math.radians(90), 0, 0), verts=32)
    for sx in (-1, 1):
        screw((sx * 0.085, -0.085, 0.16), (sx * 0.5, -1, 0))
        screw((sx * 0.1, -0.06, 0.31), (sx * 0.6, -1, 0.4))
    # status LED strip
    box((0, -0.098, 0.115), (0.06, 0.006, 0.006), LED, bevel=0.002)
    # neck
    cyl((0, 0, 0.385), 0.034, 0.03, ALU, bevel=0.003)
    link((0, 0, 0.37), (0, 0, 0.43), 0.022, DARK)
    box((0, 0, 0.415), (0.06, 0.04, 0.03), DARK, bevel=0.004)
    cyl((0.032, 0, 0.415), 0.012, 0.01, ALU, rot=(0, math.radians(90), 0), verts=32)
    cyl((-0.032, 0, 0.415), 0.012, 0.01, ALU, rot=(0, math.radians(90), 0), verts=32)
    # head (slight tilt toward camera / object)
    hz = 0.52
    before = set(bpy.data.objects)
    head = sphere((0, 0, hz), (0.118, 0.11, 0.105), CARAMEL)
    # face plate: cream shell, intersect head-ish sphere with front region
    face = sphere((0, -0.004, hz - 0.005), (0.116, 0.112, 0.104), CREAM)
    cutter = sphere((0, -0.12, hz - 0.012), (0.095, 0.12, 0.088), CREAM, seg=48)
    boolean(face, cutter, 'INTERSECT')
    # muzzle
    sphere((0, -0.098, hz - 0.05), (0.055, 0.03, 0.032), CREAM)
    for sx in (-1, 1):
        sphere((sx * 0.009, -0.126, hz - 0.045), (0.0035, 0.002, 0.0025), DARK, seg=16)
    # mouth slot (speaker grille)
    box((0, -0.124, hz - 0.066), (0.03, 0.004, 0.004), DARK, rot=(math.radians(-25), 0, 0), bevel=0.0015)
    # eyes
    for sx in (-1, 1):
        ex, ez = sx * 0.042, hz + 0.012
        n = Vector((sx * 0.35, -1, 0.05)).normalized()
        rot = Vector((0, 0, 1)).rotation_difference(-n).to_euler()
        # bezel
        p = Vector((ex, -0.098, ez))
        cyl(p, 0.037, 0.016, DARK, rot=rot, bevel=0.002)
        # display disc (object Z = axis; object coords x,y in face plane)
        e = cyl(p + n * 0.0085, 0.031, 0.0015, EYE, rot=rot)
    # camera between/above eyes
    cn = Vector((0, -1, 0.35)).normalized()
    crot = Vector((0, 0, 1)).rotation_difference(-cn).to_euler()
    cyl((0, -0.098, hz + 0.058), 0.011, 0.012, DARK, rot=crot, bevel=0.002)
    cyl((0, -0.105, hz + 0.06), 0.006, 0.004, GLASS, rot=crot)
    # ears with mic grille
    for sx in (-1, 1):
        cyl((sx * 0.122, 0.0, hz + 0.01), 0.05, 0.026, CARAMEL, rot=(0, math.radians(90), 0), bevel=0.008)
        cyl((sx * 0.136, 0.0, hz + 0.01), 0.034, 0.004, CREAM, rot=(0, math.radians(90), 0), bevel=0.0015)
        for k in range(7):
            a = k / 7 * 2 * math.pi
            r = 0.016 if k else 0
            cyl((sx * 0.1385, math.cos(a) * r, hz + 0.01 + math.sin(a) * r), 0.0028, 0.002, DARK, rot=(0, math.radians(90), 0), verts=12)
        cyl((sx * 0.1385, 0, hz + 0.01), 0.0028, 0.002, DARK, rot=(0, math.radians(90), 0), verts=12)
    # antenna/tuft LED on top
    link((0.0, 0.02, hz + 0.1), (0.012, 0.03, hz + 0.135), 0.004, DARK)
    sphere((0.012, 0.03, hz + 0.138), (0.008, 0.008, 0.008), LED, seg=16)
    head_objs = [o for o in bpy.data.objects if o not in before and not o.hide_render]
    cutters = [o for o in bpy.data.objects if o not in before and o.hide_render]
    bpy.ops.object.empty_add(location=(0, 0, 0.43))
    piv = bpy.context.active_object
    for o in head_objs + cutters:
        o.parent = piv
        o.matrix_parent_inverse = piv.matrix_world.inverted()
    piv.rotation_euler = HEAD_ROT.get(pose, (0, 0, 0))

    # arms
    def arm(sx, S, E, W, grip_dir):
        S, E, W = Vector(S), Vector(E), Vector(W)
        # shoulder servo housing
        box(S + Vector((sx * -0.012, 0, 0)), (0.03, 0.05, 0.05), DARK, bevel=0.006)
        cyl(S + Vector((sx * 0.012, 0, 0)), 0.03, 0.022, CARAMEL, rot=(0, math.radians(90), 0), bevel=0.004)
        cyl(S + Vector((sx * 0.025, 0, 0)), 0.014, 0.006, ALU, rot=(0, math.radians(90), 0))
        S2 = S + Vector((sx * 0.03, 0, 0))
        link(S2, E, 0.021, CARAMEL, bevel=0.003)
        link(S2 + (E - S2) * 0.15, S2 + (E - S2) * 0.85, 0.0225, CREAM)
        # elbow joint
        sphere(E, (0.027, 0.027, 0.027), DARK, seg=32)
        en = (E - S2).cross(W - E).normalized()
        cyl(E, 0.018, 0.06, ALU, rot=Vector((0, 0, 1)).rotation_difference(en).to_euler(), verts=32)
        link(E, W, 0.018, CARAMEL, bevel=0.003)
        # cable
        mid = (E + W) / 2 + Vector((0, 0.012, 0.018))
        link(E + Vector((0, 0.01, 0.02)), mid, 0.0025, RUBBER)
        link(mid, W + Vector((0, 0.01, 0.015)), 0.0025, RUBBER)
        # wrist + gripper
        sphere(W, (0.021, 0.021, 0.021), DARK, seg=32)
        g = Vector(grip_dir).normalized()
        palm = W + g * 0.025
        up = Vector((0, 0, 1))
        side = g.cross(up).normalized()
        cyl(palm, 0.024, 0.03, DARK, rot=Vector((0, 0, 1)).rotation_difference(g).to_euler(), verts=32, bevel=0.004)
        base = palm + g * 0.016
        for off in (Vector(side * 0.012 + up * 0.014), Vector(side * -0.012 + up * 0.014), Vector(up * -0.016)):
            k1 = base + off
            k2 = k1 + g * 0.028 + off.normalized() * 0.004
            k3 = k2 + g * 0.022 - off.normalized() * 0.007
            link(k1, k2, 0.0058, CARAMEL)
            sphere(k2, (0.0065, 0.0065, 0.0065), ALU, seg=16)
            link(k2, k3, 0.0052, CARAMEL)
            sphere(k3, (0.0068, 0.0068, 0.0075), RUBBER, seg=16)

    if pose == 'carry':
        for sx in (-1, 1):
            arm(sx, (sx * 0.135, 0, 0.315), (sx * 0.185, -0.07, 0.22), (sx * 0.16, -0.18, 0.245), (sx * -1, -0.15, 0))
        # cardboard box held between the grippers
        bx = box((0, -0.19, 0.245), (0.13, 0.11, 0.1), CARD, bevel=0.002)
        box((0, -0.19, 0.2955), (0.13, 0.03, 0.0012), TAPE, bevel=0)
    elif pose == 'reach':
        arm(1, (0.135, 0, 0.315), (0.19, -0.09, 0.21), (0.16, -0.2, 0.11), (-0.1, -0.5, -0.85))
        arm(-1, (-0.135, 0, 0.315), (-0.19, 0.02, 0.2), (-0.21, 0.06, 0.1), (-0.2, 0.2, -1))
    return

# ---------- environment ----------
def world(color=(0.8, 0.82, 0.85), strength=0.6):
    w = bpy.data.worlds.new('w'); scn.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (*color, 1); bg.inputs['Strength'].default_value = strength

def area(loc, target, size, energy, color=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l = bpy.context.active_object; l.data.size = size; l.data.energy = energy; l.data.color = color
    d = Vector(target) - Vector(loc)
    l.rotation_euler = Vector((0, 0, -1)).rotation_difference(d.normalized()).to_euler()
    return l

def camera(loc, target, lens, fstop=None, focus=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.active_object; c.data.lens = lens
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
        c.data.dof.focus_distance = focus if focus else d.length
    scn.camera = c
    return c

if SCENE in ('studio', 'head'):
    build_robot('carry')
    # cyclorama
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    cyc = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
    import bmesh
    bm = bmesh.new()
    verts = []
    W = 6.0
    prof = []
    for i in range(41):
        t = i / 40
        # floor from y=-3 to y=1, then curve up radius 0.8, then wall up to 3
        if t < 0.5:
            y = -3 + t / 0.5 * 4.0; z = 0
        elif t < 0.75:
            a = (t - 0.5) / 0.25 * math.pi / 2
            y = 1 + math.sin(a) * 0.8; z = 0.8 - math.cos(a) * 0.8
        else:
            y = 1.8; z = 0.8 + (t - 0.75) / 0.25 * 2.5
        prof.append((y, z))
    rows = []
    for x in (-W / 2, W / 2):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new('cyc'); bm.to_mesh(me)
    o = bpy.data.objects.new('cyc', me); scn.collection.objects.link(o)
    smooth(o)
    o.data.materials.append(mat('backdrop', (0.62, 0.63, 0.65), rough=0.9))
    bpy.data.objects.remove(cyc)
    world((0.9, 0.92, 0.95), 0.25)
    area((-1.0, -1.1, 1.3), (0, 0, 0.3), 1.0, 110)          # key
    area((1.3, -0.7, 0.6), (0, 0, 0.3), 1.5, 30, (0.9, 0.95, 1))  # fill
    area((0.5, 1.0, 1.2), (0, 0, 0.45), 0.5, 90)            # rim
    area((0, -0.2, 2.2), (0, 0, 0), 2.0, 40)                # top
    if SCENE == 'studio':
        camera((0.85, -1.7, 0.62), (0.0, -0.03, 0.33), 55, fstop=8)
    else:
        camera((0.42, -0.88, 0.6), (0.0, -0.02, 0.5), 58, fstop=4, focus=0.88)
elif SCENE in ('room', 'reach'):
    build_robot('carry' if SCENE == 'room' else 'reach')
    if SCENE == 'reach':
        sphere((0.17, -0.27, 0.038), (0.03, 0.03, 0.03), mat('toy', (0.6, 0.05, 0.03), rough=0.35, coat=0.5))
    # wooden floor
    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
    fl = bpy.context.active_object
    wm = bpy.data.materials.new('wood')
    try:
        wm.use_nodes = True
    except Exception:
        pass
    nt = wm.node_tree; p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.inputs['Scale'].default_value = 1.0
    brick.inputs['Brick Width'].default_value = 1.2
    brick.inputs['Row Height'].default_value = 0.16
    brick.inputs['Mortar Size'].default_value = 0.002
    brick.inputs['Color1'].default_value = (0.30, 0.16, 0.07, 1)
    brick.inputs['Color2'].default_value = (0.38, 0.21, 0.10, 1)
    brick.inputs['Mortar'].default_value = (0.08, 0.04, 0.02, 1)
    brick.offset = 0.37
    nt.links.new(tc.outputs['Object'], brick.inputs['Vector'])
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 6; wave.inputs['Distortion'].default_value = 8
    wave.bands_direction = 'Y'
    nt.links.new(tc.outputs['Object'], wave.inputs['Vector'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.35
    nt.links.new(brick.outputs['Color'], mix.inputs[6]); nt.links.new(wave.outputs['Color'], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.2
    nt.links.new(brick.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    fl.data.materials.append(wm)
    # back wall + baseboard
    box((0, 1.4, 1.4), (8, 0.05, 2.8), mat('wall', (0.78, 0.74, 0.68), rough=0.9), bevel=0)
    box((0, 1.37, 0.05), (8, 0.02, 0.1), mat('base', (0.85, 0.84, 0.8), rough=0.5), bevel=0.002)
    # side wall with window opening (light comes through)
    box((-2.0, 0, 1.4), (0.05, 6, 2.8), mat('wall2', (0.8, 0.76, 0.7), rough=0.9), bevel=0)
    # low wooden table behind-right where the box goes
    tw = mat('tablewood', (0.2, 0.1, 0.04), rough=0.4)
    box((0.55, 0.35, 0.42), (0.7, 0.45, 0.035), tw, bevel=0.004)
    for dx in (-0.31, 0.31):
        for dy in (-0.18, 0.18):
            box((0.55 + dx, 0.35 + dy, 0.2), (0.035, 0.035, 0.4), tw, bevel=0.003)
    # pot plant on table
    cyl((0.75, 0.42, 0.5), 0.06, 0.13, mat('pot', (0.75, 0.72, 0.66), rough=0.6), bevel=0.004)
    leaf = mat('leaf', (0.05, 0.22, 0.05), rough=0.45)
    for k in range(14):
        a = k * 2.4
        L = 0.12 + (k % 4) * 0.03
        base = Vector((0.75, 0.42, 0.56))
        tip = base + Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, L))
        link(base, tip, 0.003, leaf)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=tip)
        o = bpy.context.active_object; o.scale = (0.035, 0.012, 0.05)
        o.rotation_euler = (0.4, 0, a); assign(smooth(o), leaf)
    # rug
    box((-0.2, -0.2, 0.004), (1.6, 1.1, 0.008), mat('rug', (0.28, 0.25, 0.21), rough=1.0), bevel=0.003)
    # sofa hint at left back
    sofa = mat('sofa', (0.22, 0.28, 0.33), rough=0.9)
    box((-1.2, 1.0, 0.22), (1.6, 0.6, 0.36), sofa, bevel=0.06)
    box((-1.2, 1.25, 0.5), (1.6, 0.18, 0.5), sofa, bevel=0.06)
    world((0.85, 0.9, 1.0), 0.35)
    # window light (sun + big area from left)
    bpy.ops.object.light_add(type='SUN', location=(0, 0, 3))
    sun = bpy.context.active_object; sun.data.energy = 3.5; sun.data.angle = math.radians(3)
    sun.data.color = (1.0, 0.92, 0.8)
    sun.rotation_euler = Vector((0, 0, -1)).rotation_difference(Vector((1.0, 0.35, -0.55)).normalized()).to_euler()
    area((-1.9, -0.2, 1.2), (0, 0, 0.3), 1.8, 350, (1, 0.95, 0.88))
    area((0.8, -1.6, 1.4), (0, 0, 0.3), 1.5, 80, (0.9, 0.95, 1))
    # wall needs a hole for the sun: just hide side wall from camera rays is complex; remove side wall instead
    for o in list(scn.objects):
        if o.data and hasattr(o.data, 'materials') and o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'wall2':
            bpy.data.objects.remove(o)
    camera((0.95, -1.55, 0.36), (0.18, 0.1, 0.31), 42, fstop=2.8, focus=1.62)

# ---------- render ----------
r = scn.render
r.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
try:
    scn.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scn.cycles.max_bounces = 8
r.resolution_x, r.resolution_y = RES
r.resolution_percentage = 100
r.filepath = OUT
r.image_settings.file_format = 'PNG'
try:
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scn.render.threads_mode = 'AUTO'
scn.view_settings.exposure = EXPO
bpy.ops.render.render(write_still=True)
print('RENDERED', OUT)
