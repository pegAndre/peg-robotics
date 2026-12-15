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

# ---------- robot v3: slim sturdy torso, bigger limbs, 3 faces ----------
from mathutils import Matrix
import bmesh
FACE = sys.argv[sys.argv.index('--face') + 1] if '--face' in sys.argv else 'A'
PICK_TIP = [None]

def catmull(pts, n):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out

def rbox(loc, size, m, taper=(1, 1), bevel=0.02, segs=5):
    """rounded box; taper scales bottom face (x, y)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    for v in o.data.vertices:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
        if v.co.z < 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = segs
    smooth(o)
    return assign(o, m)

K = 1.25  # limb thickness factor

def arm(sx, S, E, W, grip_dir, s=1.0):
    S, E, W = Vector(S), Vector(E), Vector(W)
    box(S + Vector((sx * -0.01, 0, 0)), (0.03, 0.046, 0.046), DARK, bevel=0.006)
    cyl(S + Vector((sx * 0.012, 0, 0)), 0.027, 0.022, CARAMEL, rot=(0, math.radians(90), 0), bevel=0.004)
    cyl(S + Vector((sx * 0.024, 0, 0)), 0.012, 0.006, ALU, rot=(0, math.radians(90), 0))
    S2 = S + Vector((sx * 0.026, 0, 0))
    link(S2, E, 0.015 * K, CARAMEL, bevel=0.002)
    link(S2 + (E - S2) * 0.18, S2 + (E - S2) * 0.8, 0.0162 * K, CREAM)
    sphere(E, (0.019 * K, 0.019 * K, 0.019 * K), DARK, seg=32)
    en = (E - S2).cross(W - E)
    en = en.normalized() if en.length > 1e-6 else Vector((1, 0, 0))
    cyl(E, 0.013 * K, 0.05, ALU, rot=Vector((0, 0, 1)).rotation_difference(en).to_euler(), verts=32)
    link(E, W, 0.013 * K, CARAMEL, bevel=0.002)
    link(E + (W - E) * 0.2, E + (W - E) * 0.75, 0.0142 * K, CREAM)
    mid = (E + W) / 2 + Vector((0, 0.012, 0.014))
    link(E + Vector((0, 0.01, 0.016)), mid, 0.0024, RUBBER)
    link(mid, W + Vector((0, 0.01, 0.012)), 0.0024, RUBBER)
    sphere(W, (0.016 * K, 0.016 * K, 0.016 * K), DARK, seg=32)
    g = Vector(grip_dir).normalized()
    palm = W + g * 0.026
    up = Vector((0, 0, 1)) if abs(g.z) < 0.8 else Vector((0, 1, 0))
    side = g.cross(up).normalized(); up = side.cross(g).normalized() * -1
    cyl(palm, 0.024, 0.03, DARK, rot=Vector((0, 0, 1)).rotation_difference(g).to_euler(), verts=32, bevel=0.004)
    base = palm + g * 0.016
    for off in (side * 0.0125 + up * 0.014, side * -0.0125 + up * 0.014, up * -0.016):
        off = Vector(off)
        k1 = base + off
        k2 = k1 + g * 0.03 + off.normalized() * 0.004
        k3 = k2 + g * 0.022 - off.normalized() * 0.007
        link(k1, k2, 0.006, CARAMEL)
        sphere(k2, (0.0068, 0.0068, 0.0068), ALU, seg=16)
        link(k2, k3, 0.0055, CARAMEL)
        sphere(k3, (0.0072, 0.0072, 0.008), RUBBER, seg=16)

def leg(sx, H, Kn, A, foot_pitch=0.0):
    H, Kn, A = Vector(H), Vector(Kn), Vector(A)
    box(H + Vector((0, 0, 0.014)), (0.04, 0.05, 0.04), DARK, bevel=0.006)
    cyl(H + Vector((sx * 0.024, 0, 0)), 0.025, 0.014, CARAMEL, rot=(0, math.radians(90), 0), bevel=0.003)
    cyl(H + Vector((sx * 0.032, 0, 0)), 0.011, 0.005, ALU, rot=(0, math.radians(90), 0))
    link(H, Kn, 0.018 * K, CARAMEL, bevel=0.002)
    link(H + (Kn - H) * 0.2, H + (Kn - H) * 0.78, 0.0195 * K, CREAM)
    sphere(Kn, (0.021 * K, 0.021 * K, 0.021 * K), DARK, seg=32)
    cyl(Kn, 0.017, 0.06, ALU, rot=(0, math.radians(90), 0), verts=32)
    link(Kn, A, 0.015 * K, CARAMEL, bevel=0.002)
    link(Kn + (A - Kn) * 0.25, Kn + (A - Kn) * 0.7, 0.0165 * K, CREAM)
    mid = (Kn + A) / 2 + Vector((0, 0.02, 0))
    link(Kn + Vector((0, 0.017, 0.01)), mid, 0.0025, RUBBER)
    link(mid, A + Vector((0, 0.015, 0.012)), 0.0025, RUBBER)
    sphere(A, (0.017 * K, 0.017 * K, 0.017 * K), DARK, seg=32)
    cyl(A, 0.013, 0.05, ALU, rot=(0, math.radians(90), 0), verts=32)
    fc = A + Vector((0, -0.02, -0.032))
    box(fc, (0.06, 0.115, 0.024), CREAM, rot=(foot_pitch, 0, 0), bevel=0.009)
    box(fc + Vector((0, 0, -0.013)), (0.062, 0.117, 0.006), RUBBER, rot=(foot_pitch, 0, 0), bevel=0.002)
    for tx in (-0.015, 0.015):
        tp = fc + Vector((tx, -0.064 * math.cos(foot_pitch), -0.004 - 0.064 * math.sin(foot_pitch)))
        sphere(tp, (0.013, 0.015, 0.01), CARAMEL, seg=24)

# ----- heads (built at pivot (0,0,0.43), centre hz=0.52, then scaled) -----
def head_shell(hz):
    sphere((0, 0, hz), (0.118, 0.11, 0.105), CARAMEL)
    for sx in (-1, 1):
        cyl((sx * 0.122, 0.0, hz + 0.01), 0.05, 0.026, CARAMEL, rot=(0, math.radians(90), 0), bevel=0.008)
        cyl((sx * 0.136, 0.0, hz + 0.01), 0.034, 0.004, CREAM, rot=(0, math.radians(90), 0), bevel=0.0015)
        for k in range(8):
            a = k / 7 * 2 * math.pi
            r = 0.016 if k < 7 else 0
            cyl((sx * 0.1385, math.cos(a) * r, hz + 0.01 + math.sin(a) * r), 0.0028, 0.002, DARK, rot=(0, math.radians(90), 0), verts=12)
    link((0.0, 0.02, hz + 0.1), (0.012, 0.03, hz + 0.135), 0.004, DARK)
    sphere((0.012, 0.03, hz + 0.138), (0.008, 0.008, 0.008), LED, seg=16)

def face_plate(hz, cut_scale=(0.095, 0.12, 0.088), cut_z=-0.012):
    face = sphere((0, -0.004, hz - 0.005), (0.116, 0.112, 0.104), CREAM)
    cutter = sphere((0, -0.12, hz + cut_z), cut_scale, CREAM, seg=48)
    boolean(face, cutter, 'INTERSECT')
    return face

def eye_display(p, n, r):
    rot = Vector((0, 0, 1)).rotation_difference(-n).to_euler()
    cyl(p, r + 0.005, 0.016, DARK, rot=rot, bevel=0.002)
    e = cyl(p + n * 0.0085, r, 0.0015, EYE, rot=rot)
    return e

def head_A(hz):
    """visor: one wide curved display band"""
    head_shell(hz)
    face_plate(hz, (0.1, 0.12, 0.095), -0.02)
    visor = sphere((0, -0.006, hz + 0.003), (0.121, 0.114, 0.107), GLASS)
    cut = rbox((0, -0.11, hz + 0.018), (0.19, 0.12, 0.058), GLASS, bevel=0.025)
    boolean(visor, cut, 'INTERSECT')
    for sx in (-1, 1):
        n = Vector((sx * 0.33, -1, 0.12)).normalized()
        c = Vector((sx * 0.04, -0.1135 + 0.0, hz + 0.02))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=c)
        o = bpy.context.active_object; o.scale = (0.013, 0.003, 0.017)
        o.rotation_euler = Vector((0, -1, 0)).rotation_difference(n).to_euler()
        assign(smooth(o), VISOR_EYE)
    cyl((0, -0.118, hz + 0.022), 0.006, 0.003, mat('lens', (0.05, 0.08, 0.12), rough=0.05, coat=1.0), rot=(math.radians(90), 0, 0))
    sphere((0, -0.098, hz - 0.052), (0.05, 0.028, 0.028), CREAM)
    for sx in (-1, 1):
        sphere((sx * 0.009, -0.124, hz - 0.046), (0.0035, 0.002, 0.0025), DARK, seg=16)
    for k in range(5):
        cyl(((k - 2) * 0.007, -0.122, hz - 0.068), 0.0018, 0.004, DARK, rot=(math.radians(70), 0, 0), verts=12)

def head_B(hz):
    """chimp: brow ridge, recessed small eyes, big muzzle with mouth"""
    head_shell(hz)
    face_plate(hz, (0.098, 0.12, 0.092), -0.018)
    # brow ridge
    sphere((0, -0.092, hz + 0.05), (0.08, 0.024, 0.013), CARAMEL)
    for sx in (-1, 1):
        n = Vector((sx * 0.3, -1, 0.0)).normalized()
        sphere((sx * 0.038, -0.095, hz + 0.016), (0.029, 0.012, 0.026), DARK)  # socket
        eye_display(Vector((sx * 0.038, -0.1, hz + 0.016)), n, 0.02)
    cyl((0, -0.116, hz + 0.058), 0.007, 0.01, DARK, rot=(math.radians(80), 0, 0), bevel=0.0015)
    cyl((0, -0.121, hz + 0.059), 0.0045, 0.003, mat('lens', (0.05, 0.08, 0.12), rough=0.05, coat=1.0), rot=(math.radians(80), 0, 0))
    # muzzle
    sphere((0, -0.1, hz - 0.045), (0.062, 0.045, 0.04), CREAM)
    for sx in (-1, 1):
        sphere((sx * 0.011, -0.142, hz - 0.03), (0.005, 0.003, 0.0035), DARK, seg=16)
    # mouth: dark curved slot
    for k in range(9):
        x = (k - 4) * 0.007
        z = hz - 0.062 + (x * x) * 3.0
        sphere((x, -0.1425 + abs(x) * 0.45, z), (0.0045, 0.003, 0.0028), DARK, seg=12)

def head_C(hz):
    """stereo camera eyes with animated LED iris rings"""
    head_shell(hz)
    face_plate(hz, (0.096, 0.12, 0.09), -0.014)
    lens_glass = mat('lensglass', (0.02, 0.03, 0.05), rough=0.02, coat=1.0)
    for sx in (-1, 1):
        n = Vector((sx * 0.33, -1, 0.05)).normalized()
        rot = Vector((0, 0, 1)).rotation_difference(-n).to_euler()
        p = Vector((sx * 0.042, -0.1, hz + 0.012))
        cyl(p, 0.033, 0.02, ALU, rot=rot, bevel=0.003)
        cyl(p + n * 0.011, 0.027, 0.004, DARK, rot=rot)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0225, minor_radius=0.003, major_segments=64, minor_segments=8, location=p + n * 0.0135)
        t = bpy.context.active_object; t.rotation_euler = rot; assign(smooth(t), RING)
        cyl(p + n * 0.012, 0.017, 0.006, DARK, rot=rot)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.016, location=p + n * 0.012)
        g = bpy.context.active_object; g.scale = (1, 1, 0.55); g.rotation_euler = rot; assign(smooth(g), lens_glass)
    sphere((0, -0.098, hz - 0.052), (0.052, 0.03, 0.03), CREAM)
    for sx in (-1, 1):
        sphere((sx * 0.009, -0.126, hz - 0.046), (0.0035, 0.002, 0.0025), DARK, seg=16)
    for r_, nn in ((0, 1), (0.007, 6)):
        for k in range(nn):
            a = k / nn * 2 * math.pi
            cyl((math.cos(a) * r_, -0.125, hz - 0.068 + math.sin(a) * r_ * 0.6), 0.0016, 0.004, DARK, rot=(math.radians(75), 0, 0), verts=12)

VISOR_EYE = mat('visoreye', (0.05, 0.3, 0.45), emis=(0.25, 0.8, 1.0), estr=2.5)
RING = mat('ring', (0.1, 0.5, 0.7), emis=(0.3, 0.85, 1.0), estr=14)
HEADS = {'A': head_A, 'B': head_B, 'C': head_C}

def build_robot(arms='relax', legs='stand', face='A', scale=0.62, head_rot=(math.radians(6), 0, math.radians(10)), offset=(0, 0, 0), yaw=0.0):
    start = set(bpy.data.objects)
    # pelvis
    rbox((0, 0, 0.255), (0.1, 0.068, 0.05), CARAMEL, taper=(0.85, 0.9), bevel=0.018)
    box((0, 0, 0.232), (0.118, 0.05, 0.026), DARK, bevel=0.006)
    # waist: thick spine + yaw ring
    link((0, 0, 0.27), (0, 0, 0.33), 0.024, DARK)
    cyl((0, 0, 0.3), 0.032, 0.016, ALU, bevel=0.002)
    # chest: slim tapered block with aluminium frame
    rbox((0, 0, 0.395), (0.128, 0.084, 0.15), CARAMEL, taper=(0.72, 0.85), bevel=0.026)
    rbox((0, -0.036, 0.4), (0.09, 0.02, 0.1), CREAM, taper=(0.8, 1), bevel=0.012)
    for sx in (-1, 1):
        link((sx * 0.066, -0.03, 0.335), (sx * 0.07, -0.03, 0.455), 0.0045, ALU)
        link((sx * 0.066, 0.03, 0.335), (sx * 0.07, 0.03, 0.455), 0.0045, ALU)
        for zz in (0.35, 0.44):
            screw((sx * 0.044, -0.046, zz), (sx * 0.2, -1, 0))
    cyl((0, -0.0475, 0.425), 0.008, 0.01, RED, rot=(math.radians(90), 0, 0), verts=32, bevel=0.0015)
    cyl((0, -0.0455, 0.425), 0.012, 0.004, DARK, rot=(math.radians(90), 0, 0), verts=32)
    box((0, -0.0465, 0.37), (0.036, 0.004, 0.005), LED, bevel=0.0015)
    rbox((0, 0.046, 0.39), (0.08, 0.016, 0.1), DARK, bevel=0.008)  # battery pack on back
    # neck
    link((0, 0, 0.465), (0, 0, 0.53), 0.018, DARK)
    cyl((0, 0, 0.475), 0.026, 0.016, ALU, bevel=0.002)
    # tail
    tp = [Vector(p) for p in ((0, 0.05, 0.25), (0, 0.11, 0.2), (0, 0.19, 0.2), (0.02, 0.24, 0.27), (0.03, 0.23, 0.35), (0.02, 0.19, 0.38), (0.01, 0.17, 0.35))]
    pts = catmull(tp, 7)
    for i, p in enumerate(pts):
        r = 0.014 - 0.0075 * i / len(pts)
        sphere(p, (r, r, r), CARAMEL if i % 3 else DARK, seg=24)
    sphere(pts[-1], (0.008, 0.008, 0.008), LED, seg=16)
    # head
    before = set(bpy.data.objects)
    HEADS[face](0.52)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.empty_add(location=(0, 0, 0.43))
    piv = bpy.context.active_object
    for o in new:
        o.parent = piv
        o.matrix_parent_inverse = piv.matrix_world.inverted()
    piv.rotation_euler = head_rot
    piv.location = (0, 0, 0.525)
    piv.scale = (0.78, 0.78, 0.78)
    M = Matrix.Identity(4)
    if legs == 'crouch':
        piv0 = Vector((0, 0, 0.225))
        M = Matrix.Translation((0, 0, -0.07)) @ Matrix.Translation(piv0) @ Matrix.Rotation(math.radians(40), 4, 'X') @ Matrix.Translation(-piv0)
        for o in [o for o in bpy.data.objects if o not in start and o.parent is None]:
            o.matrix_world = M @ o.matrix_world
    SH = {sx: M @ Vector((sx * 0.085, 0, 0.44)) for sx in (-1, 1)}
    if arms == 'pick':
        S = SH[1]; E = S + Vector((0.035, -0.06, -0.1)); W = E + Vector((-0.02, -0.04, -0.1))
        arm(1, S, E, W, (0, -0.25, -1))
        tip = W + Vector((0, -0.25, -1)).normalized() * 0.08
        sphere(tip + Vector((0, 0, -0.014)), (0.024, 0.024, 0.024), mat('toy', (0.6, 0.05, 0.03), rough=0.35, coat=0.5))
        S = SH[-1]; E = S + Vector((-0.04, 0.02, -0.095)); W = E + Vector((-0.005, 0.06, -0.07))
        arm(-1, S, E, W, (0, 0.3, -1))
    elif arms == 'relax':
        for sx in (-1, 1):
            S = SH[sx]; E = S + Vector((sx * 0.03, -0.015, -0.1)); W = E + Vector((sx * 0.0, -0.05, -0.08))
            arm(sx, S, E, W, (sx * -0.15, -0.45, -1))
    elif arms == 'carry':
        for sx in (-1, 1):
            arm(sx, SH[sx], (sx * 0.14, -0.06, 0.37), (sx * 0.15, -0.15, 0.39), (sx * -1, -0.12, 0))
        box((0, -0.16, 0.39), (0.1, 0.085, 0.08), CARD, bevel=0.002)
        box((0, -0.16, 0.4305), (0.1, 0.025, 0.0012), TAPE, bevel=0)
    else:  # swing
        arm(1, SH[1], (0.115, 0.06, 0.36), (0.12, 0.09, 0.27), (0.05, 0.35, -1))
        arm(-1, SH[-1], (-0.12, -0.07, 0.37), (-0.11, -0.15, 0.31), (0.1, -1, -0.5))
    if legs == 'crouch':
        for sx in (-1, 1):
            leg(sx, (sx * 0.06, 0, 0.155), (sx * 0.072, -0.085, 0.105), (sx * 0.066, 0.0, 0.054))
    elif legs == 'walk':
        leg(1, (0.06, 0, 0.225), (0.065, -0.085, 0.16), (0.064, -0.06, 0.08), foot_pitch=math.radians(-12))
        leg(-1, (-0.06, 0, 0.225), (-0.066, -0.005, 0.135), (-0.064, 0.055, 0.054), foot_pitch=0)
    else:
        for sx in (-1, 1):
            leg(sx, (sx * 0.06, 0, 0.225), (sx * 0.066, -0.045, 0.14), (sx * 0.064, 0.0, 0.054))
    bpy.ops.object.empty_add(location=(0, 0, 0))
    root = bpy.context.active_object
    for o in [o for o in bpy.data.objects if o not in start and o.parent is None and o is not root]:
        o.parent = root
    root.scale = (scale, scale, scale)
    root.location = offset
    root.rotation_euler = (0, 0, yaw)
    return root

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

def studio():
    # cyclorama
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    cyc = bpy.context.active_object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
    import bmesh
    bm = bmesh.new()
    verts = []
    W = 12.0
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

def room_env():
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

if SCENE == 'lineup':
    for i, f in enumerate('ABC'):
        build_robot('relax', 'stand', f, offset=((i - 1) * 0.3, 0, 0), yaw=math.radians((1 - i) * 8), head_rot=(math.radians(4), 0, math.radians(8 - (i - 1) * 6)))
    studio()
    camera((0.25, -1.75, 0.32), (0.0, 0.0, 0.215), 50, fstop=11)
elif SCENE == 'face':
    build_robot('relax', 'stand', FACE, head_rot=(math.radians(4), 0, math.radians(14)))
    studio()
    camera((0.27, -0.58, 0.38), (0.0, -0.01, 0.345), 62, fstop=4, focus=0.6)
elif SCENE == 'room':
    build_robot('carry', 'walk', FACE, head_rot=(math.radians(14), math.radians(-4), math.radians(12)))
    room_env()
    camera((0.5, -0.85, 0.21), (0.03, 0.0, 0.2), 35, fstop=2.8, focus=0.97)
elif SCENE == 'pick':
    build_robot('pick', 'crouch', FACE, head_rot=(0, 0, math.radians(8)))
    room_env()
    camera((0.42, -0.72, 0.17), (0.0, -0.05, 0.13), 40, fstop=2.8, focus=0.8)
elif SCENE == 'full':
    build_robot('swing', 'walk', FACE, head_rot=(math.radians(4), math.radians(-4), math.radians(18)))
    studio()
    camera((0.66, -1.15, 0.3), (0.01, 0.01, 0.22), 55, fstop=8)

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
