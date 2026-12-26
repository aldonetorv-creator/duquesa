"""Abertura com a logo Brilhante (nº 3) em ouro. Mesma luz, mesmo ouro e mesmo fundo do intro.py.

Uso (Blender 5 como módulo Python, `pip install bpy`):
  python brilhante.py test 1.0 480          # um quadro (0 a 1 do vídeo), 480 px, em saida/b_test_100.png
  python brilhante.py anim 1200 60 1 360    # tamanho, fps, primeiro e último quadro, em saida/b_frames/
Depois: ./gerar-video.sh abertura-3 b_frames 60
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset, srgb, metal, area
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'saida'); os.makedirs(OUT, exist_ok=True)
A = sys.argv[1:] or ['test', '1.0', '480']
mode = A[0]
size = int(A[2] if mode == 'test' else A[1]); fps = 60 if mode == 'test' else int(A[2])
SEG = 6; F = SEG * fps
at = lambda f30: 1 + (f30 - 1) * (F - 1) / 179          # tempos escritos em quadros de 30 fps, como no intro.py

sc = reset(int(os.environ.get('AMOSTRAS', 128)))
sc.cycles.adaptive_threshold = 0.015
sc.cycles.use_animated_seed = False
sc.render.fps = fps; sc.frame_start, sc.frame_end = 1, F
sc.render.dither_intensity = 1.0
if os.environ.get('FIOS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['FIOS'])
sc.cycles.glossy_bounces = 6; sc.cycles.max_bounces = 8; sc.cycles.denoising_use_gpu = bool(os.environ.get('GPU'))
if os.environ.get('GPU'):
    pr = bpy.context.preferences.addons['cycles'].preferences
    pr.compute_device_type = os.environ['GPU']; pr.get_devices()
    for d in pr.devices: d.use = d.type == os.environ['GPU']
    sc.cycles.device = 'GPU'; print('GPU', [(d.name, d.type) for d in pr.devices if d.use])

w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = srgb('#060c08'); bg.inputs['Strength'].default_value = 0.35

# ---- a pedra: raio 1, mesma geometria do SVG da logo
def pol(r, a): a = math.radians(90 - a); return Vector((r * math.cos(a), r * math.sin(a), 0))
R = 0.975; N = range(8)
T = [pol(R * .50, 45 * k) for k in N]; S = [pol(R * .70, 45 * k + 22.5) for k in N]
K = [pol(R, 45 * k) for k in N]; J = [pol(R, 45 * k + 22.5) for k in N]

grp = bpy.data.objects.new('G', None); sc.collection.objects.link(grp)
def ouro(rough):
    m = metal('gold', rough); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#e9b968'); return m
gold = ouro(.22)

def barra(pts, fechado, larg, alt, z=0):
    d = bpy.data.curves.new('barra', 'CURVE'); d.dimensions = '3D'
    s = d.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, v in zip(s.points, pts): p.co = (v.x, v.y, 0, 1)
    s.use_cyclic_u = fechado
    d.extrude = alt; d.bevel_depth = larg / 2; d.bevel_resolution = 6; d.twist_mode = 'Z_UP'
    d.materials.append(gold); o = bpy.data.objects.new('barra', d); sc.collection.objects.link(o)
    o.location.z = z; o.parent = grp
    for p in d.splines: p.use_smooth = True
    return o
barra([pol(R, 360 * i / 256) for i in range(256)], True, .058, .052)
barra(T, True, .042, .032, .012)
for k in N:
    barra([K[k], S[k]], False, .040, .028, .006); barra([S[k - 1], K[k]], False, .040, .028, .006)
    barra([S[k - 1], T[k]], False, .040, .028, .006); barra([T[k], S[k]], False, .040, .028, .006)
    barra([S[k], J[k]], False, .030, .022)

def kf(o, path, f, v, idx=-1):
    if idx < 0: setattr(o, path, v); o.keyframe_insert(path, frame=f)
    else: getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)

# ---- as 8 facetas cheias: cada uma gira no próprio eixo e pousa com um lampejo
def recuo(p, d):
    c = sum(p, Vector()) / 3; out = []
    for i in range(3):
        a, b, e = p[i - 1], p[i], p[(i + 1) % 3]
        u, v = (a - b).normalized(), (e - b).normalized(); ang = u.angle(v)
        out.append(b + (u + v).normalized() * d / math.sin(ang / 2))
    return out
for k in N:
    a = math.radians(90 - 45 * k); ex = Vector((math.cos(a), math.sin(a), 0)); ey = Vector((-ex.y, ex.x, 0)); o0 = (T[k] + K[k]) / 2
    pts = [Vector(((p - o0).dot(ex), (p - o0).dot(ey), 0)) for p in recuo([T[k], S[k], K[k]], .024)]
    topo = [.054, .012, .054]                               # aresta do meio mais alta: cada faceta pega a luz num momento
    me = bpy.data.meshes.new('faceta'); bm = bmesh.new()
    lo = [bm.verts.new((p.x, p.y, -.030)) for p in pts]; hi = [bm.verts.new((p.x, p.y, z)) for p, z in zip(pts, topo)]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(3): j = (i + 1) % 3; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    m = ouro(.24); bs = m.node_tree.nodes['Principled BSDF']; bs.inputs['Emission Color'].default_value = srgb('#ffdf9e')
    me.materials.append(m); o = bpy.data.objects.new('faceta', me); sc.collection.objects.link(o); o.parent = grp
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = .009; bv.segments = 4; bv.limit_method = 'ANGLE'
    o.location = o0
    f0 = 56 + k * 7.5
    for f, ang, e in ((f0, -100, 0), (f0 + 17, 7, 0), (f0 + 26, 0, 0)):
        o.rotation_euler = (math.radians(ang), 0, a); o.keyframe_insert('rotation_euler', frame=at(f))
    for f, v in ((f0 - 1, 0.001), (f0, 1.0)):
        o.scale = (v, v, v); o.keyframe_insert('scale', frame=at(f))
    es = bs.inputs['Emission Strength']
    for f, v in ((f0 + 9, 0), (f0 + 16, .55), (f0 + 34, 0)):
        es.default_value = v; es.keyframe_insert('default_value', frame=at(f))

for f, rx, ry, rz in ((1, 12, -46, 40), (136, 0, 0, 0)):
    grp.rotation_euler = tuple(math.radians(v) for v in (rx, ry, rz)); grp.keyframe_insert('rotation_euler', frame=at(f))

# ---- câmera, fundo e luzes: iguais ao intro.py
cd = bpy.data.cameras.new('Cam'); cd.lens = 50; cd.sensor_width = 36
cam = bpy.data.objects.new('Cam', cd); sc.collection.objects.link(cam); sc.camera = cam
for f, z in ((1, 5.9), (150, 4.62), (180, 4.5)): cam.location = (0, 0, z); cam.keyframe_insert('location', frame=at(f))

def plano(nome, tam):
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=tam); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    for x in list(nt.nodes):
        if x.type == 'BSDF_PRINCIPLED': nt.nodes.remove(x)
    me.materials.append(m); return o, nt, nt.nodes
bd, nt, n = plano('bd', 30); bd.location = (0, 0, -7)
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.215, .215, .215)
gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'; e = rp.color_ramp.elements
e[0].position = 0; e[0].color = srgb('#0b1a10'); e[1].position = .85; e[1].color = srgb('#1a3324')
em = n.new('ShaderNodeEmission')
nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], gr.inputs['Vector'])
nt.links.new(gr.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], em.inputs['Color'])
nt.links.new(em.outputs[0], n['Material Output'].inputs['Surface'])
bd.visible_glossy = bd.visible_diffuse = bd.visible_shadow = False

def light(loc, target, sx, sy, color, keys):
    o = area(loc, target, size=sx, size_y=sy, energy=0, color=color); o.visible_camera = False
    for f, v in keys: o.data.energy = v; o.data.keyframe_insert('energy', frame=at(f))
    return o
so, nt, n = plano('softbox', 16); so.location = (0, 0, 12.5); so.rotation_euler = (math.pi, 0, 0)
tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); mr = n.new('ShaderNodeMapRange')
for i, v in (('From Min', -5), ('From Max', 5), ('To Min', 1.9), ('To Max', .62)): mr.inputs[i].default_value = v
mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = srgb('#fff3e0')
nt.links.new(tc.outputs['Object'], sx.inputs[0]); nt.links.new(sx.outputs['Y'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Strength'])
nt.links.new(em.outputs[0], n['Material Output'].inputs['Surface'])
so.visible_camera = so.visible_shadow = False
for f, v in ((1, 0), (64, .95), (180, 1.1)): mul.inputs[1].default_value = v; mul.inputs[1].keyframe_insert('default_value', frame=at(f))
light((-4.5, 1.5, -2.5), (0, 0, 0), 1.2, 6, '#ffe2b0', ((1, 0), (30, 650), (180, 450)))
light((4.5, -1.0, -2.0), (0, 0, 0), 1.2, 6, '#fff0d6', ((1, 0), (40, 500), (180, 380)))
sw = light((-5, 0, 9.5), (-5, 0, 0), .45, 12, '#ffffff', ((1, 0), (40, 0), (52, 1900), (140, 1900), (156, 0)))
for f, x in ((44, -4.6), (150, 4.6)): sw.location = (x, 0, 9.5); sw.keyframe_insert('location', frame=at(f))

sc.render.resolution_x = sc.render.resolution_y = size; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.use_persistent_data = True
if mode == 'test':
    for t in A[1].split(','):
        sc.frame_set(round(1 + float(t) * (F - 1))); sc.render.filepath = os.path.join(OUT, 'b_test_%03d.png' % round(float(t) * 100))
        bpy.ops.render.render(write_still=True)
else:
    os.makedirs(os.path.join(OUT, 'b_frames'), exist_ok=True)
    sc.frame_start, sc.frame_end = int(A[3]), int(A[4]); sc.render.use_overwrite = False
    sc.render.filepath = os.path.join(OUT, 'b_frames', ''); bpy.ops.render.render(animation=True)
