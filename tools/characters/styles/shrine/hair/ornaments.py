# Part of build_hair.py: the tie (white paper and cord) and the snow-crystal hairpin.
Pm['bow'] = dict(texture='../outfit/tex/gown_trim.png')
import importlib.util as _iu
_sp = _iu.spec_from_file_location('outfit_pattern', HERE + '/../outfit/pattern.py'); OP = _iu.module_from_spec(_sp); _sp.loader.exec_module(OP)
def px(k, u, v): x0, y0, x1, y1 = OP.R[k]; return st((x0 + 4 + u * (x1 - x0 - 8)) / OP.TX, 1 - (y0 + 4 + v * (y1 - y0 - 8)) / OP.TX)
def faces(P, N):
    nv, nu = P.shape[:2]; f = gridfaces(nu, nv, False); q = P.reshape(-1, 3); n = N.reshape(-1, 3); fn = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); b = (fn * n[f].sum(1)).sum(1) < 0; f = f.copy(); f[b] = f[b][:, ::-1]; return f[np.linalg.norm(fn, axis=1) > 1e-11]
def put(store, P, N, uv, line=.5, lit=1., W=head_only): store.add(P.reshape(-1, 3), nrm(N).reshape(-1, 3), uv.reshape(-1, 2), W(P), st(np.broadcast_to(line, P.shape[:2]), np.broadcast_to(lit, P.shape[:2]), 1., 1.).reshape(-1, 4), faces(P, N))
def cord(store, pts, r, key, k=6, line=.4, W=head_only):
    p = np.asarray(pts, float); T = nrm(np.gradient(p, axis=0)); a = nrm(np.cross(T, [.17, .29, .94])); b = np.cross(T, a); t = np.linspace(0, 2 * np.pi, k + 1); n = a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]; P = p[:, None] + n * np.broadcast_to(r, len(p))[:, None, None]; u, v = np.meshgrid(np.abs(np.linspace(-1, 1, k + 1)), np.linspace(0, 1, len(p))); put(store, P, n, px(key, v, u), line, W=W)
# paper sleeve round the hair: waisted in the middle, edges flaring; then the cord wound over it and tied at the back
yc = float(yaxis(TIE[2])); u = np.linspace(0, 2 * np.pi, 21); zz = np.array([.024, .019, .006, -.008, -.021, -.026]); rr = np.array([1.10, 1.05, 1.0, 1.0, 1.07, 1.13]); rx, ry = .0305, .0265
ring = lambda r, z, o=0.: st((rx * r + o) * np.sin(u), yc + .0005 + (ry * r + o) * np.cos(u), TIE[2] - .004 + z + 0 * u)
P = np.stack([ring(r, z) for r, z in zip(rr, zz)]); N = nrm(st(np.sin(u) / rx, np.cos(u) / ry, 0 * u)); N = np.stack([nrm(N + [0, 0, b]) for b in (.6, .3, 0, 0, -.3, -.6)]); uu, vv = np.meshgrid(u / (2 * np.pi), np.linspace(0, 1, 6)); put(bow, P, N, px('paper', uu, vv), np.array([1, .3, .2, .2, .3, 1])[:, None] * np.ones((1, 21)))
for z, key in ((.0035, 'cord'), (-.0050, 'thong')): cord(bow, ring(1., z, .0016), .0026, key, line=.5)
def on_tail(c, gap):
    """cord ends lie on the outside of the tail"""
    k = TIE[2] - c[:, 2]; y = tail_y(c[:, 2]) + np.interp(k, [-.02, .034, .08, .20], [.013, .0145, .038, .050]) * (1 + .28 * ss(.03, .12, k)) + .0115; c = c.copy(); c[:, 1] = np.maximum(c[:, 1], y + gap); return c
KP = np.array([0, yc + ry + .007, TIE[2] - .005]); t = np.linspace(0, 1, 13); q = np.sin(np.pi * t); zt = np.array([0, .0035, .009, .028, .036])
for s in (1, -1):
    cord(bow, KP + st(s * .034 * q ** .8, .004 * q, .012 * np.sin(2 * np.pi * t) + .006 * q), .0021, 'cord')
    e = np.array([KP, KP + [s * .008, .004, -.014], KP + [s * .014, .006, -.040], KP + [s * .016, .006, -.072]]); e = st(*[PC([0, .3, .65, 1], e[:, i])(np.linspace(0, 1, 9)) for i in range(3)]); e = on_tail(e, .0030); cord(bow, e, .0018, 'cord'); cord(bow, on_tail(e[-1] + st(0 * zt, 0 * zt, -zt), .0065), np.array([.0022, .0044, .0038, .0056, .0062]), 'tassel', k=8)
v_, u_ = np.meshgrid(np.linspace(0, np.pi, 6), np.linspace(0, 2 * np.pi, 9), indexing='ij'); n = st(np.sin(v_) * np.cos(u_), np.sin(v_) * np.sin(u_), np.cos(v_)); put(bow, KP + n * .0052, n, px('red', .5 + 0 * u_, .5 + 0 * u_), .4)
# snow-crystal hairpin on her left: a flat six-armed crystal of silver and ice on a crimson disc, a gold bud in the centre, two small bells on cords
MW = 1024.; mc = lambda i, v: st((i * 128 + 64) / MW + 0 * np.asarray(v, float), 1 - (16 + np.asarray(v, float) * 480) / MW)
ds = zdir(D(66), 1.553); ps = env(ds, .0155); Zs = nrm(envN(ds) + [.0, -.55, .05]); Ys = nrm(np.array([0, 0, 1.]) - Zs * Zs[2]); Xs = np.cross(Ys, Zs)
def bar(a, b, w, h, i, zoff=0.):
    """long bevelled bar from a to b in the plane of the crystal"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; e = np.array([-d[1], d[0]]); to = lambda q_, z: ps + q_[0] * Xs + q_[1] * Ys + (z + zoff) * Zs; T = []; NN = []; U = []
    for s_ in (1, -1):
        m1, m2, r1, r2 = to(a + d * min(L * .2, w) + e * w * s_, 0), to(b - d * min(L * .3, w * 1.6) + e * w * s_, 0), to(a + d * w, h), to(b - d * w, h)
        for pt in ((to(a, 0), m1, r1), (m1, r2, r1), (m1, m2, r2), (m2, to(b, 0), r2)):
            fn = np.cross(pt[1] - pt[0], pt[2] - pt[0]); pt = pt if fn @ Zs > 0 else pt[::-1]; fn = nrm(fn if fn @ Zs > 0 else -fn); T += list(pt); NN += [nrm(fn * .5 + Zs)] * 3; U += [mc(i, .15 + .75 * (.5 - .5 * s_ * float(e @ np.array([-.45, .9]))))] * 3
    T = np.array(T); metal.add(T, np.array(NN), np.array(U), head_only(T), np.ones((len(T), 4)) * [.7, 1, 1, 1], np.arange(len(T)).reshape(-1, 3))
RS = .0225
for j in range(6):
    a = j * np.pi / 3 + np.pi / 2; d = np.array([np.cos(a), np.sin(a)]); bar(d * .002, d * RS, .0020, .0022, 2)
    for r_, l_ in ((.46, .0078), (.72, .0056)):
        for s in (1, -1): b_ = a + s * np.pi / 3; bar(d * RS * r_, d * RS * r_ + np.array([np.cos(b_), np.sin(b_)]) * l_, .0014, .0016, 2, .0002)
def orb(c, r, i, lat=7, lon=10): v_, u_ = np.meshgrid(np.linspace(0, np.pi, lat), np.linspace(0, 2 * np.pi, lon + 1), indexing='ij'); n = st(np.sin(v_) * np.cos(u_), np.sin(v_) * np.sin(u_), np.cos(v_)); put(metal, c + n * r, n, mc(i, v_ / np.pi), .6)
orb(ps + Zs * .0018, .0046, 0)
t = np.linspace(0, 2 * np.pi, 25); disc = np.stack([np.tile(ps - Zs * .0012, (25, 1))] + [ps - Zs * z + np.cos(t)[:, None] * Xs * r + np.sin(t)[:, None] * Ys * r for z, r in ((.0016, .0125), (.0060, .0135))]); put(metal, disc, np.broadcast_to(Zs, disc.shape), mc(4, np.broadcast_to(np.array([.35, .7, .95])[:, None], (3, 25))), .6)
b0 = ps - Ys * .0135 - Zs * .001
for dx, L_ in ((-.0045, .020), (.0045, .030)): o = b0 + Xs * dx; e = o + nrm(np.array([.002, -.004, -1.])) * L_ + envN(ds) * .002; cord(bow, np.linspace(o, e, 4), .0012, 'cord', k=5); orb(e - [0, 0, .0052], .0058, 0)
