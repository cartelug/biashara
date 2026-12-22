"""One small street, three days. A miniature Kampala street modelled in code and path-traced in Blender Cycles.
   python street.py <shot> <outdir> [--frames a:b[:step]] [--w 720] [--spp 24]      shots are defined in shots.py"""
import bpy, math, random
from mathutils import Vector, Euler, noise
R = random.Random(27)
D = bpy.data; C = bpy.context

# ------------------------------------------------------------------ materials
MATS = {}
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def mat(name, col='#ffffff', rough=.6, metal=0, emit=0, ecol=None, bump=0, bscale=40, coat=0):
    if name in MATS: return MATS[name]
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Emission Color'].default_value = lin(ecol or col); b.inputs['Emission Strength'].default_value = emit
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 5
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        u = nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02
        nt.links.new(n.outputs['Fac'], u.inputs['Height']); nt.links.new(u.outputs['Normal'], b.inputs['Normal'])
        mx = nt.nodes.new('ShaderNodeHueSaturation'); mx.inputs['Color'].default_value = lin(col)
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .72; mr.inputs['To Max'].default_value = 1.22
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale / 14; n2.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector']); nt.links.new(n2.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mx.inputs['Value']); nt.links.new(mx.outputs['Color'], b.inputs['Base Color'])
    MATS[name] = m; return m
def emit(m, s): (MATS[m] if isinstance(m, str) else m).node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = s

# ------------------------------------------------------------------ geometry
def link(o, parent=None):
    C.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), rz=0, parent=None):
    o = D.objects.new(name, None); o.location = loc; o.rotation_euler = (0, 0, rz); return link(o, parent)
def meshobj(name, v, f, m, parent=None, loc=(0, 0, 0), smooth=False, bevel=0, rot=(0, 0, 0)):
    me = D.meshes.new(name); me.from_pydata(v, [], f); me.update(); me.materials.append(m)
    if smooth: me.shade_smooth()
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return link(o, parent)
def box(s, loc, m, parent=None, bevel=.025, rot=(0, 0, 0), name='box'):
    x, y, z = [k / 2 for k in s]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    return meshobj(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent, loc, bevel=min(bevel, min(s) * .3), rot=rot)
def lathe(prof, loc, m, parent=None, n=24, rot=(0, 0, 0), name='lathe'):
    v, f = [], []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1):
        for i in range(n): k = (i + 1) % n; f.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    f += [tuple(range(n - 1, -1, -1)), tuple((len(prof) - 1) * n + i for i in range(n))]
    return meshobj(name, v, f, m, parent, loc, smooth=True, rot=rot)
def cyl(r, h, loc, m, parent=None, n=20, rot=(0, 0, 0)):
    o = lathe([(r, 0), (r, h)], loc, m, parent, n, rot, 'cyl'); o.data.shade_flat(); 
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def ball(r, loc, m, parent=None, sub=3, sc=(1, 1, 1), lump=0):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    if lump:
        off = Vector((R.random() * 99, R.random() * 99, 0))
        for v in bm.verts: v.co *= 1 + lump * noise.noise(v.co * (2.4 / r) + off) + lump * .5 * noise.noise(v.co * (6 / r) + off)
    me = D.meshes.new('ball'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth()
    o = D.objects.new('ball', me); o.location = loc; o.scale = sc; return link(o, parent)
def prism(w, d, h, loc, m, parent=None, over=.18, thick=.09): # pitched corrugated roof, ridge along x
    hw, hd = w / 2 + over, d / 2 + over; e = empty('roof', loc, 0, parent); L = math.hypot(hd, h); a = math.atan2(h, hd)
    for s in (-1, 1):
        n = int(w * 9); v, f = [], []
        for i in range(n * 2 + 1):
            x = -hw + 2 * hw * i / (n * 2); z = .025 * math.sin(i * math.pi / 1.0 + .5) * (1 if i % 2 else -1)
            v += [(x, 0, z), (x, L, z), (x, 0, z - thick * .4), (x, L, z - thick * .4)]
        for i in range(n * 2): k = i * 4; f += [(k, k + 4, k + 5, k + 1), (k + 2, k + 3, k + 7, k + 6), (k, k + 2, k + 6, k + 4), (k + 1, k + 5, k + 7, k + 3)]
        f += [(0, 1, 3, 2), (n * 8, n * 8 + 2, n * 8 + 3, n * 8 + 1)]
        meshobj('sheet', v, f, m, e, (0, s * hd, 0), smooth=False, rot=(a, 0, 0) if s < 0 else (a, 0, math.pi))
    return e
def gable(w, d, h, loc, m, parent): # triangular walls under the roof
    x, y = w / 2, d / 2
    return meshobj('gable', [(-x, -y, 0), (-x, y, 0), (-x, 0, h), (x, -y, 0), (x, y, 0), (x, 0, h)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4)], m, parent, loc)
def curve(pts, r, m, parent=None, loc=(0, 0, 0), cyclic=False, kind='POLY', res=6, name='curve'):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.resolution_u = res; cu.use_fill_caps = True
    if kind == 'BEZ':
        s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
        for p, (a, c, b) in zip(s.bezier_points, pts): p.handle_left_type = p.handle_right_type = 'FREE'; p.handle_left, p.co, p.handle_right = a, c, b
    else:
        s = cu.splines.new(kind); s.points.add(len(pts) - 1)
        for p, q in zip(s.points, pts): p.co = (*q, 1)
        if kind == 'NURBS': s.order_u = 4; s.use_endpoint_u = True
    s.use_cyclic_u = cyclic; s.use_smooth = True
    cu.materials.append(m); o = D.objects.new(name, cu); o.location = loc; return link(o, parent)
def text(s, size, loc, m, parent=None, rot=(math.pi / 2, 0, 0), font=None, ext=.02, bev=.004):
    cu = D.curves.new('text', 'FONT'); cu.body = s; cu.size = size; cu.extrude = ext; cu.bevel_depth = bev; cu.align_x = cu.align_y = 'CENTER'
    if font: cu.font = D.fonts.load(font, check_existing=True)
    cu.materials.append(m); o = D.objects.new('text', cu); o.location = loc; o.rotation_euler = rot; return link(o, parent)
def light(kind, loc, power, col, size=.2, parent=None, rot=None):
    l = D.lights.new(kind, kind); l.energy = power; l.color = lin(col)[:3]
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    o = D.objects.new(kind, l); o.location = loc
    if rot: o.rotation_euler = rot
    return link(o, parent)
def rope_mat(name, col, length):
    m = mat(name, col, .55); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .25
    uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (length * 2.4, 1, 1); mp.inputs['Rotation'].default_value = (0, 0, 0)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'PINGPONG'; fr.inputs[1].default_value = .5
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], sep.inputs[0]); nt.links.new(sep.outputs['Y'], mul.inputs[0]); nt.links.new(sep.outputs['X'], add.inputs[0]); nt.links.new(mul.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], fr.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .5; nt.links.new(fr.outputs[0], pw.inputs[0])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = .05; nt.links.new(pw.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .45; mr.inputs['To Max'].default_value = 1.15; mr.inputs['From Max'].default_value = .7; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value = lin(col)
    nt.links.new(pw.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs[0], hs.inputs['Value']); nt.links.new(hs.outputs[0], b.inputs['Base Color'])
    return m

# ------------------------------------------------------------------ the set
class Set: pass
S = Set(); S.starm = None; S.windows = []; S.strings = []; S.strobj = []; S.lamps = []
AST = __file__.rsplit('/', 2)[0] + '/source/assets/'
def window(e, x, y, z, w, h, idx, face=-1): # on the wall facing local -y
    m = mat(f'win{idx}', '#2b2f3a', .15, 0, 0, '#ffb45c')
    box((w + .12, .07, h + .12), (x, y, z), mat('frame', '#efe7da', .5), e, .012); box((w, .05, h), (x, y - .035 , z), m, e, .004)
    box((.035, .06, h), (x, y - .05, z), mat('frame'), e, .004); box((w, .06, .035), (x, y - .05, z), mat('frame'), e, .004)
def building(name, loc, rz, w, d, h, col, roof='#8d3b2a', kind='house', trim='#efe7da'):
    e = empty(name, loc, rz); i = len(S.windows); wall = mat('wall' + col, col, .8, bump=.25, bscale=30)
    box((w, d, h), (0, 0, h / 2), wall, e, .04); box((w + .1, d + .1, .22), (0, 0, .11), mat('plinth', '#7a7168', .9, bump=.4), e)
    if kind == 'shop':
        box((w + .12, .16, .62), (0, -d / 2 - .02, h + .12), wall, e, .03); box((w - .3, .05, .4), (0, -d / 2 - .12, h + .12), mat('sign' + trim, trim, .5), e, .015)
        prism(w - .1, d - .2, .5, (0, .1, h), mat('roof' + roof, roof, .55, .2, bump=.2, bscale=20), e)
        m = mat(f'win{i}', '#2b2f3a', .2, 0, 0, '#ffb45c')
        box((w * .62, .08, 1.45), (-w * .12, -d / 2 - .01, .98), mat('frame'), e, .015); box((w * .57, .06, 1.32), (-w * .12, -d / 2 - .035, .98), m, e, .005)
        for k in range(4): box((.03, .07, 1.32), (-w * .12 + (k - 1.5) * w * .14, -d / 2 - .05, .98), mat('frame'), e, .004)
        box((.62, .08, 1.5), (w * .36, -d / 2 - .01, .97), mat('door' + trim, '#4a3527', .6), e, .015)
        aw = meshobj('awning', [(-w / 2, 0, .0), (w / 2, 0, 0), (w / 2, -.8, -.3), (-w / 2, -.8, -.3), (-w / 2, 0, -.05), (w / 2, 0, -.05), (w / 2, -.8, -.35), (-w / 2, -.8, -.35)], [(0, 3, 2, 1), (4, 5, 6, 7), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)], mat('awn' + trim, trim, .8), e, (0, -d / 2, h - .15))
    else:
        rh = .32 * d; gable(w, d, rh, (0, 0, h), wall, e); prism(w, d, rh, (0, 0, h - .02), mat('roof' + roof, roof, .55, .2, bump=.2, bscale=20), e)
        for k in (-1, 1): window(e, k * w * .27, -d / 2 - .01, h * .56, .62, .75, i); window_side = window
        if h > 3: 
            for k in (-1, 1): window(e, k * w * .27, -d / 2 - .01, h * .22, .62, .75, i)
        box((.62, .08, 1.45), (0, -d / 2 - .01, .85), mat('door', '#4a3527', .6), e, .015)
        se = empty('side', (0, 0, 0), math.pi / 2, e); window(se, 0, -w / 2 - .01, h * .56, .62, .75, i); se = empty('side', (0, 0, 0), -math.pi / 2, e); window(se, 0, -w / 2 - .01, h * .56, .62, .75, i)
    S.windows.append((f'win{i}', loc)); return e
def tree(loc, s=1, kind='round'):
    e = empty('tree', loc, R.random() * 6); e.scale = (s,) * 3; tr = mat('trunk', '#5b4230', .9, bump=.5); g = mat('leaf' + str(R.randrange(3)), R.choice(['#3f6b35', '#4d7a3a', '#35602f']), .75, bump=.9, bscale=14)
    if kind == 'round':
        cyl(.11, 1.5, (0, 0, 0), tr, e, 10)
        for a in range(6): ball(.62, (.48 * math.cos(a * 1.05), .48 * math.sin(a * 1.05), 1.75 + .3 * (a % 2)), g, e, 4, lump=.35)
        ball(.75, (0, 0, 2.2), g, e, 4, lump=.35)
    else: # palm
        curve([(0, 0, 0), (.1, 0, 1), (.28, 0, 2), (.36, 0, 2.9)], .09, tr, e, kind='NURBS')
        for a in range(11):
            t = a * 2 * math.pi / 11; v, f = [], []
            for k in range(8):
                q = k / 7; r = 1.35 * q; z = .5 * math.sin(q * 2.2) - .75 * q * q; ww = .17 * math.sin(math.pi * min(1, q * .9 + .1)); c, s_ = math.cos(t), math.sin(t)
                v += [(r * c - ww * s_, r * s_ + ww * c, z - .07), (r * c, r * s_, z), (r * c + ww * s_, r * s_ - ww * c, z - .07)]
            for k in range(7): b = k * 3; f += [(b, b + 3, b + 4, b + 1), (b + 1, b + 4, b + 5, b + 2)]
            meshobj('frond', v, f, g, e, (.36, 0, 2.88), smooth=True)
    return e
def person(loc, rz, shirt='#c8b48c', trousers='#1d1e20', cap='#17181a', skin='#5a3a28', parent=None, guard=True):
    e = empty('person', loc, rz, parent); sk = mat('skin' + skin, skin, .55); tr = mat('tr' + trousers, trousers, .7); sh = mat('sh' + shirt, shirt, .75)
    for s in (-1, 1): cyl(.085, .5, (s * .095, 0, .06), tr, e, 14); box((.15, .27, .1), (s * .095, -.04, .05), mat('boot', '#101113', .35), e, .03)
    lathe([(.16, .5), (.2, .58), (.215, .8), (.2, .98), (.1, 1.06)], (0, 0, 0), sh, e, 20); lathe([(.205, .55), (.212, .6)], (0, 0, 0), mat('belt', '#101113', .4), e, 20)
    S.arm = []
    for s in (-1, 1):
        a = empty('arm', (s * .21, 0, .97), 0, e); lathe([(.05, -.42), (.062, -.2), (.068, 0)], (0, 0, 0), sh, a, 12); ball(.058, (0, 0, -.46), sk, a, 2); a.rotation_euler = (0, -s * .13, 0); S.arm.append(a)
    ball(.155, (0, 0, 1.22), sk, e, 3, (1, 1, 1.08))
    for s in (-1, 1): ball(.0215, (s * .056, -.143, 1.235), mat('eye', '#0a0808', .15, coat=1), e, 2, (1, .6, 1.25)); ball(.006, (s * .056 + .007, -.158, 1.246), mat('glint', '#ffffff', .2, 0, 1), e, 1)
    curve([(-.042, -.146, 1.168), (-.02, -.153, 1.156), (0, -.155, 1.153), (.02, -.153, 1.156), (.042, -.146, 1.168)], .006, mat('eye'), e)
    if guard:
        lathe([(.163, 1.27), (.168, 1.32), (.15, 1.4), (.06, 1.43)], (0, 0, 0), mat('cap', cap, .6), e, 24); box((.2, .16, .025), (0, -.18, 1.285), mat('cap'), e, .01)
        box((.05, .015, .05), (0, -.166, 1.35), mat('brass', '#c9a75f', .25, 1), e, .008); box((.06, .02, .08), (.09, -.2, .86), mat('frame'), e, .005)
    else: ball(.165, (0, .02, 1.26), mat('hair', '#0f0d0c', .8, bump=.8, bscale=60), e, 3, (1, 1, .95))
    return e
def taxi(loc, rz): # the white Kampala taxi with its blue chequered band
    e = empty('taxi', loc, rz); w = mat('van', '#f4f3ee', .25, coat=.6); bl = mat('taxiblue', '#1c4fa3', .35); gl = mat('glass', '#10151c', .05, coat=.5)
    v = [(-.75, -1.75, .32), (.75, -1.75, .32), (.75, 1.6, .32), (-.75, 1.6, .32), (-.75, -1.8, 1.0), (.75, -1.8, 1.0), (.75, 1.65, 1.0), (-.75, 1.65, 1.0), (-.65, -1.15, 1.72), (.65, -1.15, 1.72), (.65, 1.55, 1.72), (-.65, 1.55, 1.72)]
    meshobj('van', v, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], w, e, bevel=.09)
    for s in (-1, 1):
        for k in range(16): box((.02, .19, .09), (s * .752, -1.5 + k * .2, .86 + (.045 if k % 2 else -.045)), bl, e, .002)
        for y0, y1 in ((-1.0, -.35), (-.25, .55), (.65, 1.4)): meshobj('sg', [(s * .757, y0 - .1, 1.08), (s * .757, y1, 1.08), (s * .672, y1, 1.6), (s * .672, y0 + .12, 1.6)], [(0, 1, 2, 3)], gl, e)
        for y in (-1.1, 1.05): cyl(.29, .2, (s * .66 - .1, y, .29), mat('tyre', '#141414', .8), e, 28, (0, math.pi / 2, 0)); cyl(.15, .21, (s * .665 - .105, y, .29), mat('hub', '#b9bcc0', .3, 1), e, 20, (0, math.pi / 2, 0))
        box((.24, .04, .14), (s * .52, -1.78, .72), mat('headl', '#fff4d8', .1, 0, 14, '#ffe3a6'), e, .02); box((.12, .04, .2), (s * .62, 1.64, .8), mat('taill', '#7d0f0f', .2, 0, 5, '#ff2010'), e, .02)
    meshobj('ws', [(-.66, -1.755, 1.06), (.66, -1.755, 1.06), (.585, -1.225, 1.66), (-.585, -1.225, 1.66)], [(0, 1, 2, 3)], gl, e, (0, -.018, .012))
    for s in (-1, 1): light('SPOT', (s * .5, -1.85, .72), 60, '#ffe0a8', .05, e, (math.radians(80), 0, 0)).data.spot_size = 1.1
    return e
def hero_shop(loc, rz): # the duka: counter, stocked shelves, hanging bulbs, real roller shutter
    e = empty('duka', loc, rz); red = mat('dukared', '#c32f2e', .7, bump=.2, bscale=30); cream = mat('cream', '#f3e9d8', .75, bump=.2, bscale=30); W, Dp, H = 4.0, 2.8, 2.7
    box((W, .12, H), (0, Dp / 2, H / 2), cream, e)
    for s in (-1, 1): box((.14, Dp, H), (s * W / 2, 0, H / 2), red, e)
    box((W, Dp, .12), (0, 0, .06), mat('plinth', '#7a7168', .9, bump=.4), e); box((W + .2, Dp + .3, .12), (0, 0, H + .05), mat('slab', '#d8cfc0', .8), e)
    box((W, .14, .55), (0, -Dp / 2, H - .27), red, e); op = W - .5; box((.3, .16, H), (-W / 2 + .13, -Dp / 2, H / 2), red, e); box((.3, .16, H), (W / 2 - .13, -Dp / 2, H / 2), red, e)
    box((W + .25, .14, .78), (0, -Dp / 2 - .12, H + .42), red, e, .03); text('SHOP', .52, (0, -Dp / 2 - .215, H + .41), mat('signw', '#fff8ec', .4, 0, .3, '#fff2d8'), e, font=AST + 'fonts/archivo-800.ttf')
    box((op, .5, .95), (0, -Dp / 2 + .55, .55), cream, e); box((op + .05, .62, .07), (0, -Dp / 2 + .5, 1.05), mat('wood', '#8a5a34', .45, bump=.3, bscale=9), e)
    cols = ['#c32f2e', '#e8b13a', '#2f6f4e', '#f1ede4', '#2b5fa8', '#e07b39', '#7a3f8c']
    for r in range(4):
        z = .55 + r * .52; box((op, .42, .05), (0, Dp / 2 - .3, z), mat('wood'), e, .01); x = -op / 2 + .1
        while x < op / 2 - .15:
            w = R.uniform(.12, .24); h = R.uniform(.2, .4); m = mat('g' + (c := R.choice(cols)), c, .35)
            if R.random() < .45: cyl(w / 2, h, (x + w / 2, Dp / 2 - .32, z + .025), m, e, 16)
            else: box((w, .2, h), (x + w / 2, Dp / 2 - .32, z + .025 + h / 2), m, e, .012)
            x += w + .025
    for k, c in enumerate(['#e8b13a', '#c8452e', '#6f9a3a']): # fruit crates outside
        cx = -1.3 + k * .95 + (.4 if k else 0); box((.75, .5, .3), (cx, -Dp / 2 - .55, .3), mat('wood'), e, .015, rot=(.25, 0, 0))
        for i in range(5):
            for j in range(3): ball(.078, (cx - .27 + i * .135, -Dp / 2 - .72 + j * .15, .47 + j * .04), mat('fruit' + c, c, .35), e, 2)
    S.crates = None
    S.dukabulbs = mat('dukabulb', '#fff1d0', .3, 0, 0, '#ffc476'); S.dukalight = []
    for x in (-1, 0, 1): curve([(x, -.5, H), (x, -.5, 2.15)], .008, mat('wire', '#111111', .5), e); ball(.075, (x, -.5, 2.09), S.dukabulbs, e, 2); S.dukalight.append(light('POINT', (x, -.5, 2.0), 0, '#ffb861', .08, e))
    sh = empty('shutter', (0, -Dp / 2 + .02, 0), 0, e); S.shutter = sh; S.slats = []; sm = mat('shutter', '#b9b6ae', .38, .75, bump=.12, bscale=25)
    for i in range(22): S.slats.append(cyl(.06, op + .1, (-op / 2 - .05, 0, .14 + i * .102), sm, sh, 10, (0, math.pi / 2, 0)))
    for s in S.slats: s.scale = (1, .45, 1)
    S.plaque = box((1.15, .04, .42), (-.78, -.06, 1.25), mat('plaquew', '#fbf6ea', .5), sh, .02); S.plaquetext = text('CLOSED', .25, (-.78, -.09, 1.25), red, sh, font=AST + 'fonts/archivo-800.ttf', ext=.006, bev=.001)
    n = 11; aw = empty('awning', (0, -Dp / 2 - .08, H - .05), 0, e)
    for i in range(n):
        x0 = -W / 2 + W * i / n; x1 = x0 + W / n; m = mat('awr', '#c32f2e', .8) if i % 2 == 0 else mat('aww', '#fbf6ea', .8)
        meshobj('aw', [(x0, 0, 0), (x1, 0, 0), (x1, -1.0, -.42), (x0, -1.0, -.42), (x1, -1.02, -.62), (x0, -1.02, -.62)], [(0, 3, 2, 1), (3, 5, 4, 2)], m, aw)
    S.duka = e; S.dukadim = (W, Dp, H); return e
def set_shutter(p): # p=1 fully down
    for i, s in enumerate(S.slats):
        z = .14 + i * .102 + (1 - p) * 2.25; s.location.z = z; s.hide_render = z > 2.42
    z = 1.25 + (1 - p) * 2.25; S.plaque.location.z = S.plaquetext.location.z = z; S.plaque.hide_render = S.plaquetext.hide_render = z > 2.2
def compound(loc, rz): # wall, gate, guard booth, house
    e = empty('compound', loc, rz); wl = mat('cwall', '#d9cdb6', .8, bump=.25, bscale=30); cap = mat('ccap', '#7a4a35', .7); W, Dp = 7.6, 6.2; g = 2.6
    for x0, x1 in ((-W / 2, -g / 2 - .1), (g / 2 + .1, W / 2)): box((x1 - x0, .2, 1.5), ((x0 + x1) / 2, 0, .75), wl, e); box((x1 - x0 + .06, .3, .1), ((x0 + x1) / 2, 0, 1.54), cap, e)
    for x in (-W / 2, W / 2): box((.2, Dp, 1.5), (x, Dp / 2, .75), wl, e); box((.3, Dp, .1), (x, Dp / 2, 1.54), cap, e)
    S.gatelamps = mat('gatelamp', '#fff0cf', .3, 0, 7, '#ffbe6b'); S.gatelights = []
    for s in (-1, 1):
        box((.34, .34, 1.95), (s * (g / 2 + .17), 0, .97), wl, e); box((.44, .44, .1), (s * (g / 2 + .17), 0, 1.98), cap, e); ball(.14, (s * (g / 2 + .17), 0, 2.17), S.gatelamps, e, 3)
        S.gatelights.append(light('POINT', (s * (g / 2 + .17), -.45, 2.2), 70, '#ffb45c', .14, e))
    S.gates = []; gm = mat('gate', '#1b1f1c', .4, .6); br = mat('brass', '#c9a75f', .25, 1)
    for s in (-1, 1):
        p = empty('leaf', (s * g / 2, 0, 0), 0, e); w = g / 2 - .02
        for z in (.16, .95, 1.66): box((w, .06, .08), (-s * w / 2, 0, z), gm, p, .01)
        for k in range(9): cyl(.022, 1.62, (-s * (.05 + k * (w - .08) / 8), 0, .12), gm, p, 10); ball(.036, (-s * (.05 + k * (w - .08) / 8), 0, 1.78), br, p, 2)
        box((w, .025, .74), (-s * w / 2, .0, .55), gm, p, .005); S.gates.append((p, s))
    b = S.booth = empty('booth', (g / 2 + 1.25, -.75, 0), 0, e); box((1.05, 1.0, .12), (0, 0, .06), mat('plinth'), b); bw = mat('booth', '#46513f', .55)
    for x in (-.48, .48):
        for y in (-.45, .45): box((.09, .09, 2.0), (x, y, 1.05), bw, b)
    box((1.05, .06, .9), (0, .45, .55), bw, b); box((.06, .96, .9), (-.48, 0, .55), bw, b); box((.06, .96, .9), (.48, 0, .55), bw, b); box((1.05, .06, .9), (0, -.45, .55), bw, b)
    box((1.35, 1.3, .1), (0, 0, 2.1), mat('brass'), b); box((1.0, .03, .22), (0, -.67, 1.93), bw, b, .01); text('SECURITY', .15, (0, -.69, 1.93), br, b, font=AST + 'fonts/archivo-800.ttf', ext=.004, bev=0)
    S.boothlight = light('POINT', (0, 0, 1.85), 45, '#ffcf8a', .1, b); S.boothbulb = ball(.07, (0, 0, 1.97), S.gatelamps, b, 2)
    house = empty('house', (0, Dp - 1.9, 0), 0, e); i = len(S.windows); w, d, h = 4.6, 2.8, 2.7; hw = mat('hwall', '#efe3cc', .8, bump=.2, bscale=30); box((w, d, h), (0, 0, h / 2), hw, house); gable(w, d, 1.05, (0, 0, h), hw, house); prism(w, d, 1.05, (0, 0, h - .02), mat('roofc', '#9a3f28', .55, .1, bump=.2, bscale=20), house, .3)
    for x in (-1.45, 1.45): window(house, x, -d / 2 - .01, 1.5, .95, .95, i)
    box((.85, .08, 1.75), (0, -d / 2 - .01, .9), mat('door'), house); box((1.5, .9, .1), (0, -d / 2 - .5, 2.0), cap, house); [cyl(.05, 1.95, (x, -d / 2 - .85, 0), mat('frame'), house, 12) for x in (-.65, .65)]
    S.windows.append((f'win{i}', loc)); S.housewin = f'win{i}'
    box((g, Dp - 3, .03), (0, 1.4, .02), mat('paver', '#a3694c', .85, bump=.5, bscale=20), e, .005)
    p = e.matrix_basis; S.compound = e; return e
def set_gates(p): # p=1 closed
    for o, s in S.gates: o.rotation_euler.z = -s * (1 - p) * 1.45
def strings():
    k = 0
    for y in (-7.5, -4, -.5, 3, 6.5, 10):
        for a in (0, 1):
            y1 = y + (1.8 if a else -1.2); x0, x1 = -2.75, 2.75; z = 3.35; sag = .75; pts = [(x0 + (x1 - x0) * t / 24, y + (y1 - y) * t / 24, z - sag * (1 - (2 * t / 24 - 1) ** 2)) for t in range(25)]
            if a: pts = [(-p[0], p[1], p[2]) for p in pts]
            objs = [curve(pts, .012, mat('wire', '#111111', .5))]; m = mat(f'str{k}', '#fff2d6', .3, 0, 0, '#ffc06a')
            for t in range(1, 24, 2): objs.append(ball(.05, (pts[t][0], pts[t][1], pts[t][2] - .07), m, None, 2))
            L = light('POINT', (0, (y + y1) / 2, z - sag - .15), 0, '#ffb861', .5); S.strings.append((f'str{k}', y, L)); S.strobj.append((y, objs)); k += 1
def world(top, hor, strength=1, stars=0):
    w = D.worlds.get('w') or D.worlds.new('w'); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = .0; cr.color_ramp.elements[0].color = lin(hor); cr.color_ramp.elements[1].position = .55; cr.color_ramp.elements[1].color = lin(top)
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength; nt.links.new(bg.outputs[0], o.inputs[0]); S.ramp = cr; S.bg = bg
def mix(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b))
def build():
    for o in list(D.objects): D.objects.remove(o)
    earth = mat('earth', '#9c5a3a', .95, bump=.9, bscale=9); tar = mat('tar', '#2f3034', .8, bump=.35, bscale=24); side = mat('side', '#b7a58c', .9, bump=.4, bscale=16)
    box((120, 120, .2), (0, 30, -.13), earth, bevel=0); box((4.0, 46, .06), (0, 6, -.02), tar, bevel=.01)
    for s in (-1, 1): box((.75, 46, .16), (s * 2.38, 6, .03), side, bevel=.03)
    for k in range(22): box((.09, .8, .01), (0, -16 + k * 2, .015), mat('line', '#efe7da', .8), bevel=0)
    H = math.pi / 2
    hero_shop((-4.35, 0, 0), H); compound((2.85, 3.2, 0), -H)
    building('b1', (-4.3, -5.0, 0), H, 3.6, 2.8, 2.9, '#e0a13c', '#77716a', 'shop', '#2f6f4e'); building('b2', (-4.4, 4.6, 0), H, 3.4, 2.8, 3.9, '#8fb3a8', '#8d3b2a'); building('b3', (-4.4, 8.9, 0), H, 3.6, 2.8, 2.7, '#d9785a', '#6d6a66', 'shop', '#f3e9d8'); building('b4', (-4.6, 13.4, 0), H, 3.6, 3, 3.6, '#e9d7b0', '#8d3b2a')
    building('b5', (4.3, -3.2, 0), -H, 3.4, 2.8, 2.8, '#5f8fae', '#77716a', 'shop', '#e8b13a'); building('b6', (4.4, -7.6, 0), -H, 3.6, 2.8, 3.8, '#e8cfa6', '#8d3b2a'); building('b7', (4.6, 10.0, 0), -H, 3.6, 3, 2.9, '#c9654b', '#77716a', 'shop', '#efe7da'); building('b8', (4.6, 14.2, 0), -H, 3.6, 3, 3.7, '#a9bf9a', '#8d3b2a'); building('b9', (-4.4, -9.6, 0), H, 3.6, 2.8, 3.8, '#c98f6a', '#8d3b2a')
    for x, y, s, k in ((-3.0, -2.6, .85, 'round'), (3.0, -5.45, .85, 'palm'), (-3.1, 6.8, .8, 'round'), (7.6, 4.0, 1.5, 'palm'), (8.4, 6.6, 1.3, 'round'), (7.2, 0.4, 1.2, 'round'), (-7.4, 2, 1.7, 'palm'), (-7.6, -3, 1.4, 'round'), (-7.3, 7, 1.6, 'round'), (-3.2, 11.2, .9, 'palm'), (3.2, 7.75, .85, 'round'), (3.1, 12.2, .85, 'palm')): tree((x, y, 0), s, k)
    for y in (-6.6, 1.2, 8): # street lamps
        for s in (-1, 1):
            if s == 1 and y == 1.2: continue
            cyl(.045, 3.4, (s * 2.7, y + (1.15 if y == 1.2 else 0), 0), mat('pole', '#23262a', .4, .7), None, 12)
    strings()
    hill = [mat(f'hill{i}', c, .95, bump=1, bscale=1.2) for i, c in enumerate(['#4d6a40', '#456043', '#3d5547'])]; tiny = mat('tinywin', '#33343a', .4, 0, 0, '#ffb861'); S.tiny = tiny
    for (x, y, r, z, m) in ((-22, 46, 20, .55, 0), (14, 52, 22, .5, 1), (-2, 70, 30, .5, 2), (34, 62, 24, .5, 0), (-44, 64, 26, .5, 1)):
        ball(r, (x, y, -r * .12), hill[m], None, 5, (1, 1, z), .12)
        for _ in range(70): # houses on the hill
            a = R.uniform(math.pi, 2 * math.pi); q = R.uniform(.25, .92); px, py = x + r * q * math.cos(a), y + r * q * math.sin(a); pz = -r * .12 + r * z * math.sqrt(1 - q * q) * 1.0
            s = R.uniform(.5, .95); box((s * 1.5, s * 1.2, s), (px, py, pz + s * .2), mat('hh' + str(R.randrange(4)), ['#e9dcc4', '#d9a77c', '#c9cfc6', '#efe5d2'][R.randrange(4)], .8), bevel=0); box((s * 1.7, s * 1.4, .16), (px, py, pz + s * .75), mat('hr' + str(R.randrange(2)), ['#9a4a34', '#7d7670'][R.randrange(2)], .7), bevel=0)
            if R.random() < .8: box((s * .4, .06, s * .35), (px + R.uniform(-.3, .3) * s, py - s * .62, pz + s * .25), tiny, bevel=0)
    S.stars = []; S.starm = mat('sky', '#000000', .5, 0, 2, '#dfe6ff')
    for _ in range(230):
        a = R.uniform(-.1, math.pi + .1); z = R.uniform(.12, .95); q = math.sqrt(1 - z * z); S.stars.append(ball(R.choice([.07, .1, .1, .17]), (95 * q * math.cos(a), 95 * q * math.sin(a), 95 * z), S.starm, None, 1))
    for _ in range(60): # over the gate side
        a = R.uniform(-.9, .3); z = R.uniform(.2, .95); q = math.sqrt(1 - z * z); S.stars.append(ball(.1, (95 * q * math.cos(a), 95 * q * math.sin(a), 95 * z), S.starm, None, 1))
    S.key = light('AREA', (-.9, .4, 2.7), 0, '#ffd3a0', .8); S.key.rotation_euler = (Vector((2.05, 1.75, 1.0)) - Vector((-.9, .4, 2.7))).to_track_quat('-Z', 'Y').to_euler()
    S.sun = light('SUN', (0, 0, 20), 1, '#ffffff', .02, rot=(math.radians(55), 0, math.radians(40)))
    cam = D.cameras.new('cam'); S.cam = link(D.objects.new('cam', cam)); C.scene.camera = S.cam; cam.dof.use_dof = True; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
def look(pos, target, lens=35, f=1.0, focus=None, roll=0):
    p, t = Vector(pos), Vector(target); S.cam.location = p; q = (t - p).to_track_quat('-Z', 'Y'); S.cam.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler(); d = S.cam.data; d.lens = lens; d.dof.aperture_fstop = f; d.dof.focus_distance = (Vector(focus or target) - p).length
def windows(level, only=None):
    for i, (m, loc) in enumerate(S.windows): emit(m, level if not callable(level) else level(i, loc))
def night(k=1): # k: 1 deep night, 0 dusk
    world('#0b1230', '#3a2c4c', .55); S.ramp.color_ramp.elements[0].color = mix(lin('#a8604f'), lin('#27264a'), k); S.ramp.color_ramp.elements[1].color = mix(lin('#1d2c5c'), lin('#0b1436'), k)
    S.sun.data.energy = 1.0 + .5 * k; [setattr(o, 'hide_render', False) for o in S.stars]; emit('sky', 2.2 * k); S.sun.data.color = lin('#8fa8e8')[:3]; S.sun.data.angle = .05; S.sun.rotation_euler = (math.radians(50), 0, math.radians(35)); emit('tinywin', 5)
def day(warm=1):
    world('#4f9be8', '#ffe6c4', 1.15); [setattr(o, 'hide_render', True) for o in S.stars]; S.sun.data.energy = 5.2; S.sun.data.color = mix(lin('#fff4e0'), lin('#ffc27a'), warm)[:3]; S.sun.data.angle = .01; S.sun.rotation_euler = (math.radians(50), 0, math.radians(52)); emit('tinywin', 0)
def bulbs(fn): # fn(y)->0..1
    for m, y, L in S.strings: v = fn(y); emit(m, 7 * v); L.data.energy = 26 * v
def dukalit(v): emit('dukabulb', 9 * v); [setattr(l.data, 'energy', 42 * v) for l in S.dukalight]
def setup(w, h, spp):
    s = C.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .06; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.use_light_tree = False; c.blur_glossy = 1
    s.render.use_persistent_data = True; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
