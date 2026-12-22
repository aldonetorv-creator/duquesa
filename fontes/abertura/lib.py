import bpy, bmesh, math, random
from mathutils import Vector, Matrix

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

# ------------------------------------------------------------------ scene
def reset(samples=160):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.012
    cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = 16; cy.glossy_bounces = 10; cy.transmission_bounces = 16
    cy.diffuse_bounces = 3; cy.transparent_max_bounces = 8
    cy.caustics_reflective = False; cy.caustics_refractive = False
    cy.blur_glossy = 0.6
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    for vt in ('AgX', 'Filmic', 'Standard'):
        try: sc.view_settings.view_transform = vt; break
        except Exception: pass
    for lk in ('AgX - Medium High Contrast', 'AgX - Base Contrast', 'None'):
        try: sc.view_settings.look = lk; break
        except Exception: pass
    w = bpy.data.worlds.new('W'); sc.world = w
    return sc

def world_gradient(top='#ffffff', mid='#9a9a9a', bottom='#202020', strength=1.0):
    w = bpy.context.scene.world
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; n = nt.nodes; l = nt.links
    bg = n.get('Background') or n.new('ShaderNodeBackground')
    out = n.get('World Output') or n.new('ShaderNodeOutputWorld')
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ')
    ramp = n.new('ShaderNodeValToRGB')
    l.new(tc.outputs['Generated'], sep.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    l.new(sep.outputs['Z'], mr.inputs['Value'])
    l.new(mr.outputs['Result'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = srgb(bottom)
    e[1].position = 0.9; e[1].color = srgb(top)
    m = e.new(0.55); m.color = srgb(mid)
    l.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    l.new(bg.outputs[0], out.inputs[0])

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def camera(loc, target, lens=85, fstop=None, focus=None, shift=(0, 0)):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens
    cd.sensor_width = 36
    cd.shift_x, cd.shift_y = shift
    cd.clip_start = 0.05; cd.clip_end = 500
    c = bpy.data.objects.new('Cam', cd); bpy.context.collection.objects.link(c)
    c.location = loc; look_at(c, target)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = c
    return c

def area(loc, target, size=4, energy=800, color='#ffffff', shape='RECTANGLE', size_y=None, glossy=True):
    ld = bpy.data.lights.new('A', 'AREA'); ld.energy = energy; ld.color = srgb(color)[:3]
    ld.shape = shape; ld.size = size; ld.size_y = size_y or size
    o = bpy.data.objects.new('A', ld); bpy.context.collection.objects.link(o)
    o.location = loc; look_at(o, target)
    if not glossy:
        try: o.visible_glossy = False
        except Exception: pass
    return o

def sun(direction, energy=3, angle=4, color='#fff6ea'):
    ld = bpy.data.lights.new('S', 'SUN'); ld.energy = energy; ld.angle = math.radians(angle)
    ld.color = srgb(color)[:3]
    o = bpy.data.objects.new('S', ld); bpy.context.collection.objects.link(o)
    o.location = (0, 0, 10)
    o.rotation_euler = (-Vector(direction)).to_track_quat('-Z', 'Y').to_euler()
    return o

def point(loc, energy=50, radius=0.05, color='#ffffff'):
    ld = bpy.data.lights.new('P', 'POINT'); ld.energy = energy; ld.shadow_soft_size = radius
    ld.color = srgb(color)[:3]
    o = bpy.data.objects.new('P', ld); bpy.context.collection.objects.link(o)
    o.location = loc
    return o

def render(path, w, h, transparent=False, samples=None, exposure=0.0):
    sc = bpy.context.scene
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.exposure = exposure
    if samples: sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ materials
def _mat(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m, m.node_tree.nodes.get('Principled BSDF'), m.node_tree

def metal(kind='gold', rough=0.14):
    col = {'gold': '#f6d48e', 'rose': '#f0b99a', 'silver': '#f2f2ef', 'steel': '#c9cbcc'}[kind]
    m, p, nt = _mat(kind)
    p.inputs['Base Color'].default_value = srgb(col)
    p.inputs['Metallic'].default_value = 1.0
    p.inputs['Roughness'].default_value = rough
    if kind == 'gold':
        p.inputs['Specular Tint'].default_value = srgb('#fff1cf')
    return m

def gem():
    m = bpy.data.materials.new('gem')
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; n = nt.nodes
    for x in list(n):
        if x.type == 'BSDF_PRINCIPLED': n.remove(x)
    g = n.new('ShaderNodeBsdfGlass')
    g.inputs['IOR'].default_value = 2.6
    g.inputs['Roughness'].default_value = 0.0
    if 'Dispersion' in g.inputs: g.inputs['Dispersion'].default_value = 0.35
    g.inputs['Color'].default_value = (1, 1, 1, 1)
    out = n.get('Material Output')
    nt.links.new(g.outputs[0], out.inputs['Surface'])
    return m

def matte(hexcol, rough=0.8, sheen=0.0, sheen_tint=None, bump=0.0, bump_scale=60.0):
    m, p, nt = _mat('matte' + hexcol)
    p.inputs['Base Color'].default_value = srgb(hexcol)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.35
    if sheen:
        p.inputs['Sheen Weight'].default_value = sheen
        p.inputs['Sheen Roughness'].default_value = 0.35
        p.inputs['Sheen Tint'].default_value = srgb(sheen_tint or '#ffffff')
    if bump:
        n = nt.nodes; tex = n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = 6
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.02
        nt.links.new(tex.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def linen(hexcol='#efe8dc', bump=0.18):
    m, p, nt = _mat('linen')
    n = nt.nodes; L = nt.links
    p.inputs['Base Color'].default_value = srgb(hexcol)
    p.inputs['Roughness'].default_value = 0.9
    p.inputs['Specular IOR Level'].default_value = 0.25
    p.inputs['Sheen Weight'].default_value = 0.4
    tc = n.new('ShaderNodeTexCoord')
    w1 = n.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value = 90; w1.inputs['Distortion'].default_value = 2.0
    w1.bands_direction = 'X'
    w2 = n.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value = 90; w2.inputs['Distortion'].default_value = 2.0
    w2.bands_direction = 'Y'
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8
    for w in (w1, w2): L.new(tc.outputs['Object'], w.inputs['Vector'])
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = n.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
    L.new(w1.outputs['Fac'], mx.inputs[0]); L.new(w2.outputs['Fac'], mx.inputs[1])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'
    L.new(mx.outputs[0], ad.inputs[0]); L.new(nz.outputs['Fac'], ad.inputs[1])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.01
    L.new(ad.outputs[0], b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def travertine(c1='#e9dfcf', c2='#d5c4a8', rough=0.72):
    m, p, nt = _mat('trav')
    n = nt.nodes; L = nt.links
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 1.0, 7.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 9; nz.inputs['Distortion'].default_value = 0.6
    L.new(mp.outputs[0], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.35; e[0].color = srgb(c2); e[1].position = 0.65; e[1].color = srgb(c1)
    L.new(nz.outputs['Fac'], ramp.inputs['Fac']); L.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = 0.3
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 26
    L.new(mp.outputs[0], vo.inputs['Vector'])
    r2 = n.new('ShaderNodeValToRGB'); e2 = r2.color_ramp.elements
    e2[0].position = 0.0; e2[0].color = (0, 0, 0, 1); e2[1].position = 0.12; e2[1].color = (1, 1, 1, 1)
    L.new(vo.outputs['Distance'], r2.inputs['Fac'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35; b.inputs['Distance'].default_value = 0.02
    L.new(r2.outputs['Color'], b.inputs['Height']); L.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def satin(hexcol='#d2ab6b'):
    m, p, nt = _mat('satin')
    p.inputs['Base Color'].default_value = srgb(hexcol)
    p.inputs['Metallic'].default_value = 0.65
    p.inputs['Roughness'].default_value = 0.3
    p.inputs['Anisotropic'].default_value = 0.7
    p.inputs['Sheen Weight'].default_value = 0.3
    return m

# ------------------------------------------------------------------ geometry
def mesh_obj(me, mat=None, name='obj', smooth=True):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def _sweep_bm(bm, path, frames, profile, closed=True, cap=False):
    rings = []
    for P, (N, B) in zip(path, frames):
        rings.append([bm.verts.new(P + N * u + B * v) for (u, v) in profile])
    n = len(profile); m = len(path)
    for i in range(m if closed else m - 1):
        a = rings[i]; b = rings[(i + 1) % m]
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if cap and not closed:
        bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    return rings

def circle_profile(r, n=14, sx=1.0, sy=1.0):
    return [(r * sx * math.cos(2 * math.pi * k / n), r * sy * math.sin(2 * math.pi * k / n)) for k in range(n)]

def planar_loop_frames(path):
    """path in local XY plane (closed). N in-plane normal, B=Z."""
    fr = []
    m = len(path)
    for i in range(m):
        t = (path[(i + 1) % m] - path[i - 1]).normalized()
        N = Vector((t.y, -t.x, 0)); B = Vector((0, 0, 1))
        fr.append((N, B))
    return fr

def finish(bm, name, smooth=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return me

def stadium_path(Ls, R, nseg=14):
    pts = []
    for k in range(nseg + 1):  # right cap
        a = -math.pi / 2 + math.pi * k / nseg
        pts.append(Vector((Ls / 2 + R * math.cos(a), R * math.sin(a), 0)))
    for k in range(nseg + 1):
        a = math.pi / 2 + math.pi * k / nseg
        pts.append(Vector((-Ls / 2 + R * math.cos(a), R * math.sin(a), 0)))
    # remove duplicates at the joins by inserting straight midpoints
    out = []
    for i, p in enumerate(pts):
        out.append(p)
    return out

def ellipse_path(a, b, n=40):
    return [Vector((a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]

def link_mesh(kind, L, W, r, name='link', flat=1.0):
    """kind: 'stadium' or 'oval'. L,W outer length/width. returns (mesh, pitch, W)"""
    bm = bmesh.new()
    if kind == 'stadium':
        R = W / 2 - r; Ls = L - 2 * R - 2 * r
        path = stadium_path(Ls, R)
    else:
        a = L / 2 - r; b = W / 2 - r
        path = ellipse_path(a, b, 36)
    _sweep_bm(bm, path, planar_loop_frames(path), circle_profile(r, 12, 1.0, flat))
    me = finish(bm, name)
    Li = L - 4 * r
    pitch = Li - 2 * r
    return me, pitch

def catmull(points, per=24, closed=False):
    P = [Vector(p) for p in points]
    out = []
    n = len(P)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = P[i - 1] if (closed or i > 0) else P[i]
        p1 = P[i]; p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else P[(i + 1) % n]
        for k in range(per):
            t = k / per; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed: out.append(P[-1])
    return out

def resample(pts, step, closed=False):
    """return list of (pos, tangent) at arc-length step"""
    seg = []
    P = pts + ([pts[0]] if closed else [])
    total = 0; acc = [0]
    for i in range(len(P) - 1):
        total += (P[i + 1] - P[i]).length; acc.append(total)
    def at(s):
        s = max(0, min(total, s))
        lo, hi = 0, len(acc) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if acc[mid] <= s: lo = mid
            else: hi = mid
        seglen = acc[hi] - acc[lo] or 1e-9
        t = (s - acc[lo]) / seglen
        return P[lo].lerp(P[hi], t)
    n = int(total // step)
    if closed:
        step = total / max(1, n)
    res = []
    for k in range(n + (0 if closed else 1)):
        s = k * step
        a = at(s - step / 2) if (closed or s - step / 2 >= 0) else at(s)
        b = at(s + step / 2)
        if closed and s - step / 2 < 0: a = at(total + s - step / 2)
        if closed and s + step / 2 > total: b = at(s + step / 2 - total)
        res.append((at(s), (b - a).normalized()))
    return res

def chain(pts, kind='stadium', L=1.0, W=0.42, r=0.07, roll=40, closed=False, up=(0, 0, 1),
          lie=True, name='chain', pattern=None, flat=1.0, jitter=0.0):
    """Lay interlocked links along a smooth path. pattern: list of (kind,L,W) cycling (figaro)."""
    specs = pattern or [(kind, L, W)]
    meshes = []
    for i, (k, l, w) in enumerate(specs):
        me, pitch = link_mesh(k, l, w, r, name + str(i), flat)
        meshes.append((me, pitch, w))
    # variable pitch: average along pattern; place sequentially
    bm = bmesh.new()
    dense = pts
    # arc-length walk
    P = dense + ([dense[0]] if closed else [])
    acc = [0]
    for i in range(len(P) - 1): acc.append(acc[-1] + (P[i + 1] - P[i]).length)
    total = acc[-1]
    def at(s):
        if closed: s = s % total
        s = max(0, min(total, s))
        lo, hi = 0, len(acc) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if acc[mid] <= s: lo = mid
            else: hi = mid
        t = (s - acc[lo]) / ((acc[hi] - acc[lo]) or 1e-9)
        return P[lo].lerp(P[hi], t)
    s = 0; idx = 0
    upv = Vector(up)
    centers = []
    while True:
        me, pitch, w = meshes[idx % len(meshes)]
        if s > total - (0 if closed else 0.0001): break
        centers.append((s, idx))
        nxt = meshes[(idx + 1) % len(meshes)][1]
        s += (pitch + nxt) / 2
        idx += 1
        if closed and s > total - (nxt) * 0.5: break
    if closed and centers:
        # rescale to close the loop evenly
        scale = total / (s if s else total)
        centers = [(c * scale, i) for c, i in centers]
    rnd = random.Random(7)
    for s, i in centers:
        me, pitch, w = meshes[i % len(meshes)]
        pos = at(s); t = (at(s + pitch / 2) - at(s - pitch / 2)).normalized()
        z = (upv - t * upv.dot(t)).normalized()
        y = z.cross(t)
        rot = Matrix((t, y, z)).transposed().to_4x4()
        ang = math.radians(roll if i % 2 == 0 else -roll) + rnd.uniform(-jitter, jitter)
        rot = rot @ Matrix.Rotation(ang, 4, 'X')
        h = 0
        if lie:
            h = (w / 2 - r) * abs(math.sin(ang)) + r * flat
        M = Matrix.Translation(pos + upv * h) @ rot
        n0 = len(bm.verts)
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        new = bm.verts[n0:]
        bmesh.ops.transform(bm, matrix=M, verts=new)
    return finish(bm, name)

def band(Rc=0.9, t=0.16, w=0.22, axis='Y', name='band', n=96, pn=20):
    """Ring band: circle radius Rc (to profile center), ellipse profile t radial, w axial. axis= ring axis."""
    bm = bmesh.new()
    path = [Vector((Rc * math.cos(2 * math.pi * k / n), Rc * math.sin(2 * math.pi * k / n), 0)) for k in range(n)]
    fr = []
    for p in path:
        N = p.normalized(); fr.append((N, Vector((0, 0, 1))))
    prof = []
    for k in range(pn):
        a = 2 * math.pi * k / pn
        # squircle-ish comfort profile
        c, s = math.cos(a), math.sin(a)
        e = 0.6
        prof.append((t / 2 * math.copysign(abs(c) ** e, c), w / 2 * math.copysign(abs(s) ** e, s)))
    _sweep_bm(bm, path, fr, prof)
    me = finish(bm, name)
    return me

def orient(o, axis):
    if axis == 'Y': o.rotation_euler = (math.radians(90), 0, 0)
    elif axis == 'X': o.rotation_euler = (0, math.radians(90), 0)

def brilliant(R=0.3, name='brilliant'):
    bm = bmesh.new()
    zt, zs, zg, zgb, zp, zc = 0.16, 0.085, 0.0, -0.025, -0.24, -0.43
    def ring(n, r, z, off):
        return [bm.verts.new((R * r * math.cos(off + 2 * math.pi * k / n), R * r * math.sin(off + 2 * math.pi * k / n), R * z)) for k in range(n)]
    T = ring(8, 0.55, zt, 0)
    S = ring(8, 0.78, zs, math.pi / 8)
    G = ring(16, 1.0, zg, 0)
    Gb = ring(16, 1.0, zgb, 0)
    Pl = ring(8, 0.5, zp, math.pi / 8)
    C = bm.verts.new((0, 0, R * zc))
    bm.faces.new(T)
    for k in range(8):
        k1 = (k + 1) % 8
        bm.faces.new((T[k], T[k1], S[k]))                      # star
        bm.faces.new((T[k], S[k - 1], G[2 * k], S[k]))          # bezel kite
        bm.faces.new((S[k], G[2 * k], G[2 * k + 1]))            # upper girdle
        bm.faces.new((S[k], G[2 * k + 1], G[(2 * k + 2) % 16]))
        bm.faces.new((Gb[2 * k], Gb[2 * k + 1], Pl[k]))         # lower girdle
        bm.faces.new((Gb[2 * k + 1], Gb[(2 * k + 2) % 16], Pl[k]))
        bm.faces.new((Gb[2 * k], Pl[k - 1], C, Pl[k]))          # pavilion main
    for i in range(16):
        bm.faces.new((G[i], G[(i + 1) % 16], Gb[(i + 1) % 16], Gb[i]))
    me = finish(bm, name, smooth=False)
    return me

def tube_path(points, r, name='tube', closed=False, n=10, tip=True):
    pts = [Vector(p) for p in points]
    bm = bmesh.new()
    fr = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        N = t.cross(ref).normalized(); B = t.cross(N)
        fr.append((N, B))
    _sweep_bm(bm, pts, fr, circle_profile(r, n), closed=closed, cap=not closed)
    if tip and not closed:
        for e in (pts[0], pts[-1]):
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r * 1.05,
                                      matrix=Matrix.Translation(e))
    return finish(bm, name)

def solitaire_head(stone_R=0.28, base_z=1.0, gold=None, gemm=None, prongs=4, parent_offset=(0, 0, 0), name='head'):
    """Returns list of objects: stone + prongs + basket. Stone table up (+Z), girdle at base_z+0.32."""
    zg = base_z + stone_R * 1.15
    objs = []
    st = mesh_obj(brilliant(stone_R), gemm, name + '_stone')
    st.location = Vector(parent_offset) + Vector((0, 0, zg)); objs.append(st)
    rp = stone_R + 0.03
    for k in range(prongs):
        a = math.pi / 4 + 2 * math.pi * k / prongs
        c, s = math.cos(a), math.sin(a)
        pts = [(0.09 * c, 0.09 * s, base_z - 0.05), (0.2 * c * stone_R / 0.28, 0.2 * s * stone_R / 0.28, base_z + 0.15),
               (rp * c, rp * s, zg - 0.02), (rp * 0.93 * c, rp * 0.93 * s, zg + stone_R * 0.2)]
        pts = [Vector(p) + Vector(parent_offset) for p in catmull(pts, 6)]
        objs.append(mesh_obj(tube_path(pts, 0.032 * stone_R / 0.28 + 0.008), gold, name + '_prong'))
    # basket ring
    bm = bmesh.new()
    rb = stone_R * 0.62; zb = zg - stone_R * 0.32
    path = [Vector((rb * math.cos(2 * math.pi * k / 40), rb * math.sin(2 * math.pi * k / 40), 0)) for k in range(40)]
    _sweep_bm(bm, path, planar_loop_frames(path), circle_profile(0.03 * stone_R / 0.28 + 0.006, 10))
    bo = mesh_obj(finish(bm, name + '_basket'), gold); bo.location = Vector(parent_offset) + Vector((0, 0, zb)); objs.append(bo)
    return objs

def torus(R, r, name='torus', sx=1.0, sy=1.0):
    bm = bmesh.new()
    path = ellipse_path(R * sx, R * sy, 64)
    _sweep_bm(bm, path, planar_loop_frames(path), circle_profile(r, 18))
    return finish(bm, name)

def rbox(size, bevel=0.05, name='box', segments=4):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = finish(bm, name, smooth=False)
    o = mesh_obj(me, None, name)
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = bevel; mod.segments = segments; mod.limit_method = 'NONE'
    try: mod.harden_normals = False
    except Exception: pass
    return o

def cylinder(r, h, name='cyl', bevel=0.03, verts=96):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    me = finish(bm, name, smooth=True)
    o = mesh_obj(me, None, name)
    mod = o.modifiers.new('bev', 'BEVEL'); mod.width = bevel; mod.segments = 4; mod.limit_method = 'ANGLE'
    o.modifiers.new('ws', 'WEIGHTED_NORMAL') if hasattr(bpy.types, 'WeightedNormalModifier') else None
    return o

def cove(color='#e9e0d4', mat=None, R=6.0, depth=40, height=30, width=80, name='cove'):
    """floor along -Y..0, curving up into a wall at y=+R."""
    prof = []
    for k in range(12):
        prof.append((-depth + depth * k / 12, 0.0))
    for k in range(25):
        a = -math.pi / 2 + (math.pi / 2) * k / 24
        prof.append((R * math.cos(a), R + R * math.sin(a)))
    for k in range(1, 8):
        prof.append((R, R + height * k / 7))
    bm = bmesh.new()
    nx = 2
    rows = []
    for x in (-width / 2, width / 2):
        rows.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    for j in range(len(prof) - 1):
        bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
    me = finish(bm, name)
    o = mesh_obj(me, mat or matte(color, 0.92), name)
    return o

def shadow_floor(size=60):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    me = finish(bm, 'floor')
    o = mesh_obj(me, matte('#ffffff', 0.9), 'floor')
    o.is_shadow_catcher = True
    return o

def plane(size, mat, z=0, name='plane'):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
    me = finish(bm, name)
    o = mesh_obj(me, mat, name); o.location.z = z
    return o

def ribbon(points, width, thick, closed=False, up=(0, 0, 1), wide='up', name='ribbon'):
    pts = [Vector(p) for p in points]
    upv = Vector(up)
    fr = []
    m = len(pts)
    for i in range(m):
        if closed:
            t = (pts[(i + 1) % m] - pts[i - 1]).normalized()
        else:
            t = (pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        N = t.cross(upv).normalized(); B = N.cross(t).normalized()
        fr.append((N, B))
    prof = []
    for k in range(16):
        a = 2 * math.pi * k / 16; c, s = math.cos(a), math.sin(a)
        e = 0.25
        u = thick / 2 * math.copysign(abs(c) ** e, c); v = width / 2 * math.copysign(abs(s) ** e, s)
        prof.append((u, v) if wide == 'up' else (v, u))
    bm = bmesh.new()
    _sweep_bm(bm, pts, fr, prof, closed=closed, cap=not closed)
    return finish(bm, name)

def _bez(p0, p1, p2, p3, n=16):
    out = []
    for k in range(1, n + 1):
        t = k / n; u = 1 - t
        out.append(tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3)))
    return out

def _quad(p0, p1, p2, n=10):
    return [tuple((1 - t)**2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2)) for t in [k / n for k in range(1, n + 1)]]

def logo_polys():
    up = [(25.5, 0), (61.7, 0)] + _bez((61.7, 0), (82, 0), (99, 19), (100, 47)) + [(6.4, 47)] + _bez((6.4, 47), (12, 30), (18, 13), (25.5, 0))[:-1]
    lo = [(27.7, 53), (99, 53)] + _bez((99, 53), (98, 80), (84, 100), (63, 100)) + [(0, 100)] + _bez((0, 100), (9, 85), (19, 69), (27.7, 53))[:-1]
    def spark(cx, cy, s):
        c = (cx, cy)
        pts = [(cx, cy - s)]
        for a, b in (((cx + s, cy)), (cx, cy + s)), (((cx, cy + s)), (cx - s, cy)), (((cx - s, cy)), (cx, cy - s)), (((cx, cy - s)), (cx + s, cy)):
            pass
        seq = [(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)]
        out = []
        for i in range(4):
            out += _quad(seq[i], c, seq[(i + 1) % 4], 8)
        return out
    return [up, lo, spark(-4, 50, 14), spark(14, 63, 5)]

def logo_mesh(size=1.0, depth=0.01, name='logo'):
    bm = bmesh.new()
    for poly in logo_polys():
        vs = [bm.verts.new((x / 100 * size, 0, -y / 100 * size)) for (x, y) in poly]
        f = bm.faces.new(vs)
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        nv = [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0, -depth, 0), verts=nv)
    return finish(bm, name, smooth=False)
