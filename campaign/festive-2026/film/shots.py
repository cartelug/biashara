"""Shots for the six films. Each shot is a function of p (0..1) and t (seconds) that poses the whole street.
   python shots.py <outdir> <width> <spp> <fps> [film-shot ...]   |  --test renders 3 frames a shot"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
cl = lambda x: max(0., min(1., x)); pr = lambda t, a, d: cl((t - a) / d); io = lambda x: x * x * x * (x * (6 * x - 15) + 10); out = lambda x: 1 - (1 - x) ** 4
bk = lambda x: 0 if x <= 0 else 1 + 2.6 * (x - 1) ** 3 + 1.6 * (x - 1) ** 2
L = lambda a, b, p: tuple(x + (y - x) * p for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * p
build()
TAXI = taxi((-1.0, 5.5, 0), 0); GUARD = person((2.05, 1.75, 0), -math.pi / 2); GARM = S.arm; radio = box((.05, .05, .2), (0, -.05, -.5), mat('boot'), GARM[1], .01); cyl(.006, .16, (0, -.05, -.42), mat('boot'), GARM[1], 6)
KEEP = person((-2.35, -1.75, 0), math.pi / 2, '#c32f2e', '#2b3550', skin='#4a2f20', guard=False)
KIDS = [person((-1.1, 1.0, 0), math.radians(160), '#e8b13a', '#2b5fa8', skin='#5a3a28', guard=False), person((1.0, 5.2, 0), math.radians(-20), '#2f6f4e', '#7a3f8c', skin='#4a2f20', guard=False)]
for k in KIDS: k.scale = (.78,) * 3
FOOT = empty('football'); ball(.17, (0, 0, 0), mat('fbw', '#f7f5ef', .35), FOOT, 3)
for d in [(0, 0, 1), (0, 0, -1)] + [(math.cos(a * 1.2566) * .894, math.sin(a * 1.2566) * .894, .447 * q) for q, o in ((1, 0),) for a in range(5)] + [(math.cos(a * 1.2566 + .628) * .894, math.sin(a * 1.2566 + .628) * .894, -.447) for a in range(5)]:
    ball(.062, tuple(x * .125 for x in d), mat('fbk', '#17181a', .4), FOOT, 2)

# ---- the red thread
def path_len(p): return sum((Vector(a) - Vector(b)).length for a, b in zip(p, p[1:]))
TC = (0, 13.2)
road = [(.55 * math.sin(y * .55) + .15, y, .07) for y in [-16 + k * .25 for k in range(108)]]
hel = []
for k in range(361):
    q = k / 360; a = -math.pi / 2 + q * 2 * math.pi * 9; r = 2.05 * (1 - q) ** .92; hel.append((TC[0] + r * math.cos(a), TC[1] + r * math.sin(a), .35 + 5.1 * q))
join = [L(road[-1], hel[0], k / 8) for k in range(1, 8)]; join = [(x, y, z) for x, y, z in join]
RP = road + join + hel; ROPE = curve(RP, .09, rope_mat('rope', '#d0242a', path_len(RP)), kind='POLY'); ROPE.data.bevel_factor_mapping_end = 'SPLINE'; ROPE.data.bevel_factor_mapping_start = 'SPLINE'
RL = path_len(RP); RROAD = path_len(road) / RL
BAUB = []
for k in range(46):
    q = (k + .5) / 46 * .93; i = len(road) + len(join) + int(q * 360); x, y, z = RP[i]; c = k % 4
    m = [mat('bw', '#fff8ec', .25, coat=.8), mat('bg', '#d9b05a', .18, 1), mat('bk', '#17181b', .15, coat=1), mat('bl', '#ffe1ab', .3, 0, 6, '#ffb95c')][c]; BAUB.append(((path_len(RP[:i + 1]) / RL - RROAD) / (1 - RROAD), ball([.15, .15, .13, .07][c] * (1.1 - .45 * q), (x, y, z - .17), m, None, 3)))
def star3d(R0, m, loc):
    v = [(0, -.28 * R0, 0), (0, .28 * R0, 0)]; f = []
    for k in range(10): a = math.pi / 2 + k * math.pi / 5; r = R0 if k % 2 == 0 else R0 * .42; v.append((r * math.cos(a), 0, r * math.sin(a)))
    for k in range(10): f += [(0, 2 + k, 2 + (k + 1) % 10), (1, 2 + (k + 1) % 10, 2 + k)]
    return meshobj('star', v, f, m, None, loc)
STAR = star3d(.62, mat('starm', '#ffd27a', .2, .6, 1.6, '#ffb545'), (TC[0], TC[1], 5.95)); STARL = light('POINT', (TC[0], TC[1] - .7, 5.9), 0, '#ffc36b', .3); TREEL = light('POINT', (TC[0], TC[1], 2.2), 0, '#ffb760', .5)
# ---- the shop, tied like a present
def bez(pts): return pts
bandV = [(0, 1.75, .1), (0, 1.75, 2.95), (0, 1.2, 3.02), (0, -1.45, 3.2), (0, -1.68, 3.16), (0, -1.68, .12)]
bandH = [(-2.16, 1.6, 2.98), (-2.16, -1.55, 2.98), (-2.16, -1.68, 2.98), (2.16, -1.68, 2.98), (2.16, -1.55, 2.98), (2.16, 1.6, 2.98)]
WRAP = [curve(b, .085, rope_mat('rope' + str(i), '#d0242a', 9), S.duka) for i, b in enumerate((bandV, bandH))]
def bow(parent, loc, s, m):
    e = empty('bow', loc, 0, parent)
    for d in (-1, 1):
        for k, (w, h) in enumerate(((1.25, .85), (.95, .5))):
            curve([((0, 0, 0), (0, -.05 * k, 0), (d * .3, -.25, h * .9)), ((d * w * .75, -.3, h * 1.15), (d * w, -.28, h * .9), (d * w * 1.18, -.25, h * .55)), ((d * w * .6, -.12, -.02), (0, -.02, 0), (0, 0, 0))], .085, m, e, kind='BEZ', res=16)
        curve([((0, 0, 0), (0, -.06, 0), (d * .2, -.12, -.2)), ((d * .3, -.16, -.5), (d * .52, -.14, -.78), (d * .62, -.13, -.9))], .085, m, e, kind='BEZ', res=12)
    ball(.17, (0, -.08, 0), m, e, 3, (1, .8, .9)); e.scale = (s,) * 3; e['s'] = s; return e
BOW = bow(S.duka, (0, -1.74, 3.05), 1, MATS['rope0'])
BOWS = []
for n in ('b1', 'b2', 'b3', 'b5', 'b7'):
    o = D.objects[n]; b = bow(o, (0, -1.62, 3.0 if n != 'b2' else 3.6), .72, MATS['rope0']); BOWS.append(b)
# ---- 2027 written in the thread, standing over the road
import re
SVG = 'M -520 330 C -300 470 -40 420 70 230 C 110 70 320 80 310 230 C 300 340 150 430 80 500 C 170 450 260 505 330 510 C 400 515 440 512 500 510 C 590 505 640 420 640 300 C 640 170 590 95 510 95 C 430 95 385 180 385 300 C 385 430 430 510 510 510 C 640 510 690 380 735 230 C 775 70 985 80 975 230 C 965 340 815 430 745 500 C 830 450 920 520 990 480 C 1050 440 1040 260 1065 130 C 1140 165 1240 140 1340 110 C 1250 230 1185 370 1180 480 C 1178 560 1300 560 1500 520 C 1700 480 1800 500 1920 470'
nums = [float(x) for x in re.findall(r'-?\d+', SVG)]; P2 = [(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]
K = 4.6 / 1400; YR = 3.4; seen = [0]
def tr(p, dep): return ((p[0] - 705) * K, YR + dep, 1.55 + (560 - p[1]) * K)
kn = [P2[0]] + P2[3::3]; hl = [P2[0]] + P2[2::3]; hr = P2[1::3] + [P2[-1]]
dep = [(-.09 if k % 2 else .09) for k in range(len(kn))]; Y27 = curve([(tr(a, d), tr(c, d), tr(b, d)) for a, c, b, d in zip(hl, kn, hr, dep)], .085, rope_mat('rope27', '#d0242a', 17), kind='BEZ', res=22); Y27.data.bevel_factor_mapping_end = 'SPLINE'
# ---- the guiding star, fireworks
GS = empty('gs', (0, 0, 0)); gm = mat('gsm', '#ffe7b8', .3, 0, 9, '#ffd694')
v = [(0, -.12, 0), (0, .12, 0)] + [((1 if k % 4 == 0 else 1.35 if k == 6 else 1.0 if k % 2 == 0 else .15) * math.cos(k * math.pi / 4), 0, (1.0 if k == 2 else 1.7 if k == 6 else .75 if k % 2 == 0 else .15) * math.sin(k * math.pi / 4)) for k in range(8)]
meshobj('gs', v, [t for k in range(8) for t in ((0, 2 + k, 2 + (k + 1) % 8), (1, 2 + (k + 1) % 8, 2 + k))], gm, GS)
FW = []
def firework(i, col, n=120):
    m = mat(f'fw{i}', '#000000', .5, 0, 0, col); v, f = [], []
    for k in range(n):
        z = 1 - 2 * (k + .5) / n; a = k * 2.39996; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(a), r * math.sin(a), z)); u = d.orthogonal().normalized(); w = d.cross(u); q = R.uniform(.88, 1.0); b = len(v); s = .02
        v += [tuple(d * .62 * q)] + [tuple(d * .97 * q + (u * math.cos(g) + w * math.sin(g)) * s) for g in (0, 2.09, 4.19)] + [tuple(d * q)]; f += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b, b + 3, b + 1), (b + 4, b + 2, b + 1), (b + 4, b + 3, b + 2), (b + 4, b + 1, b + 3)]
    o = meshobj('fw', v, f, m); l = light('POINT', (0, 0, 0), 0, col, 2); FW.append((o, f'fw{i}', l))
for i, c in enumerate(['#ff4a3d', '#ffc35a', '#fff0d0', '#ff7a4a', '#ffd27a', '#ff3b46']): firework(i, c)
def fire(t, bursts, P=1): # bursts: (index, t0, pos, radius)
    for i, t0, pos, rad in bursts:
        o, m, l = FW[i]; q = t - t0; on = 0 <= q < 2.4; o.hide_render = not on
        if not on: l.data.energy = 0; continue
        e = 1 - math.exp(-3.1 * q); o.location = (pos[0], pos[1], pos[2] - .5 * q * q * rad * .16); o.scale = (rad * max(.03, e),) * 3; a = math.exp(-1.35 * q) * (1 if q > .08 else q / .08); emit(m, 17 * a); l.location = (pos[0] * .5, pos[1] * .45, pos[2]); l.data.energy = 26000 * a * P
# ---- the present and the street clock
GIFT = empty('gift', (.1, 1.2, 0), math.radians(24)); iv = mat('ivory', '#f6f1e4', .55); au = mat('gold', '#d9b05a', .22, 1); s_ = 1.5
box((s_, s_, .06), (0, 0, .04), iv, GIFT)
for x, y, w, d in ((0, -s_ / 2, s_, .05), (0, s_ / 2, s_, .05), (-s_ / 2, 0, .05, s_), (s_ / 2, 0, .05, s_)): box((w, d, 1.1), (x, y, .57), iv, GIFT, .015)
for a in range(4): e = empty('f', (0, 0, 0), a * math.pi / 2, GIFT); box((.24, .02, 1.1), (0, -s_ / 2 - .03, .57), au, e, .004)
LID = empty('lid', (0, 0, 1.12), 0, GIFT); box((s_ + .14, s_ + .14, .24), (0, 0, .12), iv, LID, .02); box((.24, s_ + .17, .25), (0, 0, .123), au, LID, .006); box((s_ + .17, .24, .25), (0, 0, .123), au, LID, .006); gb = bow(LID, (0, 0, .34), .62, au)
GIFTL = light('POINT', (0, 0, .5), 0, '#ffd08a', .3, GIFT)
CLOCK = empty('clock', (0, 2.0, 0), 0); dk = mat('ckbody', '#14201a', .3, .5, coat=.4); br = MATS['brass']
lathe([(.34, 0), (.34, .12), (.2, .2), (.12, .5), (.09, 1.2), (.09, 2.6), (.16, 2.75)], (0, 0, 0), dk, CLOCK, 32); CF = empty('face', (0, 0, 3.75), 0, CLOCK)
lathe([(1.05, -.16), (1.12, -.12), (1.12, .12), (1.05, .16)], (0, 0, 0), dk, CF, 72, (math.pi / 2, 0, 0)); lathe([(1.0, .15), (1.09, .2), (1.13, .15), (1.0, .1)], (0, 0, 0), br, CF, 72, (math.pi / 2, 0, 0)); cyl(.99, .02, (0, -.155, 0), mat('dial', '#0d130f', .35, coat=.3), CF, 72, (math.pi / 2, 0, 0))
for k in range(60): a = k * math.pi / 30; q = k % 5 == 0; rr = .83 if q else .9; box((.05 if q else .014, .03, .2 if q else .06), (rr * math.sin(a), -.185, rr * math.cos(a)), br, CF, .004, rot=(0, a, 0))
HM, HH = empty('hm', (0, -.23, 0), 0, CF), empty('hh', (0, -.21, 0), 0, CF)
for o, l_, w, m in ((HM, .84, .055, mat('hand', '#fff8ea', .3, 0, .6)), (HH, .54, .085, br)): meshobj('hand', [(-w, -.012, 0), (0, -.02, l_), (w, -.012, 0), (0, -.012, -.16), (0, .012, 0)], [(0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 4, 2)], m, o)
cyl(.07, .06, (0, -.21, 0), br, CF, 32, (math.pi / 2, 0, 0)); CLK = light('AREA', (-1.5, -2.2, 1.6), 90, '#ffd9a0', 1, CF, (math.radians(62), 0, math.radians(-34)))
def tint(o, v):
    for c in [o] + list(o.children_recursive): c.hide_render = not v
def rope(p): # length drawn
    ROPE.hide_render = p <= 0; ROPE.data.bevel_factor_end = p
def baubles(t): # t: helix progress
    for q, o in BAUB: k = bk(cl((t - q - .004) / .05)); o.hide_render = k <= 0; o.scale = (max(k, .001),) * 3
def pfor(y): # rope parameter whose tip sits at this y on the road
    l = 0
    for a, b in zip(road, road[1:]):
        if b[1] >= y: return (l + (Vector(a) - Vector(b)).length * cl((y - a[1]) / (b[1] - a[1]))) / RL
        l += (Vector(a) - Vector(b)).length
    return RROAD
def nostr(*ys):
    for y, objs in S.strobj:
        for o in objs: o.hide_render = not ys or y in ys
    for m, y, l in S.strings:
        if not ys or y in ys: l.data.energy = 0
def tip(p):
    d = p * RL; 
    for a, b in zip(RP, RP[1:]):
        l = (Vector(a) - Vector(b)).length
        if d <= l: return L(a, b, d / l)
        d -= l
    return RP[-1]
def base():
    [setattr(o, 'hide_render', False) for _, ob in S.strobj for o in ob]; S.key.data.energy = 0
    rope(0); baubles(0); [setattr(o, 'hide_render', True) for o in [STAR, Y27] + WRAP + [f[0] for f in FW]]; [setattr(l.data, 'energy', 0) for l in [STARL, TREEL, GIFTL, CLK] + [f[2] for f in FW]]
    for o in [BOW, GIFT, CLOCK, FOOT, GS, KEEP] + BOWS + KIDS: tint(o, False)
    tint(S.booth, True)
    tint(TAXI, True); tint(GUARD, True); TAXI.location = (-1.32, 7.6, 0); TAXI.rotation_euler.z = 0; GUARD.location = (2.05, 1.75, 0); GUARD.rotation_euler.z = -math.pi / 2; GARM[0].rotation_euler = (0, .13, 0); GARM[1].rotation_euler = (0, -.13, 0)
    windows(0); bulbs(lambda y: 0); dukalit(0); set_shutter(0); set_gates(1); emit('gatelamp', 7); S.boothlight.data.energy = 45; [setattr(l.data, 'energy', 70) for l in S.gatelights]; MATS['tar'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8
def wet(): MATS['tar'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .24
def morning(side=1): day(); S.sun.rotation_euler.z *= side; emit('gatelamp', .25); S.boothlight.data.energy = 0; [setattr(l.data, 'energy', 0) for l in S.gatelights]

# ================================================================= FILMS
def bx1(p, t): # the thread runs up a dark street
    night(0); S.bg.inputs[1].default_value = 1.15; S.sun.data.energy = 1.6; wet(); tint(TAXI, False); q = io(cl(p * .98 + .02)); y = L(-11.5, -2.2, p * .55 + io(p) * .45); rope(pfor(y)); tp = tip(pfor(y)); look((tp[0] + .5 - .3 * p, y - 1.75 - .5 * p, .5 + .3 * p), (tp[0] * .8, y + 2.2, .72 + .55 * p), 24, .9, tp, .03)
    bulbs(lambda yy: 0); KEEP.location = (-2.35, -1.75, 0)
def bx2(p, t): # every light follows it
    night(.35); wet(); w = L(-9, 17, io(cl(p * 1.15))); lit = lambda y: io(cl((w - y) / 2.2)); bulbs(lit); windows(lambda i, l: 4.2 * lit(l[1])); dukalit(lit(0)); rope(pfor(min(w + 1.5, 10.9))); tint(KEEP, True); KEEP.rotation_euler.z = math.pi / 2; look((.35, L(-12.8, -10.6, io(p)), L(1.1, 3.0, io(p))), (0, 6, L(2.6, 2.95, p)), 29, .8, (0, L(-6, 2, p), 1.5)); nostr(-7.5)
def bx3(p, t): # and climbs into a tree
    night(.6); wet(); bulbs(lambda y: 1); windows(4.2); dukalit(1); h = io(cl(p / .72)); rope(RROAD + (1 - RROAD) * h); baubles(h); a = math.radians(L(-8, 12, io(p))); r = L(6.6, 11.8, io(p)); s = bk(pr(p, .7, .12)); STAR.hide_render = s <= 0; STAR.scale = (max(s, .001),) * 3; STAR.rotation_euler.z = (1 - out(pr(p, .7, .25))) * 4; STARL.data.energy = 160 * s; TREEL.data.energy = 320 * h
    TAXI.location = (-1.25, 6.0, 0); tint(TAXI, False); look((TC[0] + r * math.sin(a), TC[1] - r * math.cos(a), L(1.0, 2.7, io(p))), (TC[0], TC[1], L(1.7, 4.55, io(p))), L(27, 30, p), .8); nostr(6.5, 10)
def bb1(p, t): # the shutter comes down
    morning(); rope(0); s = io(pr(t, .5, 1.25)); set_shutter(s + .012 * math.sin(pr(t, 1.75, .4) * 9) * (1 - pr(t, 1.75, .4))); dukalit(.35 * (1 - pr(t, 1.2, .5))); tint(KEEP, True); KEEP.location = (-1.8, .95, 0); KEEP.rotation_euler.z = math.radians(L(65, 100, io(p))); tint(S.booth, False); nostr(-4, -.5, 3); look((L(2.2, 1.7, io(p)), L(-1.5, -.9, io(p)), 1.45), (-4.35, .1, 1.95), 25, 1.2, (-2.8, 0, 1.4)); tint(TAXI, False); tint(GUARD, False)
def bb2(p, t): # and is tied like a present
    morning(); set_shutter(1); tint(TAXI, False); tint(GUARD, False)
    for o, a in zip(WRAP, (.1, .55)): q = io(pr(t, a, 1.1)); o.hide_render = q <= 0; o.data.bevel_factor_end = q
    k = bk(pr(t, 1.6, .5)); tint(BOW, k > 0); BOW.scale = (max(k, .001),) * 3; tint(S.booth, False); nostr(-4, -.5, 3); a = math.radians(L(70, 92, io(p))); r = L(5.4, 5.9, io(p)); look((-4.35 + r * math.sin(a), -r * math.cos(a), L(2.2, 1.7, p)), (-3.9, .05, 2.35), 23, 1.2, (-2.7, 0, 2.4)); tint(KEEP, True); KEEP.location = (-1.8, .95, 0); KEEP.rotation_euler.z = math.radians(100)
def kick(t, per=1.15):
    n = int(t / per); u = (t / per) % 1; a, b = ((-.95, 1.35), (.85, 4.85)) if n % 2 == 0 else ((.85, 4.85), (-.95, 1.35)); FOOT.location = (*L(a, b, u), .2 + 1.15 * 4 * u * (1 - u) * .8); FOOT.rotation_euler = (t * 5, t * 2, 0)
    for i, k in enumerate(KIDS): h = abs(math.sin(math.pi * cl(1 - 3.2 * min(u if n % 2 == i else 1, (1 - u) if n % 2 != i else 1)))); k.location.z = .16 * h; k.rotation_euler.x = -.18 * h
def bb3(p, t): # the whole street rests
    morning(); set_shutter(1); [setattr(o, 'hide_render', False) for o in WRAP]; [setattr(o.data, 'bevel_factor_end', 1) for o in WRAP]; tint(BOW, True); BOW.scale = (1, 1, 1)
    for i, b in enumerate(BOWS): tint(b, True); k = bk(pr(t, .15 + i * .16, .45)); b.scale = (max(.001, .72 * k),) * 3
    tint(FOOT, True); [tint(k, True) for k in KIDS]; kick(t + .3); tint(KEEP, True); KEEP.location = (-2.2, -1.0, 0); KEEP.rotation_euler.z = math.radians(110); TAXI.location = (1.05, 11.5, 0); look((L(.9, .3, io(p)), L(-7.2, -11.6, io(p)), L(1.7, 3.3, io(p))), (-.3, 5, L(2.0, 2.9, p)), 28, 1.2, (0, 2, 1)); nostr(-7.5, -4)
def bn1(p, t): # midnight over the hills
    night(1); wet(); set_shutter(1); windows(lambda i, l: 3.4 if i % 2 else .8); bulbs(lambda y: 1); fire(t, [(0, .15, (-6, 42, 25), 9.5), (1, .7, (7, 46, 30), 11), (2, 1.35, (-1, 40, 22), 8), (5, 1.8, (-9, 48, 32), 10), (4, 2.35, (6, 42, 24), 9)]); look((L(-.5, .1, p), L(-10.5, -9.2, p), L(.9, 1.3, p)), (0, 8, L(5.2, 5.6, p)), 25, 1, (0, 3, 1.5)); tint(TAXI, False)
def bn2(p, t): # morning; the shutter goes up
    q = io(pr(t, .1, 1.7)); morning(); S.sun.rotation_euler = (math.radians(L(80, 57, q)), 0, math.radians(L(96, 66, q))); S.sun.data.energy = L(.6, 4.2, q); S.bg.inputs[1].default_value = L(.3, .75, q); set_shutter(1 - io(pr(t, .75, 1.3))); S.plaquetext.data.body = 'CLOSED'; dukalit(.8 * pr(t, 1.6, .5)); tint(KEEP, True); KEEP.location = (-1.8, .95, 0); KEEP.rotation_euler.z = math.radians(L(150, 70, io(pr(t, .5, 1.6)))); tint(TAXI, False); tint(GUARD, False); tint(S.booth, False); nostr(-4, -.5, 3); look((L(1.4, 1.9, io(p)), L(-.6, -1.2, io(p)), 1.5), (-4.35, .1, 1.95), 25, 1.2, (-2.8, 0, 1.4))
def bn3(p, t): # 2027
    morning(); dukalit(.8); q = io(pr(t, .15, 2.1)); Y27.hide_render = q <= 0; Y27.data.bevel_factor_end = max(q, .001); tint(KEEP, True); KEEP.location = (-2.2, -1.0, 0); KEEP.rotation_euler.z = math.radians(120); TAXI.location = (1.0, L(19, 7.6, io(p)), 0); look((L(-1.3, .15, io(p)), L(-3.4, -6.4, io(p)), L(1.1, 2.0, io(p))), (0, 3.4, L(2.5, 2.75, p)), 27, 1.2, (0, 3.4, 2.5)); nostr()
def cx1(p, t): # one by one the street goes to sleep
    night(1); wet(); order = [3, 7, 0, 5, 9, 2, 8, 4, 6, 1]; w = lambda i, l: 4.2 * (1 - pr(t, .35 + .24 * (order[i % 10]), .12)); windows(w); bulbs(lambda y: 1 - io(pr(t, 1.2 + (10 - y) * .06, .3))); dukalit(1 - pr(t, .9, .15)); set_shutter(1 if t > 1.2 else io(pr(t, .1, 1.0))); look((L(-6.8, -3.2, io(p)), L(-13.5, -10.5, io(p)), L(9.6, 6.6, io(p))), (.9, 2.2, 1.0), 31, 1.2, (2, 2, 1))
def cx2(p, t): # one light stays
    night(1); wet(); nostr(-4, -.5); S.key.data.energy = 60; windows(lambda i, l: 4.2 * (1 - pr(t, 1.2, .12)) if S.windows[i][0] == S.housewin else 0); set_shutter(1); GARM[1].rotation_euler = (L(0, -2.1, io(pr(t, 1.5, .8))), -.05, 0); GUARD.rotation_euler.z = math.radians(L(-50, -96, io(p))); look((L(-2.0, -1.55, io(p)), L(-3.4, .3, io(p)), L(3.1, 1.55, io(p))), (2.9, 2.55, L(1.3, 1.3, p)), L(25, 27, p), .9, (2.1, 1.8, 1.1)); tint(TAXI, False)
def cx3(p, t): # the guard and the star
    night(1); wet(); set_shutter(1); tint(TAXI, False); tint(GS, True); nostr(); S.key.data.energy = 95; k = bk(pr(t, .5, .7)); GS.location = (14.0, 3.7, 10.6); GS.scale = (max(.001, 1.5 * k * (1 + .06 * math.sin(t * 5))),) * 3; look((L(-.35, -.95, io(p)), L(.95, 1.2, io(p)), L(.8, .85, p)), (3.0, 2.25, L(1.75, 2.35, io(p))), 25, .9, (2.05, 1.75, 1.1)); GUARD.rotation_euler.z = math.radians(-96); GS.rotation_euler = (S.cam.location - GS.location).to_track_quat('-Y', 'Z').to_euler()
def cb1(p, t): # the box opens
    morning(-1); tint(GIFT, True); tint(TAXI, False); set_gates(0); q = out(pr(t, .7, .9)); sh = math.sin(t * 38) * .02 * pr(t, .2, .3) * (t < .7); GIFT.rotation_euler = (sh, sh, math.radians(24)); LID.location = (L(0, -1.15, q), L(0, .5, q), 1.12 + 1.9 * math.sin(min(1, pr(t, .7, 1.15)) * 2.55) * 1.0 if t > .7 else 1.12); LID.location.z = max(.05, LID.location.z); LID.rotation_euler = (0, -2.4 * pr(t, .7, 1.1), .5 * q); GIFTL.data.energy = 40 * pr(t, .7, .2); b = t - .78; tint(FOOT, b > 0)
    if b > 0: u = cl(b / 1.0); v = max(0, b - 1.0); FOOT.location = (L(.1, 1.55, u) + v * .9, L(1.2, 2.5, u) + v * .42, .5 + 2.1 * math.sin(math.pi * u * .94) if b < 1 else .18 + .75 * abs(math.sin(v * 3.4)) * math.exp(-v)); FOOT.rotation_euler = (b * 7, b * 4, 0)
    look((L(-1.3, -1.75, io(p)), L(-2.0, -2.7, io(p)), L(1.5, 1.9, io(p))), (L(.1, .8, io(p)), L(1.3, 1.9, io(p)), L(1.0, 1.55, io(p))), 25, 1.3, (0, 1.1, 1)); nostr(-4, -.5, 3)
def cb2(p, t): # the gate closes
    morning(-1); tint(TAXI, False); nostr(-.5, 3); tint(FOOT, True); [tint(k, True) for k in KIDS]; KIDS[0].location = (5.2, 2.5, .0); KIDS[1].location = (5.0, 4.0, 0); KIDS[0].rotation_euler.z = math.radians(-90 + 80); KIDS[1].rotation_euler.z = math.radians(170); u = pr(t, 0, 1.0); FOOT.location = (L(3.0, 4.6, out(u)), L(3.0, 3.2, u), .18 + .5 * abs(math.sin(u * 7)) * (1 - u)); FOOT.rotation_euler = (0, u * 9, 0); g = io(pr(t, .75, 1.25)); set_gates(g - .02 * math.sin(pr(t, 2.0, .35) * 9) * (1 - pr(t, 2.0, .35)) * (t > 2)); GUARD.rotation_euler.z = math.radians(L(-150, -95, io(pr(t, .9, 1.4)))); look((L(-2.9, -2.0, io(p)), L(3.5, 3.1, io(p)), L(1.9, 1.5, p)), (3.4, 2.95, 1.55), 25, 1.3, (2.8, 3, 1.1))
def cb3(p, t): # all well at the gate
    morning(-1); tint(TAXI, False); nostr(-.5, 3, 6.5); tint(FOOT, True); [tint(k, True) for k in KIDS]; h = abs(math.sin(t * 5.2)); KIDS[0].location = (1.45, 3.3, .13 + .12 * h); KIDS[0].rotation_euler.z = math.radians(-60); KIDS[1].location = (2.15, 4.1, .13); KIDS[1].rotation_euler.z = math.radians(-70); FOOT.location = (1.1, 3.75, .2 + .5 * h)
    GARM[0].rotation_euler = (L(0, -2.75, io(pr(t, .5, .6))), .1 + .28 * math.sin(max(0, t - 1.0) * 8) * (t > 1.0) * (t < 3.2), 0); GUARD.rotation_euler.z = math.radians(-125); look((L(-.55, -1.15, io(p)), L(3.7, 4.6, io(p)), L(1.2, 1.35, p)), (2.2, 2.0, L(1.45, 1.85, p)), 25, 1.3, (2.05, 1.75, 1.1))
def cn1(p, t): # the clock
    night(1); wet(); tint(CLOCK, True); CLK.data.energy = 90; bulbs(lambda y: 1); windows(3); dukalit(.8); tint(TAXI, False); u = io(pr(t, .1, 2.2)); HM.rotation_euler.y = -2 * math.pi * (1 - u) * 1.0; HH.rotation_euler.y = -math.pi / 6 * (1 - u); look((L(-.95, 0, io(p)), L(-.7, -2.6, io(p)), L(3.3, 3.35, p)), (0, 1.8, L(3.8, 3.95, p)), L(33, 29, p), .8, (0, 1.8, 3.75))
def cn2(p, t): # midnight, from behind the guard
    night(1); wet(); set_shutter(1); windows(2.6); bulbs(lambda y: 1); tint(TAXI, False); GUARD.location = (.55, -3.6, 0); GUARD.rotation_euler.z = math.pi; fire(t, [(1, .1, (-5, 42, 17), 9.5), (0, .6, (7, 46, 20), 9.5), (2, 1.2, (1, 40, 15), 8), (4, 1.75, (-8, 46, 21), 9.5), (5, 2.2, (6, 42, 16), 9), (3, 2.7, (-1, 44, 20), 9)], 1.3); look((L(-.15, -.35, p), L(-6.6, -7.3, io(p)), L(1.0, 1.15, p)), (.3, 8, L(4.9, 5.4, p)), 25, 1, (.55, -3.6, 1.1))
def cn3(p, t): # still on post
    night(1); wet(); S.key.data.energy = 95; set_shutter(1); windows(2.6); bulbs(lambda y: .8); tint(TAXI, False); GARM[1].rotation_euler = (L(0, -2.5, io(pr(t, .9, .5))), L(-.13, .42, io(pr(t, .9, .5))), 0); fire(t, [(1, .1, (15, 14, 20), 6), (0, .9, (17, 2, 22), 6.5), (2, 1.7, (16, 9, 21), 6), (5, 2.5, (17, 5, 19), 6)], .16); look((L(-.4, -1.05, io(p)), L(.8, 1.05, io(p)), L(.8, .9, p)), (3.0, 2.25, L(1.75, 2.35, p)), 25, .9, (2.05, 1.75, 1.1)); GUARD.rotation_euler.z = math.radians(-100)
FILMS = {'b-xmas': [(bx1, 1.8), (bx2, 3.4), (bx3, 4.6)], 'b-box': [(bb1, 2.6), (bb2, 2.8), (bb3, 4.4)], 'b-ny': [(bn1, 3.0), (bn2, 2.8), (bn3, 4.4)],
         'c-xmas': [(cx1, 3.4), (cx2, 3.2), (cx3, 3.8)], 'c-box': [(cb1, 3.0), (cb2, 2.8), (cb3, 4.0)], 'c-ny': [(cn1, 2.9), (cn2, 3.4), (cn3, 3.9)]}
def frame(fn, dur, t): base(); fn(cl(t / dur), t)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; od, w, spp, fps = a[0], int(a[1]), int(a[2]), float(a[3]); want = a[4:]; test = '--test' in sys.argv; os.makedirs(od, exist_ok=True); setup(w, w * 16 // 9, spp)
    for f, shots in FILMS.items():
        for i, (fn, dur) in enumerate(shots, 1):
            if want and not any(f'{f}-{i}'.startswith(x) for x in want): continue
            times = [dur * .12, dur * .5, dur * .97] if test else [k / fps for k in range(round(dur * fps) + 1)]; t0 = time.time()
            for k, t in enumerate(times):
                path = f'{od}/{f}-{i}_{k:04d}.jpg'
                if os.path.exists(path) and not test: continue
                frame(fn, dur, t); C.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
            print('>>', f, i, len(times), round(time.time() - t0, 1), flush=True)
