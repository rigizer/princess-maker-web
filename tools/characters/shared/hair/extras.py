# Part of build_hair.py (run by it, shares its names): ribbon bow, tiara, earrings.
# ---- small builders ---------------------------------------------------------------------------------------------------
def geo_normal(P): return nrm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
def sheet(fn, nu, nv, bones, uv, store, line=1., lit=1., flip=None):
    """open grid fn(u,v)->(nv,nu,3) with its own normals (ribbon)"""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = fn(u, v); N = geo_normal(P); full = lambda x: np.broadcast_to(x(u, v) if callable(x) else x, u.shape)
    store.add(P.reshape(-1, 3), N.reshape(-1, 3), uv(u, v).reshape(-1, 2), bones(P, u, v), st(full(line), full(lit), 1., 1.).reshape(-1, 4), gridfaces(nu, nv, False))
def ball(store, c, r, uv, lat=6, lon=8, W=head_only):
    u, v = np.meshgrid(np.arange(lon + 1) / lon * 2 * np.pi, np.linspace(0, np.pi, lat)); n = st(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)); P = np.array(c) + n * np.asarray(r)
    f = gridfaces(lon + 1, lat, True); f = f[[len(set(map(tuple, np.round(P.reshape(-1, 3)[t], 7)))) == 3 for t in f]]
    store.add(P.reshape(-1, 3), nrm(n / np.asarray(r)).reshape(-1, 3), st(np.full(u.shape, uv), 1 - (.04 + .92 * v / np.pi)).reshape(-1, 2), W(P), np.ones((u.size, 4)) * [.7, 1, 1, 1], f)
def plate(outline, ridge, X, Y, Z, org, th, u, store=None, back=True, tone=(.12, .8)):
    """bevelled plate: closed outline (n,2) and one ridge point per outline vertex, in the plane X,Y; Z faces the viewer.
    Flat facets; each facet takes a tone of its swatch column from its slope, so the bevel reads without lighting."""
    store = store or metal; o = np.asarray(outline, float); r = np.asarray(ridge, float); m = len(o); to = lambda p, h: org + p[:, :1] * X + p[:, 1:2] * Y + h * Z
    for sd in ((1, -1) if back else (1,)):
        A_ = to(o, 0.); R_ = to(r, sd * th); j = np.roll(np.arange(m), -1); tri = []; nn = []; uu = []
        for i in range(m):
            for t in ((A_[i], A_[j[i]], R_[j[i]]), (A_[i], R_[j[i]], R_[i])):
                c_ = np.cross(t[1] - t[0], t[2] - t[0])
                if np.linalg.norm(c_) < 1e-11: continue
                c_ = nrm(c_); fl = (c_ * Z).sum() * sd < 0; t = t[::-1] if fl else t; c_ = -c_ if fl else c_; tri += list(t); nn += [nrm(c_ * .3 + Z * sd)] * 3
                k = .5 + .5 * float((c_ * nrm(-X * .45 + Y * .8 + Z * .2)).sum()); uu += [(u, 1 - (tone[0] + (tone[1] - tone[0]) * (1 - k)))] * 3
        tri = np.array(tri); store.add(tri, np.array(nn), np.array(uu), head_only(tri), np.ones((len(tri), 4)), np.arange(len(tri)).reshape(-1, 3))
def star(r, ri=.46, n=5, rot_=0.):
    a = np.pi / 2 + rot_ + np.arange(2 * n) * np.pi / n; R = np.where(np.arange(2 * n) % 2 == 0, r, r * ri); o = st(np.cos(a) * R, np.sin(a) * R); return o, o * 0
def moon(r, open_=52, wd_=.50, n=17, turn=0.):
    """crescent: outer arc of radius r, open toward `turn` (0 = up)"""
    a = np.linspace(D(90 + open_), D(450 - open_), n) + turn; t = np.sin(np.linspace(0, np.pi, n)) ** .8 * r * wd_; mid = st(np.cos(a), np.sin(a)); o = np.concatenate([mid * r, (mid * (r - t)[:, None])[::-1]]); c_ = mid * (r - t * .5)[:, None]
    return o, np.concatenate([c_, c_[::-1]])
UC = lambda i: (i * 64 + 32) / 512                               # swatch columns of accessory_map: 0 gold 1 pale gold 2 pearl 3 sapphire 4 rose 5 deep gold 6 white gold 7 moonstone
# ---- bow (the outfit's own ribbon patches, so it follows gown_main) ---------------------------------------------------
BP = np.array(Pm['bow']['pos']); kb = Pm['bow']['scale']; BS = Pm['bow']['texture_px']
for i, x in enumerate((1, -1)): chain('ribbon' + 'LR'[i], [BP + [x * .008, .012, -.01], BP + [x * .030, .030, -.085], BP + [x * .040, .026, -.17]])
def RB(name, turn=False):
    x0, y0, x1, y1 = Pm['bow']['rects'][name]; x0, y0, x1, y1 = x0 + 6, y0 + 6, x1 - 6, y1 - 6
    return (lambda u, v: st((x0 + v * (x1 - x0)) / BS, 1 - (y0 + (1 - u) * (y1 - y0)) / BS)) if turn else (lambda u, v: st((x0 + u * (x1 - x0)) / BS, 1 - (y0 + v * (y1 - y0)) / BS))
def loop(s, back):
    def fn(u, v):
        c = u * 2 - 1; w = (.012 + .030 * ss(0, .60, v)) * np.sqrt(np.clip(1 - .80 * np.clip((v - .66) / .34, 0, 1) ** 2.4, 0, 1)) * kb; x = .094 * kb * (1 - (1 - v) ** 1.25); puff = .038 * kb * np.sin(np.pi * v ** .8) ** .8
        fold = .0035 * np.sin(u * 9 + 1) * np.exp(-v * 3) * kb; y = .014 + (puff * (1 - .35 * c * c) + fold if not back else -.016 * np.sin(np.pi * v) * (1 - .5 * c * c)) - .036 * v * v * kb
        return BP + st(s * x, y, c * w + .024 * v * kb + .010 * np.sin(np.pi * v) * kb)
    return fn
for s in (1, -1):
    for back in (False, True):
        P_ = loop(s, back)(*np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 9))); g = geo_normal(P_); out = (g[..., 1].mean() > 0) != back
        u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 9)); N = g if out else -g
        bow.add(P_.reshape(-1, 3), N.reshape(-1, 3), RB('loop', True)(u, v).reshape(-1, 2), head_only(P_), st(.8 * ss(0, .2, v), 1., 1., 1.).reshape(-1, 4), gridfaces(7, 9, not out))
    def tail(u, v, s=s):
        c = u * 2 - 1; w = (.009 + .017 * v ** .8) * kb; z = -.010 - .200 * v * kb + .022 * (1 - np.abs(c)) * ss(.72, 1, v); x = s * (.006 + .040 * v + .004 * np.sin(v * 6) * v) * kb + c * w
        return BP + st(x, .016 + .052 * np.sin(np.pi * v ** .8 * .72) + .006 * np.sin(v * 7 + c) * v + .011 * (1 - c * c) * ss(0, .25, v), z)
    i0 = JN.index('hair_ribbon' + ('L' if s > 0 else 'R') + '_1')
    def tw(P, u, v, i0=i0):
        W = np.zeros(u.shape + (NB,)); L = along(-v, [0, -.25, -.8]); W[..., 0] = L[..., 0]; W[..., i0] = L[..., 1]; W[..., i0 + 1] = L[..., 2]; return W.reshape(-1, NB)
    u, v = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 13)); P_ = tail(u, v); g = geo_normal(P_); out = g[..., 1].mean() > 0
    # UV: the tail patch between its light edge and its white sheen, mirrored, so that the tails have the tone of the loops
    for fl in (False, True):                                     # both faces: the ribbon tails turn in the wind
        bow.add((P_ - (g if out else -g) * (.0008 * fl)).reshape(-1, 3), ((g if out else -g) * (1 if not fl else -1)).reshape(-1, 3), RB('tail')(.20 + .20 * (1 - np.abs(2 * u - 1)), v).reshape(-1, 2), tw(P_, u, v), st(.6 * ss(0, .2, v) * (not fl), (.80 + .20 * ss(.02, .22, v)) if not fl else .6, 1., 1.).reshape(-1, 4), gridfaces(5, 13, out == fl))
ball(bow, BP + [0, .024, 0], (.0135 * kb, .0125 * kb, .0165 * kb), 0, 7, 10)
bow.UV[-1] = RB('knot')(np.full(len(bow.UV[-1]), .5), .05 + .9 * (1 - bow.UV[-1][:, 1]))
# ---- tiara: a real little crown front with a crescent-and-star centrepiece ---------------------------------------------
TI = Pm['tiara']; ts = TI['scale']; PHT = D(TI['ph']); TA = D(TI['half_deg'])
def tdir(al): return st(np.sin(al), -np.cos(al) * np.sin(PHT), np.cos(al) * np.cos(PHT))
def tframe(al, lift=0.):
    """point on the hair under the tiara, direction along the band, the tiara's own up (leans back a little) and facing"""
    al = np.asarray(al, float); p = env(tdir(al), TI['lift'] + lift); e = 1e-3; t = nrm(env(tdir(al + e), TI['lift'] + lift) - env(tdir(al - e), TI['lift'] + lift)); n = envN(tdir(al))
    up = nrm(n * .80 + st(0, .10, .60)); up = nrm(up - t * (up * t).sum(-1, keepdims=True)); z = np.cross(t, up); z = np.where((z[..., 1:2] < 0), z, -z); return p, t, up, z
PEAKS = [(0., 1.), (.30, .62), (.58, .40), (.84, .20)]            # position along the half band, height
def crest(a):
    """height of the tiara's upper edge along the band (a = -1..1): scallops that rise to the centre"""
    a = np.abs(a); h = np.zeros_like(a)
    for c_, k in PEAKS: h = np.maximum(h, k * np.clip(1 - ((a - c_) / .17) ** 2, 0, 1) ** .7)
    return np.maximum(h, .16 * (1 - a) + .06) * TI['height'] * ts
def tube(path, r, u, sides=5, store=None, tone=(.1, .75)):
    store = store or metal; p = np.asarray(path); T = nrm(np.gradient(p, axis=0)); n0 = proxyN(p); b = nrm(np.cross(T, n0)); n1 = np.cross(b, T); q = np.arange(sides + 1) / sides * 2 * np.pi
    N = np.cos(q)[None, :, None] * b[:, None] + np.sin(q)[None, :, None] * n1[:, None]; P = p[:, None] + N * np.asarray(r).reshape(-1, 1, 1)
    UVt = st(np.full(N.shape[:2], u), 1 - (tone[0] + (tone[1] - tone[0]) * (.5 - .5 * np.sin(q))[None] * np.ones((len(p), 1)))); f = gridfaces(sides + 1, len(p), False); tri = P.reshape(-1, 3)[f]
    if (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N.reshape(-1, 3)[f[:, 0]]).sum() < 0: f = f[:, ::-1]
    store.add(P.reshape(-1, 3), N.reshape(-1, 3), UVt.reshape(-1, 2), head_only(P.reshape(-1, 3)), np.ones((P.shape[0] * P.shape[1], 4)), f)
na = 41; aa = np.linspace(-1, 1, na); p, t, up, z = tframe(aa * TA); fade = ss(1., .82, np.abs(aa))
tube(p + up * .0014, .0030 * ts * (.5 + .5 * fade), UC(1))                                           # base band
top = p + up * (crest(aa) * fade + .0012)[:, None] + z * .0006; tube(top, .0019 * ts * (.5 + .5 * fade), UC(6), 4)       # crest rail
# the web between band and rail: a thin plate, front and back, in the deeper gold so the pale rails read as its rim
for sd in (1, -1):
    Pw = np.stack([p + up * .0012 + z * sd * .0007, (p + up * .0012 + top) / 2 + z * sd * .0016, top + z * sd * .0004]); Nw = np.stack([nrm(z * sd - up * .3), z * sd, nrm(z * sd + up * .3)])
    vv_ = np.array([.78, .45, .25])[:, None] * np.ones((1, na)); metal.add(Pw.reshape(-1, 3), Nw.reshape(-1, 3), st(np.full((3, na), UC(1)), 1 - vv_).reshape(-1, 2), head_only(Pw.reshape(-1, 3)), np.ones((3 * na, 4)), gridfaces(na, 3, sd > 0))
# centrepiece: a crescent cradling a sapphire star, each on a slightly larger deep-gold backing that works as its outline
p0, t0, u0, z0 = tframe(0.); Hc = TI['height'] * ts; X0 = t0 if t0[0] > 0 else -t0
cm = p0 + u0 * (Hc * .62) + X0 * (.0042 * ts) + z0 * .0022; R = TI['moon_r'] * ts; TURN = D(-38)          # the crescent opens up and to her right
o, c_ = moon(R * 1.09, 44, .60, turn=TURN); plate(o, c_, X0, u0, z0, cm - z0 * .0012, .0010, UC(0), tone=(.25, .7))
o, c_ = moon(R, 46, .54, turn=TURN); plate(o, c_, X0, u0, z0, cm, .0032 * ts, UC(6), tone=(.05, .8))
cs = cm + (u0 * np.cos(TURN) - X0 * np.sin(TURN)) * (-R * .0) + u0 * (R * .42) - X0 * (R * .40) + z0 * .0018; rs = TI['star_r'] * ts
o, c_ = star(rs * 1.24, .50, rot_=D(8)); plate(o, c_, X0, u0, z0, cs - z0 * .0008, .0010, UC(6), back=False, tone=(.0, .3))
o, c_ = star(rs, .48, rot_=D(8)); plate(o, c_, X0, u0, z0, cs, .0044 * ts, UC(3), back=False, tone=(.0, .85))
ball(metal, p0 + u0 * .0035 + z0 * .0030, .0032 * ts, UC(4), 5, 8)                                       # rose gem on the band
for s in (1, -1):
    for c_, k in PEAKS[1:]:
        pk, tk, uk, zk = tframe(s * c_ * TA); xk = tk if tk[0] * s > 0 else -tk; hk = float(crest(np.array(c_))) * float(ss(1., .82, c_))
        if k > .5: o, cc = star(.0062 * ts, .46); plate(o, cc, xk, uk, zk, pk + uk * (hk + .0045) + zk * .001, .0022, UC(6), back=False, tone=(.0, .7)); ball(metal, pk + uk * .0032 + zk * .0028, .0022 * ts, UC(3), 4, 6)
        else: ball(metal, pk + uk * (hk + .0030) + zk * .0008, (.0030 if k > .3 else .0022) * ts, UC(2), 5, 7)
    for c_ in (.15, .44, .71): pk, tk, uk, zk = tframe(s * c_ * TA); ball(metal, pk + uk * .0020 + zk * .0030, .0017 * ts, UC(2), 4, 6)
# ---- earrings: pearl stud, tiny star, moonstone drop ---------------------------------------------------------------------
for s in (1, -1):
    L0 = np.array(Pm['ear']['lobe']) * [s, 1, 1]; hg = Pm['ear']['hang']; ball(metal, L0 - [0, 0, hg / 2], (.0008, .0008, hg / 2 + .001), UC(0), 4, 5); L = L0 - [0, 0, hg]; z_ = nrm(np.array([s * .5, -.85, 0])); x_ = nrm(np.cross(np.array([0, 0, 1.]), z_)); ball(metal, L + z_ * .002, .0027, UC(2), 5, 7)
    o, c_ = star(.0052); plate(o, c_, x_, np.array([0, 0, 1.]), z_, L + [0, 0, -.0085] + z_ * .002, .0016, UC(0)); ball(metal, L + [0, 0, -.0185] + z_ * .002, (.0021, .0021, .0042), UC(7), 5, 7)
