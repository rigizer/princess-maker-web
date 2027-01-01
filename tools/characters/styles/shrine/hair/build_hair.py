"""Hair of the shrine style: straight black hair swept behind the ears and tied low with white paper and a red cord, one long tail, brow-length fringe,
cheek locks cut square, a snow-crystal hairpin. Tools and writer are the shared ones. Blender axes while building: Z up, face -Y, metres."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
TIE = np.array([0, .100, 1.292]); BZ = [1.285, 1.14, .99, .84, .69]
# ---- the line on which the tail hangs: plumb, pushed out by the back and by the hakama ----------------------------------------
from scipy.ndimage import gaussian_filter1d as GF1
_z = np.linspace(1.33, .36, 200); _y = np.array([yback(st(np.full(6, z), np.linspace(0, .05, 6))).max() for z in np.clip(_z, _gz[0], _gz[-1])]); _b = np.where(_z > 1.27, .0, _y); _b = .40 * np.maximum.accumulate(_b) + .60 * np.maximum(_b, .070); _y = np.maximum(GF1(np.maximum(_b + .016, np.where(_z > 1.22, TIE[1], 0)), 11, mode='nearest'), np.maximum(_y * (_z < 1.24), 0) + .010)
yaxis = lambda z: np.interp(-z, -_z, _y)
def tailN(p):
    """normals: the head's above, a round tube's for the tail"""
    k = ss(1.44, 1.33, p[..., 2])[..., None]; r = nrm(st(p[..., 0], np.maximum(p[..., 1] - yaxis(p[..., 2]) + .012, .004 - .25 * np.abs(p[..., 0])), .12 * np.hypot(p[..., 0], .02))); return nrm(proxyN(p) * (1 - k) + r * k)
for i, x in enumerate((.016, 0., -.016)): chain(f'back{i + 1}', [(x, yaxis(z) + .004, z) for z in BZ])
side_chains(); fringe_chains()
def tailW(P, *a_):
    z = P[..., 2]; W = np.zeros(z.shape + (NB,)); L = along(z, [1.325, 1.22, 1.07, .92, .77]); W[..., 0] = L[..., 0]; a = np.interp(P[..., 0], [-.03, 0, .03], [2, 1, 0]); i = np.minimum(a.astype(int), 1); f = a - i; i0 = JN.index('hair_back1_1')
    for c_ in range(3):
        m = np.where(i == c_, 1 - f, 0) + np.where(i + 1 == c_, f, 0)
        for l in range(4): W[..., i0 + c_ * 4 + l] = m * L[..., l + 1]
    return W.reshape(-1, NB)
# ---- fringe: six broad locks that overlap, a shorter dark layer behind them so that no forehead shows between, a few hairs ---------------
def broad(x, w, dz, bend, lift, tl, sk, strip, lit=1., n=20, tip=.016, pw=3., line=.5, nf=6, sq=.55):
    th = np.arctan2(x, .094) * 1.06; d1 = zdir(th, FRZ + dz); t = np.linspace(0, 1, 70); d = dome(d1, t, WH['swirl'] * .6); off = (.0045 + lift * ss(.1, .5, t)) * np.sin(np.pi * t ** 1.5) ** .9 * ss(1.0, .8, t) - .004 * ss(.82, 1, t) - .002 * ss(.2, 0, t)
    p = env(d, off); e = nrm(np.cross([0, 0, 1.], envN(d))); p = p + e * (bend * ss(.55, 1, t) ** 1.7)[:, None]; p, f, L = resample(p, n, 1.3); wd = w * np.interp(f, [0, .12, .45, 1], [.22, .42, .92, 1]) * (1 - np.clip((f - 1 + tip / L) / (tip / L), 0, 1) ** pw * sq)
    sweep(np.stack([p] * 3), wd, np.minimum(.003 + .13 * wd, .0078) * (.25 + .75 * ss(.08, .4, f)) * ss(1., .9, f) ** .7, paint.FRINGE[strip], 1 - (1 - f) * L / SSPAN, fringeW, nf=nf, closed=int(n * .5), tilt=D(tl) * ss(.15, .5, f), line=line * ss(.45, .7, f), lit=lit * (.80 + .20 * ss(.30, .62, f)), fringe=True, mirror=x < 0, tag='fringe', back_lit=.3, tip_cap=True)
for i, (x, dz) in enumerate(((.060, .010), (.028, .014), (-.006, .015), (-.040, .014), (-.070, .008))): broad(x, .046, dz, 0, -.0035, 0, 0, 6 + i, .60, n=14, line=0, nf=4)
for i, a in enumerate(((.0040, .053, .0016, -.001, .0032, 3), (.0400, .030, .0030, .000, .0005, -4), (.0665, .043, -.0035, .001, .0030, -8), (-.0300, .029, .0006, .001, .0004, -3), (-.0565, .046, .0012, .001, .0032, 6), (-.0830, .030, -.0078, .000, .0006, 9))): broad(*a[:4], a[4], a[5], 0, i, tip=.010, sq=.24)
for x, dz, b in ((.030, .010, .001), (-.0315, .011, -.001)): broad(x, .0060, dz, b, .0050, 0, 0, 10, n=14, tip=.03, pw=1.5, nf=2, line=.3)
# ---- cheek locks: flat bands turned to the front, even width, cut straight across; a second, longer band lies behind and outside ------------
SHEEN = np.where(np.arange(20) < 6, 1., 0.)          # the underside of a turned band starts at ring 8: no highlight there
FACE_TURN = json.loads(os.environ.get('SIDE_TILT', '[-42,-34]'))
for s in (1, -1):
    flat = lambda f: .45 + .55 * ss(0, .35, f); turned = lambda t_, n: D(t_) * s * ss(.25, .55, np.linspace(0, 1, n))
    lock(s, D(68), [[.1085, -.034, 1.523], [.1055, -.044, 1.47], [.1020, -.050, 1.42], [.0995, -.053, 1.37], [.0985, -.056, 1.31]], dict(mid=1.318, short=1.345, long=1.290), .032, paint.LONG[9], 0, 0, 0, FACE_TURN[1], amp=0, n=20, tag='side', span=LSPAN, width=flat, tip_cap=True, gloss=SHEEN)
    lock(s, D(63), [[.1060, -.046, 1.523], [.1025, -.055, 1.47], [.0985, -.060, 1.42], [.0960, -.062, 1.37], [.0950, -.063, 1.32]], dict(mid=1.346, short=1.364, long=1.328), .030, paint.LONG[10], 0, 0, 0, 2, amp=0, n=20, tag='side', span=LSPAN, width=flat, tip_cap=True, gloss=SHEEN)          # closes the view from the side
    lock(s, D(54), [[.101, -.060, 1.523], [.0970, -.0700, 1.48], [.0920, -.0725, 1.44], [.0936, -.0750, 1.41], [.0945, -.0765, 1.36]], dict(mid=1.366, short=1.380, long=1.352), .036, paint.FRINGE[3 if s > 0 else 7], 0, 0, 0, FACE_TURN[0], amp=0, n=20, fr=True, tag='cheek', span=SSPAN, width=flat, tip_cap=True)
# a thin layer in front of the ear: it closes the side between the cheek locks and the hair that runs back to the tie
for s in (1, -1):
    for th_, pts, tz, w_, bx in ((94, [[.1115, .012, 1.523], [.1140, .014, 1.47], [.1120, .018, 1.43], [.1060, .025, 1.39], [.0990, .034, 1.35]], dict(mid=1.346, short=1.358, long=1.334), .060, 5), (80, [[.1095, -.020, 1.523], [.1115, -.022, 1.47], [.1085, -.020, 1.42], [.1035, -.016, 1.37], [.0990, -.012, 1.33]], dict(mid=1.332, short=1.346, long=1.316), .060, 2)):
        lock(s, D(th_), pts, tz, w_, paint.LONG[bx], 0, 0, 0, 0, amp=0, n=20, tag='side', span=LSPAN, width=lambda f: (.45 + .55 * ss(0, .35, f)) * (1 - .22 * ss(.80, 1, f)), tip_cap=True, line=.45 * ss(.35, .6, np.linspace(0, 1, 20)))
# ---- head to tie: every clump runs from the whorl over the head, then turns to the tie under the back of the skull ------------------------
def skull(p, gap):
    """never inside the head or the neck"""
    r = np.array([.0965, .1085, .128]) + gap; c = np.array([0, .008, 1.497]); q = (p - c) / r; l = np.linalg.norm(q, axis=-1, keepdims=True); p = np.where(l < 1, c + q / np.maximum(l, 1e-6) * r, p)
    a = np.stack([p[..., 0], p[..., 1] - .0135], -1); l = np.linalg.norm(a, axis=-1, keepdims=True); w = ss(1.40, 1.37, p[..., 2])[..., None]; b = a / np.maximum(l, 1e-6) * np.maximum(l, .056 + gap); a = a * (1 - w) + b * w; return st(a[..., 0], a[..., 1] + .0135, p[..., 2])
def swept(th, w, box, lift, lit, n=26, line=.5, nf=6):
    s = np.sign(th) or 1; a = abs(th); d1 = dirv(D(th), D(84)); pd, _ = on_dome(d1, 40, lift=.005, swirl=WH['swirl'] * s * (a < 175)); pd = pd + envN(nrm(pd - C)) * (lift * ss(.1, .6, np.linspace(0, 1, 40)) - .003 * ss(.45, .1, np.linspace(0, 1, 40)))[:, None]; p0 = pd[-1]; k = (180 - a) / 110
    end = TIE + np.array([s * .019 * np.sin(k * np.pi / 2), .016 * np.cos(k * np.pi / 2), .006]); t = np.linspace(0, 1, 60)[1:, None]; dn = nrm(pd[-1] - pd[-3]); h1 = .075 + .05 * k
    c1 = p0 + dn * h1 + np.array([0, .02 * k, .0]); c2 = end + np.array([s * .020 * k, -.008 * k, .050 + .012 * (1 - k)]); b = (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * c1 + 3 * t * t * (1 - t) * c2 + t ** 3 * end; b = skull(b, .006 + lift); b = b + np.array([s, 0, 0]) * (.0035 * (k > .6) * np.exp(-((b[:, 1] - .03) / .03) ** 2 - ((b[:, 2] - 1.42) / .04) ** 2))[:, None]          # room for the ear
    p, f, L = resample(np.concatenate([pd, b]), n, 1.05); wd = w * np.interp(f, [0, .15, .35, .62, .85, 1], [.30, .62, .95, 1, .62, .30])
    sweep(np.stack([p] * 3), wd, np.minimum(.004 + .17 * wd, .010) * (.18 + .82 * ss(.06, .36, f)), box, 1 - (1 - f) * L / LSPAN - .30, head_only, nf=nf, closed=None, tilt=D(7) * s * (a < 175), line=line * ss(.1, .3, f), lit=lit * (1 - .28 * ss(.80, 1, f)), mirror=s < 0, tag='swept', proxy=tailN)
for a in (180, 150, 120):
    for s in ((1,) if a == 180 else (1, -1)): swept(s * a, .066, paint.LONG[6], -.0035, .55, n=14, nf=4, line=0)          # under layer: no scalp between the clumps
for i, (a, w, lf) in enumerate(((180, .042, .0035), (160, .044, .001), (139, .043, .0035), (118, .050, .0012), (98, .050, .0040), (84, .046, .0032))):
    for s in ((1,) if a == 180 else (1, -1)): swept(s * a, w, paint.LONG[(i * 3 + (s < 0)) % 8], lf, 1. if i % 2 == 0 else .92)
for a, w in ((149, .010), (108, .009)):
    for s in (1, -1): swept(s * a, w, paint.LONG[4], .0075, 1., n=15, nf=3, line=.35)
# ---- the tail: full below the tie and at the waist, then thinning in staggered leaf-shaped ends; the line sways gently behind the back ------
def tail_y(z):
    """upright inside the paper, then along the back"""
    return yaxis(TIE[2]) + (yaxis(z) - yaxis(TIE[2])) * ss(.030, .075, TIE[2] - z)
def clear_sweep(q):
    """behind everything the tail passes over when it swings sideways, not only behind what it covers at rest"""
    z = np.clip(q[..., 2], _gz[0], _gz[-1]); r = .012 + .050 * ss(1.15, .75, q[..., 2]); y = np.max([yback(st(z, np.minimum(np.abs(q[..., 0] + r * k), _gx[-1]))) for k in np.linspace(-1, 1, 9)], 0); q = q.copy(); q[..., 1] = q[..., 1] + np.maximum(y + .006 - q[..., 1], 0) * ss(1.255, 1.215, q[..., 2]); return q
def tail(ang, w, box, dz, lay=0., lit=1., n=30, sway=0., nf=6, shape=None, out=0.):
    a = D(ang); Ps = []
    for k in LEN:
        zt = TIP[k] + dz * (1 if k != 'short' else .5); f = np.linspace(0, 1, 160); z = TIE[2] + .012 - f * (TIE[2] + .012 - zt); q = TIE[2] - z
        sp = np.interp(q, [-.02, .02, .08, .20, .34, .60, .95], [.016, .018, .040, .060, .066, .058, .048]); dp = np.interp(q, [-.02, .034, .08, .20, .34, .60, .95], [.013, .0145, .038, .050, .044, .026, .015]); g = ss(.80, 1, f)
        x = (sp + out * ss(.0, .25, q)) * np.sin(a) * (1 - .12 * g) + (.007 * np.sin(q * 7.5 + .5) + sway * np.sin(q * 9. + ang)) * ss(.06, .35, q); y = tail_y(z) + dp * (np.cos(a) + .28 * ss(.03, .12, q)) - lay + .003 * np.cos(q * 9 + ang) * ss(.1, .3, q); Ps.append(resample(st(x, y, z), n, 1.15))
    p = np.stack([v[0] for v in Ps]); f = Ps[0][1]; L = Ps[0][2]; wd = w * (.40 + .60 * ss(0, .18, f)) * np.clip(1 - np.clip((f - .70) / .30, 0, 1) ** 2.4, 0, 1) ** .62; sweep(p, wd, np.minimum(.004 + .2 * wd, .0115) * np.minimum(1, wd / (w * .25)) ** .5, box, 1 - (1 - f) * L / LSPAN, tailW, nf=nf, closed=0, tilt=D(9) * np.sign(ang), line=.6 * ss(0, .1, f) * (1 - .4 * ss(.9, 1, f)), lit=lit * (.66 + .34 * ss(.02, .14, f)), mirror=ang < 0, tag='tail', proxy=tailN, post=lambda q: clear_sweep(clear_back(q, .006)), back_lit=.8)
for i, (a, w, dz) in enumerate(((4, .044, -.030), (34, .042, .020), (-30, .043, .006), (62, .040, -.012), (-60, .040, .034), (92, .038, .030), (-90, .038, -.020), (128, .040, .050), (-128, .040, .016), (180, .062, .060))): tail(a, w, paint.LONG[i % 8], dz, lit=1. if abs(a) < 100 else .8, sway=.0030 * (1 if i % 2 else -1), nf=6 if abs(a) < 100 else 4)
for a, w, dz in ((18, .012, .070), (-46, .011, .090), (48, .011, -.052)): tail(a, w, paint.LONG[4], dz, lay=-.006, n=24, nf=3, sway=.003)
for a, w, dz, o in ((84, .0085, .16, .012), (-80, .0075, .24, .013)): tail(a, w, paint.LONG[4], dz, n=26, nf=3, sway=.007, out=o)          # two loose strands beside it
cap()
# crown: a small smooth button of hair where all clumps start, so that the outline has no dent there
u, v = np.meshgrid(np.arange(33), np.linspace(0, 1, 7)); d = dirv(u / 32 * 2 * np.pi, v * D(36) + 1e-4); d = nrm(d + (W0 - [0, 0, 1]) * .8); P = env(d, .0082 - .0085 * v ** 2); x0, x1, y0, y1 = paint.LONG[2]
hair.add(P.reshape(-1, 3), envN(d).reshape(-1, 3), st((x0 + 8 + np.abs((u / 32 * 5) % 2 - 1) * (x1 - x0 - 16)) / TS, 1 - (y0 + (.18 + .1 * v) * (y1 - y0)) / TS).reshape(-1, 2), head_only(P), st(0 * v, .8 + .2 * v, .3 + 0 * v, 1 + 0 * v).reshape(-1, 4), gridfaces(33, 7, True), 'crown')
exec(compile(open(HERE + '/ornaments.py').read(), 'ornaments.py', 'exec'))
SPRINGS = [(f'back{i + 1}', dict(stiffness=.55, drag=.45, gravity=.14, radius=.022, limit=2.6, inward=0)) for i in range(3)] + [(n_, dict(stiffness=.95, drag=.5, gravity=.08, radius=.012, limit=1, inward=0)) for n_ in ('sideL', 'sideR')] + [(n_, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for n_ in ('fringeL', 'fringeC', 'fringeR')]
exec(compile(open(HERE + '/hairwrite.py').read().replace("material('gown_main'", "material('gown_trim'"), 'hairwrite.py', 'exec'))          # paper and cord are white and crimson cloth of the trim picture
