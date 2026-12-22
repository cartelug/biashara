"""High-resolution key art from the film set.  python hero.py <outdir> <spp> [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv, args = [sys.argv[0]], sys.argv[1:]
from shots import *
HERO = {'b-xmas': (bx3, 4.6, 4.5), 'b-box': (bb2, 2.8, 2.75), 'b-ny': (bn3, 4.4, 3.6), 'c-xmas': (cx3, 3.8, 3.2), 'c-box': (cb3, 4.0, 1.9), 'c-ny': (cn2, 3.4, 2.75)}
CAM = { # position, target, lens, focus; raise = extra target height for feed and square, where the headline takes more of the sky
 'b-xmas': ((TC[0] + 1.9, TC[1] - 11.6, 2.4), (TC[0], TC[1], 5.0), 30, TC + (2.5,), .45), 'b-box': ((2.2, -.35, 1.5), (-4.35, .05, 3.85), 21, (-2.7, 0, 2), .25), 'b-ny': ((.1, -6.4, 1.9), (0, 3.4, 3.0), 27, (0, 3.4, 2.5), .7),
 'c-xmas': ((-1.15, 1.15, .85), (3.0, 2.4, 2.5), 25, (2.05, 1.75, 1.1), .3), 'c-box': ((-1.35, 4.3, 1.35), (2.2, 2.0, 2.3), 25, (2.05, 1.75, 1.1), .25), 'c-ny': ((-.35, -7.3, 1.15), (.3, 8, 6.6), 25, (.55, -3.6, 1.1), .9)}
WIDE = {'b-xmas': ((-1.3, 2.2, 2.2), (-3.0, 13.2, 3.3), 30, TC + (2,)), 'b-box': ((2.1, -.6, 1.7), (-4.35, -2.1, 2.4), 19, (-2.7, 0, 2)), 'b-ny': ((.35, -5.2, 2.0), (-1.75, 3.4, 2.95), 26, (0, 3.4, 2.5)),
        'c-xmas': ((-1.35, .75, .95), (3.0, 3.35, 2.15), 24, (2.05, 1.75, 1.1)), 'c-box': ((-1.0, 2.6, 1.3), (2.2, 3.1, 1.75), 24, (2.05, 1.75, 1.1)), 'c-ny': ((-1.0, -7.3, 1.2), (-1.5, 8, 5.0), 24, (.55, -3.6, 1.1))}
SIZE = {'tall': (1440, 2560), 'feed': (1520, 1900), 'square': (1200, 1200), 'wide': (1920, 1080)}
if __name__ == '__main__':
    od, spp = args[0], int(args[1]); os.makedirs(od, exist_ok=True)
    for k in HERO:
        fn, d, t = HERO[k]
        for kind, (W, H) in SIZE.items():
            n = f'{k}-{kind}'
            if args[2:] and not any(n.startswith(a) for a in args[2:]): continue
            if spp < 10: W, H = W // 4, H // 4
            setup(W, H, spp); base(); fn(cl(t / d), t); cd = S.cam.data
            if kind == 'wide':
                p, g, l, f = WIDE[k]; cd.sensor_fit = 'HORIZONTAL'; GS.location = (14, 6.6, 8.6)
                if k == 'c-box': tint(FOOT, False); [tint(x, False) for x in KIDS]; GUARD.rotation_euler.z = math.radians(-105)
            else: p, g, l, f, up = CAM[k]; cd.sensor_fit = 'VERTICAL'; g = (g[0], g[1], g[2] + (up if kind != 'tall' else 0)); GS.location = (14, 2.6, 10.4)
            if k == 'c-ny' and kind != 'wide': [setattr(o.location, 'z', o.location.z - {'tall': .6, 'feed': 1.2, 'square': 2}[kind]) for o, _, _ in FW]; nostr(-7.5, -4)
            if k == 'b-xmas' and kind != 'wide': nostr(3, 6.5, 10)
            look(p, g, l, 1.4, f); GS.rotation_euler = (S.cam.location - GS.location).to_track_quat('-Y', 'Z').to_euler()
            C.scene.render.filepath = f'{od}/{n}.jpg'; bpy.ops.render.render(write_still=True); print('>>', n, flush=True)
