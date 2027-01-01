"""Hair: tapered volumetric clumps, bow, tiara, earrings.  Rerun: python build_hair.py [--notex]
Everything is generated here from params.json (numbers) and paint.py (textures); the bow also points at the outfit's own
gown_main painting.  Blender axes while building: Z up, the face looks along -Y, metres."""
import bpy, json, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paint
from paint import ss, S as TS
from scipy.interpolate import PchipInterpolator as PC, RegularGridInterpolator as RG
Pm = json.load(open(HERE + '/params.json'))
rng = np.random.default_rng(Pm['seed']); D = np.deg2rad
V = Pm['volume']; C = np.array([0, V['cy'], V['cz']]); RX, RYF, RYB, RZT, RZL, NE = (V[k] for k in ('rx', 'ryf', 'ryb', 'rzt', 'rzl', 'n'))
LEN = ('mid', 'short', 'long')
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def st(*a): return np.stack(np.broadcast_arrays(*[np.asarray(x, float) for x in a]), -1)
def rot(v, axis, ang):
    """Rodrigues: turn v about the unit axis by ang (broadcasts)"""
    ang = np.asarray(ang)[..., None]; return v * np.cos(ang) + np.cross(axis, v) * np.sin(ang) + axis * (v * axis).sum(-1, keepdims=True) * (1 - np.cos(ang))
# ---- envelope of the head part: a super-ellipsoid, fuller than a ball ---------------------------------------------
def dirv(th, ph):
    """th: azimuth, 0 front, + toward +X; ph: polar angle from the crown"""
    return st(np.sin(th) * np.sin(ph), -np.cos(th) * np.sin(ph), np.cos(ph) + 0 * th)
def radii(d): return st(RX + 0 * d[..., 0], np.where(d[..., 1] < 0, RYF, RYB), np.where(d[..., 2] > 0, RZT, RZL))
def envq(d):
    r = radii(d); return d * ((np.abs(d) ** NE).sum(-1) ** (-1 / NE))[..., None] * r, r
def envN(d):
    q, r = envq(d); return nrm(np.sign(q) * np.abs(q / r) ** (NE - 1) / r)
def env(d, off=0.):
    q, _ = envq(d); return C + q + envN(d) * np.asarray(off, float)[..., None]
def zdir(th, z):
    """direction on the envelope at azimuth th whose point has height z (below the centre the wall is nearly upright)"""
    ph = np.full(np.shape(th), np.pi / 2) if np.ndim(th) else np.pi / 2
    for _ in range(12): ph = ph + (env(dirv(th, ph))[..., 2] - z) / np.where(ph > np.pi / 2, RZL, RZT)
    return dirv(th, ph)
CYR = V['cy'] + .012
def proxyN(p):
    """one smooth normal field for the whole hair (proxy normals): the envelope's normal on the head,
    turning into a horizontal tube normal for what hangs"""
    d = nrm((p - C) / np.array([RX, (RYF + RYB) / 2, RZT])); d[..., 2] = np.maximum(d[..., 2], -.25); n = envN(nrm(d))
    r = nrm(nrm(st(p[..., 0], (p[..., 1] - CYR) * .9, 0 * p[..., 0])) + [0, 0, .12]); k = ss(C[2] + .015, C[2] - .10, p[..., 2])[..., None]
    return nrm(n * (1 - k) + r * k)
# ---- mesh store ---------------------------------------------------------------------------------------------------
class Store:
    def __init__(s): s.P = []; s.N = []; s.UV = []; s.W = []; s.C = []; s.F = []; s.n = 0; s.tag = []
    def add(s, P, N, UV, W, Cc, F, tag=''):
        P = np.broadcast_to(P, (3,) + P.shape[-2:]); s.P.append(P); s.N.append(N); s.UV.append(UV); s.W.append(W); s.C.append(Cc); s.F.append(np.asarray(F) + s.n)
        s.tag += [tag] * len(F); s.n += P.shape[1]
hair, bow, metal = Store(), Store(), Store()
def gridfaces(nu, nv, flip):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1)); a = (j * nu + i).ravel(); q = np.stack([a, a + 1, a + nu + 1, a + nu], 1)
    return np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]) if flip else np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
# ---- bones ----------------------------------------------------------------------------------------------------------
JN = ['head']; JP = {'head': (Pm['head_pivot'], None, None)}; NB = 48
def chain(name, pts, parent='head'):
    for i in range(len(pts) - 1):
        b = f'hair_{name}_{i + 1}'; JN.append(b); JP[b] = (list(map(float, pts[i])), parent, list(map(float, pts[i + 1]))); parent = b
def head_only(P, *a):
    w = np.zeros((int(np.prod(P.shape[:-1])), NB)); w[:, 0] = 1; return w
def along(z, knots):
    """soft weights of consecutive joints by height; knots descend"""
    k = len(knots); w = np.zeros(z.shape + (k,)); x = np.interp(-z, [-q for q in knots], np.arange(k)); i = np.minimum(x.astype(int), k - 2); f = x - i; f = f * f * (3 - 2 * f)
    np.put_along_axis(w, i[..., None], (1 - f)[..., None], -1); np.put_along_axis(w, (i + 1)[..., None], f[..., None], -1); return w
def chainW(name, knots):
    def fn(P, *a):
        z = P[..., 2]; i0 = JN.index(f'hair_{name}_1'); L = along(z, knots); W = np.zeros(z.shape + (NB,)); W[..., 0] = L[..., 0]; W[..., i0:i0 + L.shape[-1] - 1] = L[..., 1:]; return W.reshape(-1, NB)
    return fn
# ---- the clump: a lens-shaped section swept along a guide and tapered to a point ------------------------------------
def sweep(ctr, width, thick, box, vv, bones, *, nf=4, closed=0, tilt=0., round_=D(62), own=.3, line=.5, lit=1., gloss=1., fringe=False, back_lit=.45, mirror=None, twist=0., tag='', belly=.35, edge=.38, store=None, post=None):
    """ctr (3,n,3): guide for the three lengths.  width, thick (n,): section size.  vv (n,): texture v.  closed: first ring
    that has an underside (None = open strip).  tilt: turn of the section about the guide (radians, scalar or (n,))."""
    n = ctr.shape[1]; c = np.linspace(-1, 1, nf + 1); full = lambda x: np.broadcast_to(np.asarray(x, float), (n,))
    k0 = n if closed is None else closed; size = np.where(np.arange(n) >= k0, nf + 2, nf + 1); offs = np.concatenate([[0], np.cumsum(size)])
    Ps = []
    for L in range(3):
        p = ctr[L]; T = nrm(np.gradient(p, axis=0)); nout = proxyN(p); side = nrm(np.cross(T, nout)); up = nrm(np.cross(side, T))
        a = full(tilt) + full(twist); s2 = side * np.cos(a)[:, None] + up * np.sin(a)[:, None]; u2 = up * np.cos(a)[:, None] - side * np.sin(a)[:, None]
        rows = []
        for i in range(n):
            r = p[i] + s2[i] * (c[:, None] * width[i] / 2) + u2[i] * (thick[i] * (1 - c[:, None] ** 2))
            if i >= k0: r = np.concatenate([r, (p[i] - u2[i] * thick[i] * belly)[None]])
            rows.append(r)
        Ps.append(np.concatenate(rows) if post is None else post(np.concatenate(rows)))
        if L == 0:
            Ns = []; pn = []
            for i in range(n):
                ang = c * round_; o = u2[i] * np.cos(ang)[:, None] + s2[i] * np.sin(ang)[:, None]; q = proxyN(rows[i][:nf + 1]); Ns.append(nrm(o * own + q * (1 - own))); pn.append(q)
                if i >= k0: Ns.append(nrm(-u2[i] * .8 + nout[i] * .2)[None]); pn.append(nout[i][None])
            N = np.concatenate(Ns)
    under = np.mean(full(tilt)) < 0 if np.any(full(tilt)) else bool(mirror)          # which edge tucks under its neighbour
    P = np.stack(Ps); u = (c + 1) / 2; u = 1 - u if under else u; x0, x1, y0, y1 = box; pad = 3
    eg = 1 - edge * np.interp(u, [0, .25, .5, .8, 1], [1, .45, 0, 0, .3])                # occlusion along the tucked edge
    UV = []; Cc = []; ln = full(line); lt = full(lit); gl = full(gloss) * (.25 + .75 * ss(1.27, 1.42, ctr[0][:, 2]))
    for i in range(n):
        uu = (x0 + pad + u * (x1 - x0 - 2 * pad)) / TS; v_ = 1 - (y0 + np.clip(vv[i], .002, .998) * (y1 - y0)) / TS; UV.append(st(uu, v_)); al = 0. if fringe else 1.
        Cc.append(st(np.full(nf + 1, ln[i]), lt[i] * (1 - (1 - eg) * min(1., width[i] / .012)), gl[i], al))
        if i >= k0: UV.append(st((x0 + x1) / 2 / TS, v_)[None]); Cc.append(np.array([[ln[i], lt[i] * back_lit, 0., al]]))
    F = []
    for i in range(n - 1):
        a0, b0 = offs[i], offs[i + 1]
        for j in range(nf): F += [(a0 + j, a0 + j + 1, b0 + j + 1), (a0 + j, b0 + j + 1, b0 + j)]
        if i >= k0:
            ab, bb = a0 + nf + 1, b0 + nf + 1; F += [(a0, b0, bb), (a0, bb, ab), (ab, bb, b0 + nf), (ab, b0 + nf, a0 + nf)]
    F = np.array(F); tri = P[0][F]; fn_ = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(fn_, axis=1)
    if (fn_ * N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
    F = F[area > 1e-11]; W = bones(P[0]); (store or hair).add(P, N, np.concatenate(UV), W, np.concatenate(Cc), F, tag)
def resample(p, n, power=1.):
    """n points evenly spaced along a dense polyline p (m,3); power > 1 packs rings toward the tip"""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, 1, n) ** (1 / power) * s[-1]
    return st(*[np.interp(t, s, p[:, i]) for i in range(3)]), t / s[-1], s[-1]
# ---- flow over the head: every lock starts at the whorl -------------------------------------------------------------
WH = Pm['whorl']; W0 = dirv(D(WH['th']), D(WH['ph']))
def dome(d1, t, swirl):
    om = np.arccos(np.clip((W0 * d1).sum(), -1, 1)); d = (np.sin((1 - t) * om)[:, None] * W0 + np.sin(t * om)[:, None] * d1) / np.sin(om); return rot(d, W0, swirl * (1 - t) ** 2.2)
# ---- hanging hair: sections of the long mass by height -----------------------------------------------------------------
CT = Pm['curtain']; hwf, ycf, depf = (PC(CT['z'], CT[k]) for k in ('hw', 'yc', 'dep')); A0 = D(85)
def curtain(a, z, off=0.):
    """a: -1 (her right ear) .. 0 (back centre) .. 1; z: height"""
    zc = np.clip(z, CT['z'][0], CT['z'][-1]); hx = hwf(zc) / np.sin(A0); hy = depf(zc) / (1 - np.cos(A0)); th = a * A0
    p = st(hx * np.sin(th), ycf(zc) - hy * (1 - np.cos(th)), z); n = nrm(st(np.sin(th) * np.maximum(hy, .02), np.cos(th) * hx, 0 * z)); return p + n * np.asarray(off, float)[..., None]
GR = json.load(open(HERE + '/clearance.json')); _gx = np.array(GR['x']); _gz = np.array(GR['z'])
yback = RG((_gz, _gx), np.array(GR['y_back']), bounds_error=False, fill_value=None); yfront = RG((_gz, _gx), np.array(GR['y_front']), bounds_error=False, fill_value=None)
def soft_over(need, w_=.008): return w_ * np.log1p(np.exp(np.clip(need / w_, -30, 30)))
def clear_back(p, margin):
    """push backwards so the point stays `margin` behind the outfit's rearmost surface (table in clearance.json)"""
    q = st(np.clip(p[..., 2], _gz[0], _gz[-1]), np.clip(np.abs(p[..., 0]), 0, _gx[-1])); need = yback(q).reshape(p.shape[:-1]) + margin - p[..., 1]
    return p + st(0, soft_over(need) * ss(1.45, 1.37, p[..., 2]), 0)
def clear_front(p, margin):
    q = st(np.clip(p[..., 2], _gz[0], _gz[-1]), np.clip(np.abs(p[..., 0]), 0, _gx[-1])); need = p[..., 1] - (yfront(q).reshape(p.shape[:-1]) - margin)
    return p - st(0, soft_over(need) * ss(1.42, 1.35, p[..., 2]), 0)
WV = Pm['wave']
def wave(p, drop, phase, amp=1.):
    """soft S-waves that grow toward the tips.  Sideways each lock has its own phase; in depth all locks share one, so the
    layers keep their order"""
    a = WV['amp'] * amp * ss(.05, .30, drop); t = 2 * np.pi * drop / WV['length']; r = nrm(st(p[..., 0], p[..., 1] - CYR, 0 * drop)); s = st(-r[..., 1], r[..., 0], 0 * drop)
    return p + s * (a * np.sin(t + phase))[..., None] + r * (WV['amp'] * ss(.05, .30, drop) * .55 * np.cos(t + WV['depth_phase']))[..., None]
def tipcurl(p, f, out, side, lift=.35, start=.70):
    t = ss(start, 1., f) ** 1.6; r = nrm(st(p[..., 0], p[..., 1] - CYR, 0 * f)); s = st(-r[..., 1], r[..., 0], 0 * f)
    return p + r * (out * t)[..., None] + s * (side * t)[..., None] + st(0, 0, lift * abs(out) * t)
BK = Pm['back']; SD = Pm['side']
TIP = {'mid': BK['tip_z'], 'short': BK['short_tip_z'], 'long': BK['long_tip_z']}; STIP = {'mid': SD['tip_z'], 'short': SD['short_tip_z'], 'long': SD['long_tip_z']}
def taper(f, start=.55, power=1.8, root=.18, root_w=.45):
    """width profile: narrow root, full body, a leaf-shaped point at the tip (finite angle, no needle)"""
    u = np.clip((f - start) / (1 - start), 0, 1); return (root_w + (1 - root_w) * ss(0, root, f)) * (1 - u ** power) ** .85
LSPAN, SSPAN = paint.LSPAN, paint.SSPAN          # metres of hair that a long / short texture strip stands for
# ---- spring chains ----------------------------------------------------------------------------------------------------
BX = [-.8, -.4, 0, .4, .8]; BZ = [1.44, 1.33, 1.21, 1.08, .95]
for i, a in enumerate(BX): chain(f'back{i + 1}', [clear_back(curtain(np.array(a), np.array(z)), .012) for z in BZ])
def backW(P, *a_):
    z = P[..., 2]; W = np.zeros(z.shape + (NB,)); L = along(z, [1.475, 1.385, 1.27, 1.145, 1.015]); W[..., 0] = L[..., 0]
    kx = [float(curtain(np.array(a), np.array(1.2))[0]) for a in BX]; a = np.interp(P[..., 0], kx, [0, 1, 2, 3, 4]); i = np.minimum(a.astype(int), 3); f = a - i; i0 = JN.index('hair_back1_1')
    for c_ in range(5):
        m = np.where(i == c_, 1 - f, 0) + np.where(i + 1 == c_, f, 0)
        for l in range(4): W[..., i0 + c_ * 4 + l] = m * L[..., l + 1]
    return W.reshape(-1, NB)
for s, nm in ((1, 'sideL'), (-1, 'sideR')): chain(nm, [(s * .098, -.058, 1.47), (s * .090, -.066, 1.39), (s * .089, -.078, 1.31), (s * .091, -.094, 1.23)])
FRZ = Pm['fringe']['z']
for nm, x in (('fringeL', .052), ('fringeC', 0.), ('fringeR', -.052)):
    d0 = env(zdir(np.arctan2(x, .09), 1.555)); d1 = env(zdir(np.arctan2(x, .09), 1.522)); d2 = env(zdir(np.arctan2(x, .09), FRZ)); chain(nm, [d0, d1, d2])
def fringeW(P, *a_):
    z = P[..., 2]; W = np.zeros(z.shape + (NB,)); L = along(z, [1.575, 1.538, 1.505]); W[..., 0] = L[..., 0]; a = np.interp(P[..., 0], [-.052, 0, .052], [2, 1, 0]); i = np.minimum(a.astype(int), 1); f = a - i; i0 = JN.index('hair_fringeL_1')
    for c_ in range(3):
        m = np.where(i == c_, 1 - f, 0) + np.where(i + 1 == c_, f, 0)
        for l in range(2): W[..., i0 + c_ * 2 + l] = m * L[..., l + 1]
    return W.reshape(-1, NB)
# ---- layout ----------------------------------------------------------------------------------------------------------------
ND = 9
def on_dome(d1, n=ND, swirl=None, lift=.004, sink=.005, t1=1.):
    t = np.linspace(0, t1, n); d = dome(d1, t, WH['swirl'] if swirl is None else swirl); return env(d, lift * np.sin(np.pi * t ** .8) - sink * ss(.16, 0, t)), t
def path_len(p): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
# 1. fringe: overlapping tapered clumps of varied width, a softly curved hem and a few gaps
FR = Pm['fringe']
for i, (x, w, dz, bend, lift, tl, sk) in enumerate(FR['clumps']):
    th = np.arctan2(x, .094) * 1.06; zt = FRZ + dz; d1 = zdir(th, zt); n = 13
    t = np.linspace(0, 1, 60); d = dome(d1, t, WH['swirl'] * .6); off = (FR['lift'] + lift) * np.sin(np.pi * t ** 1.5) ** .9 * ss(1.0, .80, t) - .005 * ss(.14, 0, t) - FR['tuck'] * ss(.82, 1, t)
    p = env(d, off); e = nrm(np.cross([0, 0, 1.], envN(d))); p = p + e * (bend * ss(.58, 1, t) ** 1.7)[:, None]
    p, f, Ltot = resample(p, n, 1.3); tf = 1 - FR['tip_len'] * (.8 + 10 * w) / Ltot; wd = w * taper(f, tf, FR['taper_pow'], .45, .35); th_ = np.minimum(.0035 + .16 * wd, .009) * ss(1., .90, f) ** .7
    e = nrm(np.cross([0, 0, 1.], proxyN(p))); p = p + e * (sk * (w - wd) / 2 * (f > tf))[:, None]          # leaf tip: one edge runs straight, the other comes over to it
    sweep(np.stack([p] * 3), wd, th_, paint.FRINGE[i % len(paint.FRINGE)], 1 - (1 - f) * Ltot / SSPAN, fringeW, nf=6, closed=int(n * .5), tilt=D(tl) * ss(.15, .5, f), line=.5 * ss(.45, .7, f) * (1 - .6 * ss(.9, 1, f)),
          lit=.70 + .30 * ss(.30, .62, f) - (.10 if i % 2 else 0) * ss(.5, .2, f), fringe=True, mirror=x < 0, tag='fringe', back_lit=.3)
# 2. face-framing locks in front of the ears (dome, then a hand-set hanging path)
def lock(s, th, cp, tipz, w, box, phase, curl, side_curl, tl, *, amp=1., n=24, margin=.012, ph_exit=D(80), line=.55, tag='side', lit0=1., fr=False, tap=.12, pw=1.8, span=None):
    d1 = dirv(s * th, ph_exit); pd, _ = on_dome(d1, 40, lift=.004); z1 = pd[-1, 2]; cp = np.array(cp); X = PC(-cp[:, 2], cp[:, 0]); Y = PC(-cp[:, 2], cp[:, 1]); Ps = []
    for k in LEN:
        zt = tipz[k]; f = np.linspace(0, 1, 90)[1:]; z = z1 - f * (z1 - zt); zz = np.clip(z, cp[-1, 2], cp[0, 2]); h = st(s * X(-zz), Y(-zz), z); drop = z1 - z
        h = h + (pd[-1] - st(s * X(-z1), Y(-z1), z1)) * (1 - ss(0, .06, drop))[:, None]; h = wave(h, drop, phase, amp * .55); h = clear_front(h, margin); h = tipcurl(h, f, curl, s * side_curl, .25, .66)
        Ps.append(resample(np.concatenate([pd, h]), n, 1.12))
    p = np.stack([q[0] for q in Ps]); f = Ps[0][1]; Ltot = Ps[0][2]; wd = w * taper(f, 1 - tap / Ltot, pw, .3, .4); th_ = np.minimum(.004 + .2 * wd, .011) * ss(1., .9, f) ** .6
    kd = int(np.searchsorted(f * Ltot, path_len(pd)[-1] * .9)); nm = 'sideL' if s > 0 else 'sideR'
    sweep(p, wd, th_, box, 1 - (1 - f) * Ltot / span, chainW(nm, [1.50, 1.43, 1.35, 1.27]), nf=6, closed=kd, tilt=D(tl) * s, line=line * ss(.1, .3, f) * (1 - .5 * ss(.85, 1, f)), lit=lit0, mirror=s < 0, tag=tag, fringe=fr, twist=D(20) * s * ss(.55, 1, f), post=lambda q: clear_front(q, .005))
SL = Pm['side']
for s in (1, -1):
    for L_ in SL['locks']:
        tz = L_['tips']; lock(s, D(L_['th']), L_['path'], {'mid': tz[0], 'short': tz[1], 'long': tz[2]}, L_['w'], paint.FRINGE[L_['strip']] if L_.get('short') else paint.LONG[L_['strip']], L_['phase'] + (0 if s > 0 else 1.1), L_['curl'], L_['side_curl'], L_['tilt'],
             amp=L_.get('amp', 1.), n=L_.get('n', 24), fr=bool(L_.get('fringe')), tag=L_.get('tag', 'side'), tap=L_.get('taper', .12), span=SSPAN if L_.get('short') else LSPAN)
# 3. the long mass: side volume, two back layers; guides follow `curtain`
def hang(th, ph0, tz, w, box, *, off=0., phase=0., amp=1., curl=.012, side_curl=0., tl=0., n=24, swirl=None, start=None, spread=0., lit=1., gloss=1., line=.5, tag='back', margin=.012, fixed=None, mirror=False, lift=.004, closed_at=.8, nf=None, tap=.15, a_to=None, short=False, vshift=0.):
    """th: azimuth of the lock on the head (degrees); ph0: where on the dome it starts to show (0 = at the whorl)"""
    a0 = np.sign(th) * (180 - abs(th)) / 90 if th else 0.; d1 = dirv(D(th), D(84)); Ps = []
    pd, td = on_dome(d1, 40, swirl=swirl, lift=lift + off, sink=.005 - off if ph0 == 0 else -off); keep = td >= ph0; pd = pd[keep]; z1 = pd[-1, 2]
    if start is not None: pd = np.array(start)[None] + (pd - pd[0]) * np.linspace(0, 1, len(pd))[:, None] ** .7 * 0; pd = pd[:1]; z1 = pd[0, 2]
    for k in LEN:
        zt = fixed if fixed is not None else TIP[k] + tz * (C[2] - TIP[k]) / (C[2] - TIP['mid']); f = np.linspace(0, 1, 110)[1:]; z = z1 - f * (z1 - zt); drop = z1 - z
        a = a0 + spread * ss(0, .5, f) if a_to is None else a0 + (a_to - a0) * ss(0, .6, f); h = curtain(a, z, off); h = h + (pd[-1] - curtain(np.array(a0), np.array(z1), off)) * (1 - ss(0, .10, drop))[:, None]
        h = wave(h, drop, phase, amp); h = clear_back(h, margin + .004 + off); h = tipcurl(h, f, curl, side_curl); Ps.append(resample(np.concatenate([pd, h]), n, 1.1))
    p = np.stack([q[0] for q in Ps]); f = Ps[0][1]; Ltot = Ps[0][2]; wd = w * taper(f, 1 - tap / Ltot, 1.8, .30 if ph0 == 0 else .08, .40 if ph0 == 0 else .7); th_ = np.minimum(.004 + .18 * wd, .012) * ss(1., .92, f) ** .6
    Ld = path_len(pd)[-1]; kd = int(np.searchsorted(f * Ltot, Ld * closed_at)); s0 = ph0 * .19
    sweep(p, wd, th_, box, 1 - ((1 - f) * Ltot + vshift) / (SSPAN if short else LSPAN), backW, nf=nf or (3 if tag == 'under' else 6), closed=kd, tilt=D(tl), line=line * ss(.05, .25, f) * (1 - .5 * ss(.85, 1, f)), lit=lit * (1 if ph0 == 0 else .62 + .38 * ss(.10, .34, f)), gloss=gloss, mirror=mirror, tag=tag, twist=D(16) * np.sign(side_curl or 1) * ss(.6, 1, f), post=lambda q: clear_back(q, .005))
for h_ in Pm['hang']:
    for s in ((1, -1) if h_.get('both', True) and h_['th'] not in (0, 180) else (1,)):
        k = dict(h_); [k.pop(x, None) for x in ('both', 'th', 'ph0', 'tz', 'w', 'strip', 'note')]
        for x in ('side_curl', 'tl', 'spread'):
            if x in k: k[x] = k[x] * s
        if 'a_to' in k: k['a_to'] = k['a_to'] * s
        if 'phase' in k and s < 0: k['phase'] = k['phase'] + .9
        hang(s * h_['th'], h_.get('ph0', 0), h_['tz'], h_['w'], paint.FRINGE[h_['strip']] if h_.get('short') else paint.LONG[h_['strip']], mirror=s < 0, **k)
# 3b. two small loose strands at the crown (ahoge), stiff: they follow the head
for a_ in Pm.get('ahoge', []):
    d0 = dirv(D(a_['th']), D(a_['ph'])); p0 = env(d0, -.004); n0 = envN(d0); fwd = nrm(np.array([np.sign(a_['th']) * .55, -.8, 0.])); fwd = nrm(fwd - n0 * (fwd * n0).sum()); sd = np.cross(n0, fwd)
    t = np.linspace(0, 1, 40); arc = np.sin(np.pi * t ** .85); p = p0 + n0 * (a_['rise'] * arc * (1 - .25 * t))[:, None] + fwd * (a_['reach'] * t ** 1.2)[:, None] + sd * (a_['side'] * t ** 2)[:, None] * np.sign(a_['th'])
    p, f, Ltot = resample(p, 11, 1.1); wd = a_['w'] * taper(f, .45, 1.6, .3, .45); sweep(np.stack([p] * 3), wd, .3 * wd + .0012 * (f < 1), paint.FRINGE[6], 1 - (1 - f) * Ltot / SSPAN, head_only, nf=2, closed=1, line=.7 * ss(0, .2, f), gloss=.4, tag='ahoge', edge=0., belly=1.)
# 4. cap under everything and an inner liner behind the neck, both in the deep tone
def cap():
    nu, nv = 28, 8; th = np.linspace(-np.pi, np.pi, nu); a = np.abs(th); phm = D(64) + D(26) * ss(D(50), D(82), a) + D(6) * ss(D(110), D(150), a)
    u, v = np.meshgrid(np.arange(nu), np.linspace(0, 1, nv)); d = dirv(th[u], v * phm[u] + 1e-4); P = env(d, -.0065); x0, x1, y0, y1 = paint.CAP
    T = st((x0 + 4 + (u / (nu - 1)) * (x1 - x0 - 8)) / TS, 1 - (y0 + 4 + v * (y1 - y0 - 8)) / TS)
    hair.add(P.reshape(-1, 3), envN(d).reshape(-1, 3), T.reshape(-1, 2), head_only(P), st(0 * v, 1 + 0 * v, 0 * v, 1 + 0 * v).reshape(-1, 4), gridfaces(nu, nv, True), 'cap')
cap()
def liner():
    nu, nv = 21, 12; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv)); x0, x1, y0, y1 = paint.INNER; Ps = []
    for k in LEN:
        z = 1.475 - v * (1.475 - (TIP[k] + (.030 if k == 'short' else .105) + (.018 if k == 'short' else .04) * np.abs(np.sin(u * 10.2 + .4)) ** .7 * ss(.45, 1, v))); Ps.append(clear_back(curtain(u * (1.03 - .16 * ss(1.40, 1.25, z)), z, -.0125 - .004 * ss(1.40, 1.47, z) - .003 * np.cos(u * 20.4 + .8) * ss(1.45, 1.38, z)), .008))
    P = np.stack(Ps); T = st((x0 + 4 + (u * .5 + .5) * (x1 - x0 - 8)) / TS, 1 - (y0 + 4 + v * (y1 - y0 - 8)) / TS); N = proxyN(P[0]); W = backW(P[0]); Cc = st(0 * v, .74 + 0 * v, 0 * v, 1 + 0 * v)
    for flip in (True, False): hair.add(P.reshape(3, -1, 3), (N if flip else nrm(st(-N[..., 0] * .4, -1 + 0 * v, 0 * v))).reshape(-1, 3), T.reshape(-1, 2), W, Cc.reshape(-1, 4), gridfaces(nu, nv, flip), 'liner')
liner()
exec(open(HERE + '/extras.py').read())           # bow, tiara, earrings (kept in a second file for length)
# ---- write blend / glb ------------------------------------------------------------------------------------------------
TEX = HERE + '/tex'; os.makedirs(TEX, exist_ok=True)
if '--notex' not in sys.argv: paint.paint(TEX, Pm)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ad = bpy.data.armatures.new('hair_rig'); ao = bpy.data.objects.new('hair_rig', ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for b in JN:
    h, pa, tl = JP[b]; e = ad.edit_bones.new(b); e.head = h; e.tail = tl if tl else (h[0], h[1], h[2] + .1)
    if pa: e.parent = ad.edit_bones[pa]; e.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
def srgb(hexc): h = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [c_ / 12.92 if c_ <= .04045 else ((c_ + .055) / 1.055) ** 2.4 for c_ in h]
def material(name, img, props, tint=None, band=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); nt.links.new(t.outputs[0], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = .55; bs.inputs['Metallic'].default_value = 0
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        ci = [x for x in mx.inputs if x.type == 'RGBA']; co = [x for x in mx.outputs if x.type == 'RGBA'][0]; nt.links.new(t.outputs[0], ci[0]); ci[1].default_value = (*srgb(tint), 1); nt.links.new(co, bs.inputs['Base Color'])
    if band:                                            # occlusion slot R = highlight band mask
        g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g; bt = nt.nodes.new('ShaderNodeTexImage'); bt.image = bpy.data.images.load(band, check_existing=True); bt.image.colorspace_settings.name = 'Non-Color'
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(bt.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], gn.inputs[0])
    m.use_backface_culling = True
    for k_, v_ in props.items(): m[k_] = v_
    return m
def mesh(name, S_, mat, morphs):
    P = np.concatenate(S_.P, 1); N = np.concatenate(S_.N); U = np.concatenate(S_.UV); W = np.concatenate(S_.W); Cc = np.concatenate(S_.C); F = np.concatenate(S_.F)
    me = bpy.data.meshes.new(name); me.from_pydata(P[0].tolist(), [], F.tolist()); me.update(); uvl = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uvl.data.foreach_set('uv', U[li].ravel().astype(np.float32))
    ca = me.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', Cc.ravel().astype(np.float32)); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); me.normals_split_custom_set_from_vertices(nrm(N).tolist())
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.parent = ao; ob.modifiers.new('rig', 'ARMATURE').object = ao
    W = W / W.sum(1, keepdims=True)
    for bi, b in enumerate(JN):
        vg = ob.vertex_groups.new(name=b); idx = np.nonzero(W[:, bi] > .004)[0]
        for i in idx: vg.add([int(i)], float(W[i, bi]), 'REPLACE')
    if name == 'hair':                                  # not exported; for anyone who opens the .blend
        vg = ob.vertex_groups.new(name='fringe_shadow')
        for i in np.nonzero(Cc[:, 3] < .5)[0]: vg.add([int(i)], 1., 'REPLACE')
    if morphs:
        ob.shape_key_add(name='Basis')
        ear = (np.abs(P[0][:, 0]) > .08) & (P[0][:, 2] < Pm['ear']['lobe'][2] + .008) if name == 'hair_metal' else None; keys = [(k_, follow(P[0], k_, ear)) for k_ in ('age_young', 'age_mature', 'jaw_min', 'jaw_max')]
        if name == 'hair': keys = [('hair_short', P[1]), ('hair_long', P[2])] + keys
        for nm, co in keys: ks = ob.shape_key_add(name=nm); ks.data.foreach_set('co', np.asarray(co).ravel().astype(np.float32)); ks.value = 0
    return len(F)
def follow(P, key, ear=None):
    """the head's age and jaw morphs move the fringe hem, the cheek locks and the ear lobes a little; follow them"""
    a = {'age_young': Pm['age']['young'], 'age_mature': Pm['age']['mature'], **Pm['jaw']}[key]; x, y, z = P[:, 0], P[:, 1], P[:, 2]; d = np.zeros_like(P); front = ss(.03, -.03, y)
    d[:, 0] = np.sign(x) * a['cheek_dx'] * np.exp(-((z - a['cheek_z']) / .05) ** 2) * front * ss(.03, .07, np.abs(x))
    d[:, 2] = a['fringe_dz'] * ss(C[2] + .06, FRZ + .01, z) * ss(-.03, -.07, y) * ss(FRZ - .05, FRZ - .02, z)
    if ear is not None:
        m = ear[:, None]; d = d * (1 - m) + m * st(np.sign(x) * a['lobe'][0], a['lobe'][1], a['lobe'][2])
    return P + d
cnt = {}
def vtags(S_):
    t = np.empty(S_.n, dtype='U12'); F_ = np.concatenate(S_.F)
    for f_, g_ in zip(F_, S_.tag): t[f_] = g_
    return t
os.makedirs(HERE + '/work', exist_ok=True); _P = np.concatenate(hair.P, 1)      # for clearance.py: the hair as built, before export
np.savez_compressed(HERE + '/work/hair_check.npz', P=_P, F=np.concatenate(hair.F), tag=vtags(hair), ftag=np.array(hair.tag), **{k_: follow(_P[0], k_) for k_ in ('age_young', 'age_mature', 'jaw_min', 'jaw_max')})
cnt['hair'] = mesh('hair', hair, material('hair', TEX + '/hair_map.png', {'soft_width': .0006, **Pm.get('look', {})}, Pm['base_colour_default'], TEX + '/hair_band.png'), True)
cnt['bow'] = mesh('hair_bow', bow, material('gown_main', os.path.normpath(HERE + '/' + Pm['bow']['texture']), {}), False)
cnt['tiara_earrings'] = mesh('hair_metal', metal, material('metal', TEX + '/accessory_map.png', {}), True)
tags = {}
for t_ in hair.tag: tags[t_] = tags.get(t_, 0) + 1
print('tris', cnt, sum(cnt.values()), 'bones', len(JN), 'by group', tags)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE + '/hair.blend', compress=True)
bpy.ops.export_scene.gltf(filepath=HERE + '/hair.glb', export_format='GLB', export_yup=True, export_skins=True, export_def_bones=False, export_morph=True, export_morph_normal=False, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=True, export_rest_position_armature=True)
# ---- springs ------------------------------------------------------------------------------------------------------------
yup = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]
ch = []
cfgs = [(f'back{i + 1}', dict(stiffness=.55, drag=.45, gravity=.12, radius=.024)) for i in range(5)] + [(n_, dict(stiffness=.70, drag=.45, gravity=.10, radius=.014)) for n_ in ('sideL', 'sideR')] + \
       [(n_, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for n_ in ('fringeL', 'fringeC', 'fringeR')] + [(n_, dict(stiffness=.45, drag=.35, gravity=.10, radius=.010)) for n_ in ('ribbonL', 'ribbonR')]
for nm, cfg in cfgs:
    bs = [b for b in JN if b.startswith('hair_' + nm + '_')]; ch.append(dict(name=nm, parent='head', bones=bs, tail_end=yup(JP[bs[-1]][2]), colliders=[] if nm.startswith('fringe') else ['head', 'neck', 'upperChest', 'shoulderL', 'shoulderR'], **cfg))
json.dump({'axes': 'glTF Y up, metres, rest pose', 'note': 'Weights are in the mesh (JOINTS_0/WEIGHTS_0). stiffness, drag and gravity are starting values; tune in the app. Fringe chains are stiff and short: they only let the hem sway a few millimetres.',
           'triangles': cnt, 'default_hair_colour': Pm['base_colour_default'], 'chains': ch,
           'colliders': [{'name': 'head', 'bone': 'head', 'type': 'sphere', 'centre': yup([0, .006, 1.492]), 'radius': .101}, {'name': 'neck', 'bone': 'neck', 'type': 'capsule', 'from': yup([0, .0135, 1.365]), 'to': yup([0, .0135, 1.30]), 'radius': .052},
                         {'name': 'upperChest', 'bone': 'upperChest', 'type': 'capsule', 'from': yup([-.03, -.006, 1.22]), 'to': yup([.03, -.006, 1.22]), 'radius': .090},
                         {'name': 'shoulderL', 'bone': 'leftUpperArm', 'type': 'capsule', 'from': yup([.115, .012, 1.225]), 'to': yup([.175, .012, 1.165]), 'radius': .052}, {'name': 'shoulderR', 'bone': 'rightUpperArm', 'type': 'capsule', 'from': yup([-.115, .012, 1.225]), 'to': yup([-.175, .012, 1.165]), 'radius': .052}]},
          open(HERE + '/springs.json', 'w'), indent=1)
