"""Abertura: o ícone Duquesa em ouro, surgindo do escuro com um feixe de luz. 30 fps, 180 quadros.

Uso (Blender 5 como módulo Python, `pip install bpy`):
  python intro.py test 180 480    # um quadro de teste (quadro 180, 480 px) em saida/test_0180.png
  python intro.py anim 1 960      # todos os quadros a partir do 1, 960 px, em saida/frames/
Depois rode ./gerar-video.sh para montar o MP4 e o quadro final.
"""
import sys, os, re, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset, srgb, metal, area
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
mode = sys.argv[1] if len(sys.argv) > 1 else 'test'      # test | anim
arg = int(sys.argv[2]) if len(sys.argv) > 2 else 150
size = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
F = 180

# ---- peças do ícone (folha e 4 estrelas), extraídas do SVG da marca com o mesmo viewBox
PECAS = os.path.join(HERE, 'pecas')
OUT = os.path.join(HERE, 'saida'); os.makedirs(OUT, exist_ok=True)
parts = {gid: os.path.join(PECAS, gid + '.svg') for gid in ('i-lv', 'i-s0', 'i-s1', 'i-s2', 'i-s3')}

sc = reset(32)
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_animated_seed = False
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, F
sc.view_settings.look = 'AgX - Medium High Contrast' if 'AgX' in sc.view_settings.view_transform else sc.view_settings.look

# world: near-black green
w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = srgb('#060c08'); bg.inputs['Strength'].default_value = 0.35

bpy.ops.preferences.addon_enable(module='io_curve_svg')
objs = {}
for gid, p in parts.items():
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=p)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']
    # the brand file draws every shape twice (fill + even-odd copy); coincident solids trap light, so keep one
    keep, seen = [], set()
    for o in new:
        key = tuple(round(v, 5) for bp in o.data.splines[0].bezier_points for v in bp.co[:2])
        if key in seen: bpy.data.objects.remove(o)
        else: seen.add(key); keep.append(o)
    objs[gid] = keep

# normalise: icon 2.0 units wide, centred at origin
allp = [bp.co.copy() for os_ in objs.values() for o in os_ for s in o.data.splines for bp in s.bezier_points]
mn = Vector((min(v.x for v in allp), min(v.y for v in allp))); mx = Vector((max(v.x for v in allp), max(v.y for v in allp)))
S = 2.0 / (mx.x - mn.x); C = (mn + mx) / 2
def tx(v): return Vector(((v.x - C.x) * S, (v.y - C.y) * S, 0))

grp = bpy.data.objects.new('G', None); sc.collection.objects.link(grp)
gold = metal('gold', 0.26)
gold.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#e9b968')

def setup(o, mat, pivot=Vector((0, 0, 0))):
    for s in o.data.splines:
        for bp in s.bezier_points:
            for a in ('co', 'handle_left', 'handle_right'):
                setattr(bp, a, tx(getattr(bp, a)) - pivot)
    d = o.data
    d.dimensions = '2D'; d.fill_mode = 'BOTH'
    d.extrude = 0.045; d.bevel_depth = 0.014; d.bevel_resolution = 5; d.resolution_u = 32
    d.materials.clear(); d.materials.append(mat)
    o.location = pivot; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    o.parent = grp

for o in objs['i-lv']: setup(o, gold)

def centre(os_):
    pts = [tx(bp.co) for o in os_ for s in o.data.splines for bp in s.bezier_points]
    return Vector((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), 0))

def kf(obj, path, frame, value, idx=None):
    if idx is None: setattr(obj, path, value); obj.keyframe_insert(path, frame=frame)
    else:
        getattr(obj, path)[idx] = value; obj.keyframe_insert(path, index=idx, frame=frame)

# sparkles: each pops in, turns a quarter, and glints
for k, gid in enumerate(('i-s0', 'i-s1', 'i-s2', 'i-s3')):
    m = metal('gold', 0.26); bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = srgb('#e9b968')
    bs.inputs['Emission Color'].default_value = srgb('#fff4d2')
    c = centre(objs[gid])
    for o in objs[gid]:
        setup(o, m, c)
        f0 = 74 + k * 11
        for f, sv, rz in ((f0, 0.0, -1.6), (f0 + 9, 1.18, -0.15), (f0 + 16, 1.0, 0.0)):
            o.scale = (sv, sv, sv); o.keyframe_insert('scale', frame=f)
            o.rotation_euler = (0, 0, rz); o.keyframe_insert('rotation_euler', frame=f)
    es = bs.inputs['Emission Strength']
    for f, v in ((f0 + 4, 0.0), (f0 + 11, 2.4), (f0 + 30, 0.0), (F, 0.0)):
        es.default_value = v; es.keyframe_insert('default_value', frame=f)

# the whole icon turns to face us
for f, ry, rx in ((1, math.radians(-42), math.radians(10)), (128, 0.0, 0.0)):
    grp.rotation_euler = (rx, ry, 0); grp.keyframe_insert('rotation_euler', frame=f)

# camera: slow push in, frame shifted so the icon sits above centre
cd = bpy.data.cameras.new('Cam'); cd.lens = 50; cd.sensor_width = 36; cd.shift_y = 0.0
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
for f, z in ((1, 5.9), (150, 4.55), (F, 4.4)):
    cam.location = (0, 0, z); cam.keyframe_insert('location', frame=f)

# backdrop: faint green glow behind the icon
pl = bpy.data.meshes.new('bd'); import bmesh
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); bm.to_mesh(pl); bm.free()
bd = bpy.data.objects.new('bd', pl); sc.collection.objects.link(bd); bd.location = (0, -0.4, -7)
mb = bpy.data.materials.new('bd'); mb.use_nodes = True; nt = mb.node_tree; n = nt.nodes
for x in list(n):
    if x.type == 'BSDF_PRINCIPLED': n.remove(x)
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.215, 0.215, 0.215)
gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
rp = n.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
e[0].position = 0.0; e[0].color = srgb('#0b1a10'); e[1].position = 0.85; e[1].color = srgb('#1a3324')
em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
nt.links.new(gr.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], em.inputs['Color'])
nt.links.new(em.outputs[0], n['Material Output'].inputs['Surface'])
pl.materials.append(mb)
bd.visible_glossy = False; bd.visible_diffuse = False; bd.visible_shadow = False

def light(loc, target, sx, sy, color, keys):
    o = area(loc, target, size=sx, size_y=sy, energy=0, color=color)
    o.visible_camera = False
    for f, v in keys:
        o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
    return o

# big gradient softbox behind the camera: every flat face (leaves and sparkles) reflects part of it,
# brighter at the top, so the gold reads as a soft vertical gradient
sb = bpy.data.meshes.new('sb'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=16); bm.to_mesh(sb); bm.free()
so = bpy.data.objects.new('softbox', sb); sc.collection.objects.link(so); so.location = (0, 0, 12.5); so.rotation_euler = (math.pi, 0, 0)
ms = bpy.data.materials.new('sb'); ms.use_nodes = True; nt = ms.node_tree; n = nt.nodes
for x in list(n):
    if x.type == 'BSDF_PRINCIPLED': n.remove(x)
tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); mr = n.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = -5; mr.inputs['From Max'].default_value = 5
mr.inputs['To Min'].default_value = 1.9; mr.inputs['To Max'].default_value = 0.1   # object is flipped: -Y local is the top
mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = srgb('#fff3e0')
nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(sx.outputs['Y'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Strength'])
nt.links.new(em.outputs[0], n['Material Output'].inputs['Surface'])
sb.materials.append(ms)
so.visible_camera = False; so.visible_shadow = False
amt = mul.inputs[1]
for f, v in ((1, 0.0), (64, 1.1), (F, 1.25)):
    amt.default_value = v; amt.keyframe_insert('default_value', frame=f)
# rims behind the icon: warm edges first, so the shape appears before the face
light((-4.5, 1.5, -2.5), (0, 0, 0), 1.2, 6, '#ffe2b0', ((1, 0), (34, 650), (F, 450)))
light((4.5, -1.0, -2.0), (0, 0, 0), 1.2, 6, '#fff0d6', ((1, 0), (44, 500), (F, 380)))
# the sweep: a tall thin strip that glides across, its reflection crossing the gold
sw = light((-5, 0, 9.5), (-5, 0, 0), 0.45, 12, '#ffffff', ((1, 0), (40, 0), (52, 1900), (118, 1900), (132, 0)))
for f, x in ((44, -4.6), (126, 4.6)):
    sw.location = (x, 0, 9.5); sw.keyframe_insert('location', frame=f)
for fc in (sw.animation_data.action.fcurves if hasattr(sw.animation_data.action, 'fcurves') else []):
    for kp in fc.keyframe_points: kp.interpolation = 'SINE'

sc.render.resolution_x = sc.render.resolution_y = size
sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
if mode == 'test':
    sc.frame_set(arg); sc.render.filepath = os.path.join(OUT, 'test_%04d.png' % arg)
    bpy.ops.render.render(write_still=True)
else:
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    sc.frame_start = arg
    sc.render.filepath = os.path.join(OUT, 'frames', '')
    bpy.ops.render.render(animation=True)
