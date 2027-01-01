"""River guardian's hair: side-parted fringe, hair combed round the nape into ONE thick braid that lies over her left shoulder, gold willow leaves.
Everything comes from the numbers below; tools are in hairkit.py.  Blender axes while building: Z up, the face looks along -Y, metres."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
from scipy.ndimage import gaussian_filter1d as gf1
from mathutils import Vector
from mathutils.bvhtree import BVHTree
PO = np.load(HERE + '/../outfit/work/posed.npz'); MH, MC = PO['M_head'], PO['M_upperChest']
def mv(M, p): return p @ M[:3, :3].T + M[:3, 3]
# ---- chains ----------------------------------------------------------------------------------------------------------
side_chains(); fringe_chains()
# ---- 1. fringe: falls from a side part in long arcs ------------------------------------------------------------------
PART = D(20)
def arc(d0, dm, d1, n=70):
    t = np.linspace(0, 1, n)[:, None]; return nrm(d0 * (1 - t) ** 2 + 2 * t * (1 - t) * dm + d1 * t * t), t[:, 0]
#  tip azimuth, tip height, width, where it leaves the part (degrees from the crown), lift, tilt, outward turn of the tip, strip
FR = [(-78, 1.438, .040, 20, .0030, 10, .004, 0), (-66, 1.462, .040, 27, .0060, 10, .004, 1), (-54, 1.474, .038, 34, .0035, 10, .003, 2), (-41, 1.484, .040, 41, .0065, 10, .002, 3), (-27, 1.493, .036, 48, .0040, 8, 0, 4), (-13, 1.502, .034, 54, .0065, 8, 0, 5), (1, 1.514, .030, 59, .0040, 6, 0, 6),
      (80, 1.440, .040, 20, .0030, -10, .004, 7), (68, 1.466, .038, 30, .0060, -10, .004, 8), (55, 1.480, .036, 40, .0035, -10, .003, 9), (42, 1.497, .032, 50, .0060, -8, .001, 10), (31, 1.514, .026, 58, .0035, -6, 0, 11),
      (-71, 1.447, .012, 30, .0085, 0, .004, 1), (-34, 1.484, .013, 46, .0085, 0, .001, 4), (-6, 1.503, .012, 57, .0075, 0, 0, 6), (12, 1.521, .016, 60, .0030, 0, 0, 5), (22, 1.524, .014, 60, .0025, 0, 0, 9), (37, 1.499, .011, 54, .0080, 0, .001, 10), (74, 1.450, .012, 28, .0085, 0, .004, 8),
      (-47, 1.474, .009, 38, .0095, 0, .003, 3), (-20, 1.500, .008, 52, .0095, 0, 0, 4), (61, 1.470, .009, 35, .0090, 0, .003, 8)]
for i, (th, z, w, ph0, li, tl, turn, k) in enumerate(FR):
    th1 = D(th); d0 = dirv(PART + D(1.5) * np.sign(th - 20), D(ph0)); d1 = zdir(th1, z); pe = np.arccos(np.clip(d1[2], -1, 1)); dm = dirv(PART + (th1 - PART) * .80, D(ph0) + (pe - D(ph0)) * .42)
    d, t = arc(d0, dm, d1); off = (.005 + li) * np.sin(np.pi * t ** 1.3) ** .8 * ss(1., .8, t) - .0045 * ss(.14, 0, t) - .0012 * ss(.8, 1, t) + turn * ss(.75, 1, t); p = env(d, off)
    p, f, Lt = resample(p, 15, 1.2); tf = 1 - .066 * (.8 + 10 * w) / Lt; wd = w * taper(f, tf, 1.22, .46, .05); h = np.minimum(.0035 + .17 * wd, .0095) * ss(1., .9, f) ** .7
    sweep(np.stack([p] * 3), wd, h, paint.FRINGE[k], 1 - (1 - f) * Lt / SSPAN, fringeW, nf=6, closed=7, tilt=D(tl) * ss(.1, .45, f), line=.55 * ss(.15, .5, f) * (1 - .6 * ss(.9, 1, f)), lit=.80 + .20 * ss(.1, .5, f), fringe=True, mirror=th < 20, tag='fringe', back_lit=.3)
# a smooth strand on each side of the part covers the roots of the fringe; the left one lies over the right one, so the part is one soft line
inner_ = lambda b, e=.28: (b[0] + .28 * (b[1] - b[0]), b[1] - e * (b[1] - b[0]), b[2], b[3])      # the light middle of the painted lock; its darker rim only along the part itself
for s_, hw_, li_, off_, k_ in ((-1, .0150, .97, .0070, 4), (1, .0150, 1., .0078, 10)):
    t_ = np.linspace(-20, 63, 66); d_ = np.array([dirv(PART, D(a)) if a > 0 else dirv(PART + np.pi, D(-a)) for a in t_]); sd_ = np.array([np.cos(PART), np.sin(PART), 0.]); u_ = (t_ + 20) / 83
    d_ = nrm(d_ + sd_[None] * (s_ * (.066 * ss(.10, .50, u_) + .17 * u_ ** 2.6))[:, None]); p_ = env(d_, off_ - .0090 * ss(.24, 0, u_) + .0015 * np.sin(np.pi * u_)); p_, f_, L_ = resample(p_, 22, 1.)
    wd_ = 2 * hw_ * (.08 + .92 * ss(.02, .42, f_)) * (1 - ss(.55, 1, f_) ** 1.3 * .97); sweep(np.stack([p_] * 3), wd_, np.minimum(.0008 + .11 * wd_, .0036), inner_(paint.FRINGE[k_], .07 if s_ > 0 else .28), .30 + .62 * f_, fringeW, nf=6, closed=None, tilt=D(11) * s_ * ss(1, .6, f_), line=.35 * ss(.1, .3, f_) * (1 - .5 * ss(.9, 1, f_)), lit=li_, fringe=True, mirror=s_ < 0, tag='part', round_=D(25), own=.12, edge=.10)
# ---- 2. locks in front of the ears -------------------------------------------------------------------------------------
side_locks(dict(locks=[
    dict(th=60, w=.030, strip=3, phase=.3, curl=.004, side_curl=-.006, tilt=10, amp=.5, n=17, fringe=1, tag='cheek', taper=.07, short=1, path=[[.100, -.056, 1.523], [.093, -.066, 1.48], [.087, -.069, 1.44], [.083, -.068, 1.40], [.079, -.066, 1.365]], tips=[1.365, 1.375, 1.360]),
    dict(th=70, w=.034, strip=9, phase=.9, curl=-.006, side_curl=-.010, tilt=8, amp=1.1, n=22, path=[[.110, -.034, 1.523], [.103, -.047, 1.47], [.096, -.056, 1.42], [.092, -.063, 1.37], [.088, -.074, 1.32], [.086, -.088, 1.27]], tips=[1.270, 1.335, 1.250]),
    dict(th=64, w=.010, strip=5, phase=1.4, curl=.008, side_curl=.006, tilt=0, amp=.9, n=16, tag='wisp', taper=.06, short=1, path=[[.106, -.046, 1.523], [.100, -.058, 1.47], [.095, -.065, 1.42], [.093, -.069, 1.37], [.096, -.074, 1.32]], tips=[1.315, 1.35, 1.29])]))
# ---- 3. hair combed round the head to the gather behind her left ear ---------------------------------------------------
GA = np.array([.066, .060, 1.372]); GTH = D(132)                # the gather, and its azimuth
RZ = PC([1.34, 1.375, 1.41, 1.44, 1.47, 1.50, 1.56], [.070, .077, .088, .0975, .1050, .1095, .1095])
def shell(th, z, off=0.):
    r = RZ(z) + off; return st(r * np.sin(th) * .99, .0135 - r * np.cos(th) * 1.0, z)
_ax = nrm(np.array([60., 46., 25.])); _nr = np.array([.75, -.66, .10]); _nr = nrm(_nr - _ax * (_nr @ _ax)); _sd = np.cross(_nr, _ax); _sd = _sd * np.sign(_sd[1]); _sd = _sd if _sd[2] > 0 else -_sd
_bk = nrm(np.array([-.22, 1., -.10])); _kb = -1 / (_bk @ _nr)
def behind_ear(P, far=.0085, up=(.036, .018), fore=(-.040, -.012)):
    """swept-back hair goes behind the ear: points in front of the ear's leaf, or in it, slide back along the head"""
    Q = np.array(P, float); s = np.where(Q[:, 0] < 0, -1., 1.); o = np.ones(len(s)); R = Q * st(s, o, o) - [.0850, .0250, 1.4340]; u, v, n = R @ _ax, R @ _sd, R @ _nr
    w = ss(*fore, u) * ss(*up, v) * ss(-.060, -.030, v); m = np.maximum(0, n + far) * w * _kb; return Q + m[:, None] * (_bk * st(s, o, o))
def under(th, z, w, strip):
    d1 = zdir(D(th), z); p, t = on_dome(d1, 50, swirl=.1, lift=.002, sink=.003); p, f, Lt = resample(p, 14, 1.); wd = w * taper(f, 1 - .035 / Lt, 1.3, .5, .35); sweep(np.stack([p] * 3), wd, .1 * wd, paint.LONG[strip], .1 + .3 * f, head_only, nf=4, closed=None, line=.3 * ss(.5, .8, f), lit=.82, mirror=th < 20, tag='under', post=behind_ear)
for i, th in enumerate((-82, -66, -50, -36, -23, -11, 1, 12, 22, 33, 45, 58, 72, 84)): under(th, (1.525 if abs(th) < 50 else 1.495) + (.006, -.006, .001, -.009)[i % 4], .038, i % 8)
_t = np.linspace(-6, 20, 9); _p = env(st(*[np.array([dirv(D(20), D(abs(a))) if a > 0 else dirv(D(200), D(-a)) for a in _t])[:, i] for i in range(3)]), .0008); sweep(np.stack([_p] * 3), np.full(9, .030) * np.sin(np.linspace(.35, 2.8, 9)), np.full(9, .0012), paint.LONG[1], np.linspace(.2, .4, 9), head_only, nf=4, closed=None, line=0., tag='under')      # closes the whorl
def comb(th, w, strip, off, turn, n=26, zlow=0., tl=6, gl=1., root=.45, lit_=1.):
    """from the whorl over the dome to azimuth th, then round the nape and into the gather"""
    a1 = D(th) if th > 0 else D(th) + 2 * np.pi; d1 = dirv(D(th), D(86)); pd, td = on_dome(d1, 46, swirl=.12, lift=.004 + off, sink=.005); z1 = pd[-1, 2]
    t = np.linspace(0, 1, 90)[1:]; a = a1 + (GTH - a1) * ss(-.25, 1.02, t) ** 1.35; dz = (z1 - GA[2]); z = z1 - dz * (1 - (1 - t) ** 1.25) - zlow * np.sin(np.pi * t); h = shell(a, z, off)
    h = h + (pd[-1] - h[0]) * (1 - ss(0, .35, t))[:, None]; k = ss(.55, 1., t)[:, None]; aim = GA + turn * .7; h = h * (1 - k) + (aim + (h - aim) * .25) * k
    q = np.concatenate([pd, h]); q = gf1(q, 3.0, axis=0, mode='nearest'); q_ = behind_ear(q, .0085 + .30 * w, (.060, .020), (-.060, -.010)) - q; q = q + gf1(q_, 5.0, axis=0, mode='nearest'); p, f, Lt = resample(q, n, 1.); wd = w * (root + (1 - root) * ss(0, .25, f)) * (1 - .80 * ss(.72, 1, f)); hh = np.minimum(.004 + .27 * wd, .0150) * (1 - .25 * ss(.8, 1, f))
    sweep(np.stack([p] * 3), wd, hh, paint.LONG[strip], .08 + .55 * f, head_only, nf=6, closed=10, tilt=D(tl), line=.85 * ss(.08, .30, f), lit=(1 - .30 * ss(.80, 1, f)) * lit_ * .93, gloss=gl, mirror=th < 0, tag='comb', post=behind_ear, edge=.62, round_=D(74), own=.45)
fw = lambda a, b, c: np.array([a, b, c])
# broad clumps and narrow ones between and above them; the lower ones come from the right temple and cross the whole nape
CB = [(-74, .036, 6, -.002, fw(-.006, .018, -.022), .034), (-80, .042, 7, .000, fw(-.006, .020, -.018), .024), (-87, .046, 0, .004, fw(-.004, .020, -.014), .013), (-97, .034, 1, .001, fw(-.002, .022, -.011), .012), (-106, .052, 2, .006, fw(.000, .022, -.006), .009), (-118, .034, 3, .001, fw(.000, .022, .000), .007), (-129, .056, 4, .006, fw(.002, .020, .004), .005),
      (-142, .036, 5, .001, fw(.004, .018, .009), .003), (-153, .056, 6, .0065, fw(.006, .016, .012), 0), (-166, .036, 7, .001, fw(.008, .014, .013), 0), (-178, .058, 0, .006, fw(.010, .013, .014), 0), (170, .036, 1, .001, fw(.012, .011, .014), 0), (159, .054, 2, .006, fw(.014, .008, .012), 0), (146, .036, 3, .001, fw(.017, .004, .009), 0),
      (135, .050, 4, .006, fw(.018, -.001, .006), 0), (122, .036, 5, .001, fw(.018, -.005, .002), 0), (110, .048, 6, .005, fw(.016, -.008, 0.), 0), (97, .040, 7, .001, fw(.012, -.012, -.004), 0), (84, .044, 5, .004, fw(.006, -.016, -.008), 0),
      (-112, .013, 3, .0165, fw(.002, .022, -.004), .006), (-158, .014, 1, .0175, fw(.008, .016, .012), 0), (164, .012, 6, .017, fw(.012, .010, .014), 0), (141, .013, 2, .016, fw(.017, .002, .008), 0), (-92, .012, 5, .0135, fw(-.002, .021, -.012), .012)]
for i, (th, w, k, o, tu, zl) in enumerate(CB): comb(th, w, k, o, tu, zlow=zl, tl=10 if i % 2 else -10, lit_=1. if o > .003 else .86)
nu, nv = 25, 7; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); az = D(96) + u * D(168); P = shell(az, 1.505 - v * (.125 - .062 * ss(.45, 1, u) - .050 * ss(.22, 0, u)), -.010); P = P + (GA + [0, 0, -.004] - P) * (.55 * ss(.6, 1, v) * ss(.0, .5, v))[..., None] * .5; P = behind_ear(P.reshape(-1, 3)).reshape(P.shape)      # under the locks: no skin between them
x0, x1, y0, y1 = paint.INNER; T = st((x0 + 4 + v * (x1 - x0 - 8)) / TS, 1 - (y0 + 4 + (.45 - .4 * u) * (y1 - y0 - 8)) / TS)
for fl in (True, False): hair.add(P.reshape(-1, 3), (proxyN(P) * (1 if fl else -1)).reshape(-1, 3), T.reshape(-1, 2), head_only(P), st(0 * v, .50 + 0 * v, 0 * v, 1 + 0 * v).reshape(-1, 4), gridfaces(nu, nv, not fl), 'nape')
cap()
# ---- 4. the braid: designed on her as she stands, on top of her dress ---------------------------------------------------
V_, F_ = PO['V'], PO['F']; hi = V_[F_]; keep = ~((hi[..., 1].min(1) < -.122) & (hi[..., 2].mean(1) > 1.02)); nV = len(V_); BVt = PO['B']; bf = PO['BF']; bm = BVt[bf]; bf = bf[(bm[..., 2].max(1) < 1.36) & (bm[..., 2].min(1) > .8) & (bm[..., 1].min(1) > -.12) & (np.abs(bm[..., 0]).max(1) < .16)]
TR = BVHTree.FromPolygons([Vector(q) for q in V_] + [Vector(q) for q in BVt], [list(map(int, f)) for f in F_[keep]] + [[int(i) + nV for i in f] for f in bf])
def near(p):
    q, n, _, dd = TR.find_nearest(Vector(p)); q = np.array(q); n = np.array(n); s_ = (p - q) @ n; return q, n, (dd if s_ >= 0 else -dd)
Z0 = {'mid': .925, 'short': 1.115, 'long': .835}; BWD = {'mid': 1., 'short': .88, 'long': 1.02}
top = mv(MH, np.array([GA + [.004, .004, .012], GA + [.014, -.008, -.022]])); XB = PC([.80, .95, 1.10, 1.20, 1.26], [.082, .076, .074, .080, .088])
def guide(zt):
    z = np.array([1.245, 1.19, 1.13, 1.07, 1.01, .95, .89, .83]); z = z[z > zt + .02]; z = np.append(z, zt); fr = []
    for q in z:
        y = min([h[0][1] for dx in (-.022, 0, .022) for h in [TR.ray_cast(Vector((float(XB(q)) + dx, -.6, q)), Vector((0, 1, 0)))] if h[0]] or [-.07]); fr.append([float(XB(q)), y - .018 - .005 * float(ss(1.04, .99, q)), q])
    fr = np.array(fr); ap = np.argmin(np.where(fr[:, 2] > 1.08, fr[:, 1], 9)); yy = fr[:, 1].copy(); yy[ap + 1:] = np.minimum(yy[ap + 1:], yy[ap] + .10 * (fr[ap, 2] - fr[ap + 1:, 2])); fr[:, 1] = yy
    c = np.concatenate([top, [[.100, .004, 1.322], [.099, -.030, 1.290]], fr]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s = np.linspace(0, l[-1], 160); p = st(*[PC(l, c[:, i])(s) for i in range(3)])
    for _ in range(40):
        for i in range(8, 160):
            q, n, dd = near(p[i])
            if dd < .0200: p[i] = p[i] + n * min(.004, (.0200 - dd))
        p[3:-3] = gf1(p, 2.5, axis=0, mode='nearest')[3:-3]
    n = np.array([near(q)[1] if near(q)[2] < .09 else [0, -1, 0] for q in p]); hp = np.array([.0, .0135, 0]); r = nrm((p - mv(MH, np.array([0, .0135, 1.35]))) * [1, 1, .2]); kk = ss(1.30, 1.34, p[:, 2])[:, None]; n = nrm(gf1(n, 14, axis=0, mode='nearest')) * (1 - kk) + r * kk
    n = gf1(n, 8, axis=0, mode='nearest'); T = nrm(gf1(np.gradient(p, axis=0), 3, axis=0, mode='nearest')); n = nrm(n - T * (n * T).sum(1, keepdims=True)); return p, T, n
GD = {k: guide(Z0[k] + .075) for k in LEN}; Lb = {k: path_len(GD[k][0])[-1] for k in LEN}
bp = [0, .24, .50, .76]; pm = GD['mid'][0]; at = lambda f: pm[int(f * 159)]; zk = [1.265, 1.19, 1.085, .985]
def chestw(P):
    """posed heights -> weights: head at the gather, then the chest, then the braid's own joints"""
    z = P[..., 2]; y = P[..., 1]; W = np.zeros(z.shape + (NB,)); L = along(z, zk); ih, ic, i0 = 0, JN.index('upperChest'), JN.index('hair_braid_1'); hd = ss(1.285, 1.335, z); W[..., ih] = hd; W[..., ic] = (1 - hd) * L[..., 0]
    for l in range(3): W[..., i0 + l] = (1 - hd) * L[..., l + 1]
    return W
JN.append('upperChest'); _b = [x for x in bpy.data.libraries] if False else None
with bpy.data.libraries.load(HERE + '/../body/body.blend', link=False) as (a_, b_): b_.objects = [o for o in a_.objects]
_arm = next(o for o in b_.objects if o and o.type == 'ARMATURE' and 'upperChest' in o.data.bones); _h = _arm.data.bones['upperChest']; JP['upperChest'] = (list(_arm.matrix_world @ _h.head_local), None, list(_arm.matrix_world @ _h.tail_local))
iC = np.linalg.inv(MC); iH = np.linalg.inv(MH); JZ = [1.225, 1.135, 1.035, .93]
chain('braid', [mv(iC, pm[np.argmin(np.abs(pm[:, 2] - q) + (pm[:, 1] > 0) * 9)]) for q in JZ], parent='upperChest')
def rest(P, W):
    h = W[:, 0][:, None]; A = MH[None] * h[..., None] + MC[None] * (1 - h)[..., None]; return np.einsum('nij,nj->ni', np.linalg.inv(A)[:, :3, :3], P - A[:, :3, 3])
def restn(N, W):
    h = W[:, 0][:, None]; A = MH[None] * h[..., None] + MC[None] * (1 - h)[..., None]; return nrm(np.einsum('nji,nj->ni', A[:, :3, :3], N))
SQ = .88 * Lb['mid'] / Lb['short']
def at_(k, f):
    """place on the guide for ring f. Short braid: the plaits keep their size, and what does not fit gathers inside the gold tie"""
    f = np.asarray(f, float); return f if k != 'short' else np.where(f < .90 / SQ, f * SQ, .90 + .085 * ss(.90 / SQ, 1.02, f) * 1.0) if SQ > 1 else f
def hid(k, f): return 1. if k != 'short' else 1 - .45 * ss(.90 / SQ, .97 / SQ, f)
def frame(k, f):
    f = at_(k, f)
    i = np.clip(np.asarray(f) * 159, 0, 158.999); a = i.astype(int); g = (i - a)[..., None]; p, T, n = (GD[k][j][a] * (1 - g) + GD[k][j][a + 1] * g for j in range(3)); return p, nrm(T), nrm(n), nrm(np.cross(nrm(T), nrm(n)))
def put(Ps, N, UV, Cc, F, tag, store=hair):
    """posed points of the three lengths -> rest pose, with weights"""
    W = chestw(Ps[0]); Q = np.stack([rest(Ps[j], chestw(Ps[j])) for j in range(3)])      # each length is taken back with the weights of its own place
    Q[1:] = np.stack([rest(Ps[j], W) for j in (1, 2)]); N = restn(N, W); tri = Q[0][F]; bad = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N[F].mean(1)).sum(1) < 0; F = F.copy(); F[bad] = F[bad][:, ::-1]; store.add(Q, N, UV, W, Cc, F, tag)
PL = 4.15; STEP = 15; NS = int(PL * STEP) + 1; f = np.linspace(0, 1, NS); AMP, DEP, HWS, HTH = .0150, .0092, .0170, .0092
env_ = lambda f: (.62 + .38 * ss(0, .16, f)) * (1 - .26 * ss(.35, 1., f)) * (1 - .22 * ss(.93, 1, f))
NR = 9; ra = np.array([-90, -62, -36, -12, 12, 36, 62, 90, 180.]) * np.pi / 180
for k3 in range(3):
    Ps = []; ph = 2 * np.pi * (PL * f + k3 / 3)
    for kl in LEN:
        g = BWD[kl]; e = env_(f if kl != 'short' else np.minimum(f * SQ, 1)) * g * hid(kl, f)
        def ctr(q):
            pq = 2 * np.pi * (PL * q + k3 / 3); eq = env_(q if kl != 'short' else np.minimum(q * SQ, 1)) * g * hid(kl, q); p, T, n, B = frame(kl, q); return p + B * (AMP * eq * np.sin(pq))[:, None] + n * (DEP * eq * np.sin(2 * pq))[:, None]
        c = ctr(f); Tg = nrm(ctr(np.minimum(f + .002, 1)) - ctr(np.maximum(f - .002, 0))); _, _, n, B = frame(kl, f); up = nrm(n * .9 + B * (.45 * np.sin(ph))[:, None]); up = nrm(up - Tg * (up * Tg).sum(1, keepdims=True)); sd = np.cross(Tg, up)
        fat = .80 + .24 * np.cos(ph * 2 + np.pi * .5 - np.pi * .5) * 0 + .20 * ss(-1, 1, np.sin(2 * ph)); hw = HWS * e * fat; ht = HTH * e
        Ps.append(np.stack([c + sd * (np.sin(a) * hw)[:, None] + up * (np.cos(a) * ht * (1. if np.cos(a) > 0 else .75))[:, None] for a in ra], 1).reshape(-1, 3))
        if kl == 'mid': N1 = np.stack([up * np.cos(a) + sd * np.sin(a) * .8 for a in ra], 1); CC_ = frame(kl, f)[0]; N2 = nrm(Ps[0].reshape(NS, NR, 3) - CC_[:, None] - n[:, None] * (-.006)); N = nrm(N1 * .62 + N2 * .38)
    dep = np.sin(2 * ph); lit = .40 + .60 * ss(-.75, .35, dep); edge = np.array([.45, .78, 1, 1, 1, 1, .78, .45, .25]); x0, x1, y0, y1 = paint.LONG[[1, 3, 5][k3]]; uu = np.array([0, .14, .30, .44, .56, .70, .86, 1., .5])
    vL = .30 + .58 * f; UV = np.stack([st((x0 + 5 + uu[j] * (x1 - x0 - 10)) / TS, 1 - (y0 + vL * (y1 - y0)) / TS) for j in range(NR)], 1); Cc = np.stack([st(np.full(NS, .85 if j not in (8,) else .5) * (.5 + .5 * ss(0, .1, f)), lit * edge[j], .55 * ss(-.2, .8, dep) * (edge[j] > .7), 1.) for j in range(NR)], 1)
    Fq = []
    for i in range(NS - 1):
        for j in range(NR): a, b = i * NR + j, i * NR + (j + 1) % NR; Fq += [(a, b, b + NR), (a, b + NR, a + NR)]
    put(np.stack(Ps), N.reshape(-1, 3), UV.reshape(-1, 2), Cc.reshape(-1, 4), np.array(Fq), 'braid')
# ---- 5. tassel under the tie -----------------------------------------------------------------------------------------------
TL = .078
for i, (ox, oy, fx_, le, wi) in enumerate([(-.0075, -.002, -.016, .88, .016), (.0075, -.002, .017, .84, .016), (0, -.005, .003, .95, .016), (-.004, .006, -.008, 1., .020), (.004, .007, .009, .97, .020), (.001, .004, -.002, 1.06, .018)]):
    n_ = 9; t = np.linspace(0, 1, n_); Ps = []
    for kl in LEN:
        g = BWD[kl]; p, T, n, B = (q[0] for q in frame(kl, np.array([1.]))); T = nrm(T * .6 + np.array([0, 0, -1.]) * .4); swell = np.sin(np.pi * t ** .7); c = p + np.outer((t - .06) * TL * le * g, T) + np.outer(ox * .7 * g * (.55 + 1.3 * swell) + fx_ * g * t ** 2 * .6, B) + np.outer(-oy * g * (.6 + .9 * swell) + .002 * swell + .0025 + .0075 * t, n); hw = wi * .5 * g * (.50 + .50 * ss(0, .35, t)) * (1 - np.clip((t - .5) / .5, 0, 1) ** 1.9) ** .9
        up = n * (1 if oy < .003 else 1); Ps.append(np.stack([c + B * (np.sin(a) * hw)[:, None] + up * (np.cos(a) * .0045 * g * (hw / (wi * .5 * g)))[:, None] for a in D(np.array([-90, -40, 0, 40, 90, 180.]))], 1).reshape(-1, 3))
        if kl == 'mid': N = np.stack([np.tile(nrm(n * np.cos(a) + B * np.sin(a)), (n_, 1)) for a in D(np.array([-80, -40, 0, 40, 80, 180.]))], 1)
    x0, x1, y0, y1 = paint.LONG[i]; UV = np.stack([st(np.full(n_, (x0 + 5 + q * (x1 - x0 - 10)) / TS), 1 - (y0 + (.88 + .118 * t) * (y1 - y0)) / TS) for q in (0, .25, .5, .75, 1, .5)], 1); Cc = np.stack([st(.8 + 0 * t, (.6 + .4 * ss(0, .3, t)) * q, .2, 1.) for q in (.7, 1, 1, 1, .7, .4)], 1); Fq = []
    for a_ in range(n_ - 1):
        for j in range(6): a, b = a_ * 6 + j, a_ * 6 + (j + 1) % 6; Fq += [(a, b, b + 6), (a, b + 6, a + 6)]
    put(np.stack(Ps), N.reshape(-1, 3), UV.reshape(-1, 2), Cc.reshape(-1, 4), np.array(Fq), 'tassel')
# ---- 6. gold: ties and willow leaves ----------------------------------------------------------------------------------------
UC = lambda i: (i * 64 + 32) / 512                              # swatch columns: 0 gold, 1 pale gold, 3 gem, 5 deep gold
def ring(fq, r, h, th_=.0026, m=14):
    """gold cuff round the braid at position fq"""
    a = np.arange(m + 1) / m * 2 * np.pi; prof_ = [(-.5, 0), (-.42, 1), (0, 1.25), (.42, 1), (.5, 0)]; Ps = []
    for kl in LEN:
        g = BWD[kl]; p, T, n, B = (q[0] for q in frame(kl, np.array([fq]))); Ps.append(np.stack([p + T * (h * y) * g + (np.outer(np.cos(a), n) * .84 + np.outer(np.sin(a), B)) * (r * g + o * th_) for y, o in prof_]).reshape(-1, 3))
        if kl == 'mid': N = np.stack([nrm(np.outer(np.cos(a), n) + np.outer(np.sin(a), B) + T * y * 1.2) for y, o in prof_]).reshape(-1, 3)
    UV = np.stack([st(np.full(m + 1, UC(0 if j % 2 else 1)), 1 - (.25 + .12 * j)) for j in range(5)]).reshape(-1, 2); put(np.stack(Ps), N, UV, np.ones((len(N), 4)) * [.6, 1, 1, 1], gridfaces(m + 1, 5, False), 'tie', metal)
def leafm(org, L_, Zo, L, w, h=.0024, n=6, bend=0., put_=None, u=0):
    """slender leaf, two facets with a raised rib. org (3,3): stalk for the three lengths"""
    t = np.linspace(0, 1, n + 2); hw = w * .5 * np.sin(np.pi * t ** .85).clip(0) ** .9; rise = h * np.sin(np.pi * t).clip(0) ** .6; Zs = nrm(np.asarray(Zo, float)); L_ = nrm(np.asarray(L_, float)); X = nrm(np.cross(Zs, L_)); Zs = nrm(np.cross(L_, X)); tri = []; nn = []; uu = []
    rib = np.outer(t * L, L_) + np.outer(bend * L * t * t, X) + np.outer(rise, Zs)
    for sg in (-1, 1):
        e = rib + np.outer(sg * hw, X) - np.outer(rise, Zs); no = nrm(Zs * .75 + X * sg * .65)
        for i in range(n + 1):
            for q in ((rib[i], rib[i + 1], e[i + 1]), (rib[i], e[i + 1], e[i])):
                c_ = np.cross(q[1] - q[0], q[2] - q[0])
                if np.linalg.norm(c_) < 1e-10: continue
                q = q[::-1] if c_ @ Zs < 0 else q; tri += list(q); nn += [no] * 3; uu += [(UC(u), 1 - (.22 if sg < 0 else .62))] * 3
    tri = np.array(tri); P3 = np.stack([o + tri for o in np.broadcast_to(org, (3, 3))]); N = np.array(nn); UV = np.array(uu); F = np.arange(len(tri)).reshape(-1, 3); C_ = np.ones((len(tri), 4))
    if put_: put(P3, N, UV, C_, F, 'leaf', metal)
    else: metal.add(P3, N, UV, head_only(tri), C_, F, 'leaf')
ring(.985, .0150, .0140)
ring(.035, .0195, .0170, .0030)
def on_braid(fq, du, dv, out):
    o = []
    for kl in LEN: p, T, n, B = (q[0] for q in frame(kl, np.array([fq]))); o.append(p + B * du * BWD[kl] + T * dv + n * out * BWD[kl])
    return np.array(o), frame('mid', np.array([fq]))
o, (p_, T_, n_, B_) = on_braid(.985, 0, 0, .0155); T_, n_, B_ = T_[0], n_[0], B_[0]
for a_, L, w in ((.5, .030, .0095), (-.5, .030, .0095), (0, .038, .0105)): leafm(o, T_ * np.cos(a_) + B_ * np.sin(a_), n_, L, w, put_=True)
# twig of leaves over her right temple, on the swept hair, and a smaller one where the hair is gathered
def onhead(th, ph, off): d = dirv(D(th), D(ph)); return env(d, off), envN(d)
def twig(pts, off, sizes, u0=0):
    d = [dirv(D(a), D(b)) for a, b in pts]; t = np.linspace(0, 1, 24); dd = nrm(st(*[PC(np.linspace(0, 1, len(d)), np.array(d)[:, i])(t) for i in range(3)])); p = env(dd, off); n = envN(dd); T = nrm(np.gradient(p, axis=0)); b = np.cross(n, T); m = 5; q = np.arange(m + 1) / m * 2 * np.pi; r = .0022 * (1.1 - .5 * t)
    N = (np.cos(q)[None, :, None] * n[:, None] + np.sin(q)[None, :, None] * b[:, None]); P = p[:, None] + N * r[:, None, None]; f_ = gridfaces(m + 1, 24, False); tr = P.reshape(-1, 3)[f_]; f_ = f_[:, ::-1] if (np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]) * N.reshape(-1, 3)[f_[:, 0]]).sum() < 0 else f_
    metal.add(P.reshape(-1, 3), N.reshape(-1, 3), np.tile([UC(5), .5], (P.shape[0] * (m + 1), 1)), head_only(P.reshape(-1, 3)), np.ones((P.shape[0] * (m + 1), 4)), f_, 'twig')
    for i, (L, w) in enumerate(sizes):
        x = (i + .4) / len(sizes); j = int(x * 23); sg = 1 if i % 2 else -1; leafm(p[j], T[j] * .80 + b[j] * sg * .62 + n[j] * .10, n[j] + b[j] * sg * .15, L, w, .0030, bend=.10 * sg, u=(i // 2) % 2)
    leafm(p[-1], T[-1] + n[-1] * .05, n[-1], sizes[-1][0] * 1.1, sizes[-1][1], .0030)
twig([(-30, 41), (-48, 50), (-64, 60), (-76, 71)], .0185, [(.032, .0115), (.036, .013), (.039, .014), (.040, .014), (.040, .014), (.037, .013), (.034, .012), (.030, .011)])
twig([(112, 52), (112, 64), (115, 77), (121, 89)], .0175, [(.032, .0115), (.036, .013), (.038, .0135), (.038, .0135), (.035, .012), (.030, .011)])
SPRINGS = [('braid', dict(stiffness=1.2, drag=.6, gravity=.15, radius=.024, limit=3, inward=.05, facing=[.5, 0, .866], breeze=.008))] + [(n, dict(stiffness=.70, drag=.45, gravity=.10, radius=.014)) for n in ('sideL', 'sideR')] + [(n, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for n in ('fringeL', 'fringeC', 'fringeR')]
# the braid rests on the chest: when the sliders change the dress under it, it is carried along
BODYK = [a_ + b_ for a_ in ('build', 'bust', 'waist', 'hips') for b_ in ('_min', '_max')] + ['age_young', 'age_mature']
with bpy.data.libraries.load(HERE + '/../outfit/outfit.blend', link=False) as (a_, b_): b_.objects = ['outfit']
_o = b_.objects[0]; _n = len(_o.data.vertices); _arm_g = {g.index for g in _o.vertex_groups if any(q in g.name for q in ('Arm', 'Hand', 'cape_', 'Shoulder'))}
_k = np.array([sum(g.weight for g in v.groups if g.group in _arm_g) < .45 for v in _o.data.vertices])
def _co(kb): c = np.empty(_n * 3); kb.data.foreach_get('co', c); return c.reshape(-1, 3)
_KB = _o.data.shape_keys.key_blocks; _B0 = _co(_KB[0]); _k &= (_B0[:, 0] > -.02) & (_B0[:, 1] < .03) & (_B0[:, 2] > .70) & (_B0[:, 2] < 1.30); _D = {k_: (_co(_KB[k_]) - _B0)[_k] for k_ in BODYK if k_ in _KB}; _B0 = _B0[_k]
def carried(P, key):
    """movement of the dress next to each point of the braid, averaged over a hand's breadth; a little more where it grows"""
    dd = np.linalg.norm((P[:, None] - _B0[None]) * [1, .8, 1], axis=2); m = dd.min(1, keepdims=True); w = np.exp(-((dd - m) / .024) ** 2); D_ = _D[key]; d = (w[..., None] * D_[None]).sum(1) / w.sum(1)[:, None]
    far = (w * np.linalg.norm(D_, axis=1)[None]).sum(1) / w.sum(1); out = (-d[:, 1] > 0); d[:, 1] = np.where(out, -np.maximum(-d[:, 1] * 1.12, .0), d[:, 1]); return d
def with_body(name, P, W, keys):
    i0 = JN.index('hair_braid_1'); bw = W[:, JN.index('upperChest')] + W[:, i0:i0 + 3].sum(1); ix = np.nonzero(bw > .01)[0]; K = dict(keys); out = []
    for k_ in BODYK:
        q = [carried(p_[ix], k_) * bw[ix, None] for p_ in P]; c = np.array(K.pop(k_, P[0]), float); c[ix] += q[0]; out.append((k_, c))
        for j, l_ in ((1, 'hair_short'), (2, 'hair_long')):                    # a shorter or longer braid lies on other parts of the dress
            e = q[j] - q[0]
            if np.abs(e).max() > .0012: c = P[0].copy(); c[ix] += e; out.append((k_ + '__' + l_, c))
    return list(K.items()) + out
_w = open(HERE + '/hairwrite.py').read()
for _a, _b in (("if name == 'hair': keys", "if name in ('hair', 'hair_metal'): keys"), ("        for nm, co in keys:", "        keys = with_body(name, P, W, keys)\n        for nm, co in keys:")):      # the gold tie moves with the length of the braid
    assert _a in _w; _w = _w.replace(_a, _b)
exec(compile(_w, 'hairwrite.py', 'exec'))
_s = json.load(open(HERE + '/springs.json'))
for c_ in _s['chains']:
    if c_['name'] == 'braid': c_['parent'] = 'upperChest'
json.dump(_s, open(HERE + '/springs.json', 'w'), indent=1)
