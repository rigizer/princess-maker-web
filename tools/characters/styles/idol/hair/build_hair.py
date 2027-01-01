"""Hair of the idol: airy fringe, hair combed to two ties of different height, a long and a short tail, prism ornaments and ribbons."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
side_chains(); fringe_chains()
def swept():
    """fringe that leaves one point above her left eye: a long sweep to her right with one long centre lock, a short turn to her left"""
    Q = Pm['sweep']; tp, pp = D(Q['part'][0]), D(Q['part'][1])
    for i, (x, w, dz, bend, lift, tl, sk) in enumerate(Q['clumps']):
        th1 = np.arctan2(x, .094) * 1.06; d1 = zdir(th1, Q['z'] + dz); a0 = tp + .66 * (th1 - tp); d0 = dirv(a0, D(np.interp(abs(np.degrees(a0)), [0, 32, 54, 64], Q['roots']))); t = np.linspace(0, 1, 60); om = np.arccos(np.clip((d0 * d1).sum(), -1, 1))
        d = (np.sin((1 - t) * om)[:, None] * d0 + np.sin(t * om)[:, None] * d1) / np.sin(om); off = (Q['lift'] + lift) * np.sin(np.pi * t ** 2.) ** .9 * ss(1, .8, t) + .0045 * np.sin(np.pi * np.clip(t / .6, 0, 1)) - .003 * ss(.10, 0, t) - Q['tuck'] * ss(.82, 1, t); p = env(d, off); e = nrm(np.cross([0, 0, 1.], envN(d)))
        p = p + e * (bend * ss(.45, 1, t) ** 1.5 + Q['arc'] * np.sign(x - Q['x']) * np.sin(np.pi * t) * ss(.15, .6, t))[:, None]; p, f, Lt = resample(p, 14, 1.3); tf = 1 - .036 * (.8 + 10 * w) / Lt; wd = w * taper(f, tf, 1.7, .30, .92); th_ = np.minimum(.0035 + .16 * wd, .009) * ss(1., .90, f) ** .7
        e = nrm(np.cross([0, 0, 1.], proxyN(p))); p = p + e * (sk * (w - wd) / 2 * (f > tf))[:, None]
        sweep(np.stack([p] * 3), wd, th_, paint.FRINGE[i % 12], 1 - (1 - f) * Lt / SSPAN, fringeW, nf=6, closed=7, tilt=D(tl) * ss(.15, .5, f), line=.5 * ss(.40, .7, f) * (1 - .6 * ss(.9, 1, f)), lit=.80 + .20 * ss(.2, .6, f) - (.08 if i % 2 else 0) * ss(.5, .2, f), fringe=True, mirror=x < Q['x'], tag='fringe', back_lit=.3)
swept()
_k = len(hair.P); _t = len(hair.tag); side_locks()
def tuck(k0, t0, za=1.548, zb=1.590, deep=.020, cut=1.606):
    """the locks beside the face grow out from under the combed hair: their upper part is sunk below it, what lies deeper is dropped"""
    off = sum(p.shape[1] for p in hair.P[:k0]); tg = hair.tag[:t0]; ti = t0
    for i in range(k0, len(hair.P)):
        P = hair.P[i].copy(); P -= envN(nrm(P - C)) * (deep * ss(za, zb, P[..., 2]))[..., None]; hair.P[i] = P; F = hair.F[i]; top = P[0][F - off][:, :, 2].min(1) > cut; tg += [hair.tag[ti]] * int((~top).sum()); ti += len(F); hair.F[i] = F[~top]; off += P.shape[1]
    hair.tag[:] = tg
tuck(_k, _t)
# ---- 1. hair combed from the parting, the hairline and the nape to the ties ------------------------------------------------
TIE = {s: Pm['tails'][k] for s, k in ((1, 'L'), (-1, 'R'))}
def tie_dir(s): return dirv(D(s * TIE[s]['th']), D(TIE[s]['ph']))
def boundary(s, q):
    """start of a combed lock, q 0..1: side hairline in front, up to the parting, back along it, down to the nape, forward behind the ear"""
    K = np.array(Pm['comb']['path']); k = np.linspace(0, 1, len(K)); return dirv(D(s * np.interp(q, k, K[:, 0])), D(np.interp(q, k, K[:, 1])))
KP = np.array(Pm['comb']['path'], float); _d = np.stack([dirv(D(a_), D(b_)) for a_, b_ in KP]); KQ = np.concatenate([[0], np.cumsum(np.arccos(np.clip((_d[1:] * _d[:-1]).sum(-1), -1, 1)))]); KQ /= KQ[-1]
def comb(s):
    """the combed side of the head as one closed surface: every strand of it is a shallow ridge, neighbours share their edge, so neither the parting nor the ear can open. At the nape the ridges run out into flat points that lie on the skin"""
    d1 = tie_dir(s); g_ = np.random.default_rng(5 + s); n = Pm['comb']['n']; w0 = g_.uniform(.72, 1.28, n); e_ = np.concatenate([[0], np.cumsum(w0) / w0.sum()]); nf, m = 5, 12; t = np.linspace(0, 1, m) ** 1.15; x = np.linspace(-1, 1, nf + 1)
    for i in range(n):
        q = e_[i] + (x + 1) / 2 * (e_[i + 1] - e_[i]); th, ph = np.interp(q, KQ, KP[:, 0]), np.interp(q, KQ, KP[:, 1]); mid = (e_[i] + e_[i + 1]) / 2; back = float(np.interp(mid, KQ, KP[:, 1]) > 97 and 112 < np.interp(mid, KQ, KP[:, 0]) < 177); ph = ph + back * (g_.uniform(6, 11) * (1 - np.abs(x) ** 1.3) - 2.5)
        d0 = dirv(D(s * th), D(ph)); om = np.arccos(np.clip(d0 @ d1, -1, 1)); d = (np.sin((1 - t)[:, None] * om) / np.sin(om))[..., None] * d0 + (np.sin(t[:, None] * om) / np.sin(om))[..., None] * d1
        wid = np.linalg.norm(d[:, 1:] - d[:, :-1], axis=-1).sum(1) * .11; h = np.minimum(.0016 + .17 * wid, .0062)[:, None] * (1 - np.abs(x + .12 * (1 - x * x)) ** 2.4) * ss(-.02, .14, t)[:, None]; off = Pm['comb']['lift'] * np.sin(np.pi * np.clip(t, .0, 1) ** .8)[:, None] - .0030 * ss(.22, 0, t)[:, None] - back * .0045 * ss(.16, 0, t)[:, None] * (1 - np.abs(x)) + h - .0012
        P = env(d, off); N0 = envN(d); G = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); G = nrm(G + 1e-12 * N0); G = G * np.sign((G * N0).sum(-1, keepdims=True)); N = nrm(.45 * G + .55 * N0); x0, x1, y0, y1 = paint.FRINGE[(i * 5) % 12]; X, Y = np.meshgrid((x + 1) / 2, .10 + .55 * t)
        uv = st((x0 + 3 + X * (x1 - x0 - 6)) / TS, 1 - (y0 + Y * (y1 - y0)) / TS); occ = 1 - .30 * np.abs(x) ** 3 * ss(0, .1, t)[:, None] - .10 * ss(.10, 0, t)[:, None]; F = gridfaces(nf + 1, m, False); tri = P.reshape(-1, 3)[F]; F = F if (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
        hair.add(P.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), head_only(P), st(.35 * ss(.05, .3, t)[:, None] + 0 * x, occ, ss(0, .2, t)[:, None] + 0 * x, 1 + 0 * occ).reshape(-1, 4), F, 'comb')
for s in (1, -1): comb(s)
def cap():
    nu, nv = 32, 10; th = np.linspace(-np.pi, np.pi, nu); a = np.abs(th); phm = D(64) + D(26) * ss(D(50), D(82), a) + D(20) * ss(D(105), D(140), a) + D(3.5) * np.sin(a * 13) * ss(D(110), D(130), a)
    u, v = np.meshgrid(np.arange(nu), np.linspace(0, 1, nv)); d = dirv(th[u], v * phm[u] + 1e-4); P = env(d, -.0065); x0, x1, y0, y1 = paint.CAP
    T = st((x0 + 4 + (u / (nu - 1)) * (x1 - x0 - 8)) / TS, 1 - (y0 + 4 + v * (y1 - y0 - 8)) / TS); hair.add(P.reshape(-1, 3), envN(d).reshape(-1, 3), T.reshape(-1, 2), head_only(P), st(0 * v, .55 + 0 * v, 0 * v, 1 + 0 * v).reshape(-1, 4), gridfaces(nu, nv, True), 'cap')
cap()
# ---- 2. tails ----------------------------------------------------------------------------------------------------------------
from scipy.spatial import cKDTree
def spline(pts, n=240):
    pts = np.array(pts, float); k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); from scipy.interpolate import CubicSpline as CS
    return resample(CS(k / k[-1], pts)(np.linspace(0, 1, 400)), n)[0]
def tail(s):
    k = 'L' if s > 0 else 'R'; Q = Pm['tails'][k]; base = env(tie_dir(s), .004); g_ = np.random.default_rng(Q['seed']); AX = []
    for L in LEN:
        a = np.array(Q['axis'] if L == 'mid' else Q['axis_' + L], float) * [s, 1, 1]; AX.append(spline(np.vstack([base - envN(tie_dir(s)) * .004, base + envN(tie_dir(s)) * .012, a])))
    F1 = []                                                                                 # frames along each axis: no twist of their own
    for ax in AX:
        T = nrm(np.gradient(ax, axis=0)); n1 = np.zeros_like(ax); v = np.array([0, -1., 0])
        for i in range(len(ax)): v = nrm(v - T[i] * (v * T[i]).sum()); n1[i] = v
        F1.append((n1, np.cross(T, n1)))
    Ln = [path_len(a)[-1] for a in AX]; tr = [cKDTree(a) for a in AX]; kn = np.linspace(0, 1, len(AX[0])); B = Q['bones']; chain('tail' + k, [AX[0][int(round(x * (len(AX[0]) - 1)))] for x in np.linspace(.02, 1, B + 1)])
    i0 = JN.index(f'hair_tail{k}_1')
    def bones(P, *a_):
        P = P.reshape(-1, 3); f = kn[tr[0].query(P)[1]]; x = np.clip(f * B + .5 - .30, 0, B); j = np.minimum(x.astype(int), B - 1); w = x - j; w = w * w * (3 - 2 * w); W = np.zeros((len(P), NB)); r = np.arange(len(P)); c = lambda q: np.where(q == 0, 0, i0 + q - 1); W[r, c(j)] += 1 - w; W[r, c(j + 1)] += w; return W
    cur = [0]
    def tN(p):
        q = p.reshape(-1, 3); L = int(np.argmin([t_.query(q)[0].mean() for t_ in tr])) if len(q) > 12 else 0; i = tr[L].query(q)[1]; T = nrm(np.gradient(AX[L], axis=0))[i]; r = q - AX[L][i]; r = r - T * (r * T).sum(-1, keepdims=True); l = np.linalg.norm(r, axis=-1, keepdims=True)
        out = nrm(st(q[:, 0] * 0 + s * .5, -.6 + 0 * q[:, 0], .3 + 0 * q[:, 0])); k_ = ss(.0, .014, l); return nrm(r / np.maximum(l, 1e-6) * k_ + out * (1 - k_) + [0, 0, .10]).reshape(p.shape)
    def strand(a0, rho, fe, w, box, tw, flick, n, nf, ph, lit=1., f0=0., tag='tail', vis=1.):
        Ps = []
        for L in range(3):
            short = L == 1; t = np.linspace(f0, fe, 160); ax = np.stack([np.interp(t, kn, AX[L][:, c]) for c in range(3)], -1); n1, n2 = (np.stack([np.interp(t, kn, F1[L][j][:, c]) for c in range(3)], -1) for j in (0, 1)); u = (t - f0) / (fe - f0); R = Q['radius'] * (.80 if short else 1.)
            bulge = ss(0, .20, t) * (.35 + .65 * ss(0, .34, t)) * (1 - .42 * ss(.40, 1, t)); ang = a0 + tw * t ** 1.15 * (.6 if short else 1); wob = Q['wave'] * ss(.12, .5, t) * np.sin(2 * np.pi * (t * Ln[L] / Q['wavelength']) + ph)
            r = R * rho * bulge + .007 * np.minimum(rho, 1) + wob * .6 + flick * ss(.66, 1, u) ** 1.5; p = ax + n1 * (np.cos(ang) * r)[:, None] + n2 * (np.sin(ang) * r)[:, None]; side = nrm(-n1 * np.sin(ang)[:, None] + n2 * np.cos(ang)[:, None])
            curl = ss(.58, 1, u) ** 1.4; p = p + side * (wob + Q['hook'] * np.sign(flick or 1) * curl)[:, None] + st(0, 0, abs(flick) * .25 * ss(.80, 1, u) ** 1.6); Ps.append(resample(p, n, 1.15))
        p = np.stack([q[0] for q in Ps]); f = Ps[0][1]; Lt = Ps[0][2]; wd = w * taper(f, .62, 1.8, .22, .30); th_ = np.minimum(.004 + .21 * wd, .014) * ss(1., .92, f) ** .6
        sweep(p, wd, th_, box, 1 - (1 - f) * Lt / LSPAN, bones, nf=nf, closed=1, tilt=D(Q['tilt']) * ss(0, .3, f), line=.55 * ss(.04, .2, f) * (1 - .5 * ss(.88, 1, f)), lit=lit, gloss=vis, mirror=s < 0, tag=tag, twist=D(12) * ss(.55, 1, f) * np.sign(flick or 1), edge=.42, proxy=tN)
    N_ = Q['outer']
    for i in range(N_):
        a0 = 2 * np.pi * (i + g_.uniform(-.18, .18)) / N_; fe = Q['ends'][i % len(Q['ends'])]; strand(a0, g_.uniform(.92, 1.12), fe, Q['width'] * g_.uniform(.78, 1.15), paint.LONG[i % 8], D(Q['twist']), Q['flick'] * (1.25 if i % 2 else .55) * (1 if i % 3 else -.5), 24, 6, .5 * i + g_.uniform(0, .5))
    for i in range(Q['inner']):
        a0 = 2 * np.pi * (i + .5) / Q['inner']; strand(a0, .38, .96 - .05 * i, Q['width'] * 1.05, paint.LONG[(i + 3) % 8], D(Q['twist'] * .7), .012, 18, 4, 1.3 * i, lit=.66, vis=.2, tag='core')
    for i in range(Q['wisps']): strand(g_.uniform(0, 6.28), 1.32, g_.uniform(.62, .86), .013, paint.LONG[8 + i % 4], D(Q['twist'] * 1.2), Q['flick'] * .9, 18, 2, g_.uniform(0, 6), tag='wisp', f0=.03)
    n_ = nrm(AX[0][14] - AX[0][0]); return AX[0][9], n_
ties = {s: tail(s) for s in (1, -1)}
# ---- 3. ornaments ----------------------------------------------------------------------------------------------------------------
_x = open(HERE + '/extras.py').read(); exec(compile(_x[:_x.index('# ---- bow')], 'extras.py', 'exec'))            # small builders only
NC = 16; UQ = lambda i: (i + .5) / NC                                                         # swatches: 0-5 prism hues, 6 pale gold, 7 gold, 8 white, 9 deep violet
def facet(tri, u, tone=None, X=None):
    """flat coloured triangle; its tone comes from its slope, so the cut shows under any light"""
    tri = np.asarray(tri, float); c = np.cross(tri[1] - tri[0], tri[2] - tri[0]); c = nrm(c); k = .5 + .5 * float(c @ nrm(np.array([-.45, -.55, .70]))) if tone is None else tone
    metal.add(tri, np.repeat(c[None], 3, 0), np.repeat(np.array([[u, .06 + .88 * k]]), 3, 0), head_only(tri), np.tile([.9, 1, 1, 1.], (3, 1)), np.array([[0, 1, 2]]))
def crystal(c, ax, up, l0, l1, r, hue, flat=.62, m=6):
    """cut prism: long point l1, short point l0, girdle of m corners, flattened along `up`; neighbouring facets take neighbouring hues"""
    ax, up = nrm(np.asarray(ax, float)), np.asarray(up, float); up = nrm(up - ax * (up @ ax)); sd = np.cross(ax, up); a = (np.arange(m) + .5) / m * 2 * np.pi; G = c + np.outer(np.cos(a) * r, sd) + np.outer(np.sin(a) * r * flat, up); A, B_ = c + ax * l1, c - ax * l0
    for i in range(m):
        j = (i + 1) % m
        for tip, q in ((A, 0), (B_, 1)):
            t = [G[i], G[j], tip]; n = np.cross(t[1] - t[0], t[2] - t[0]); t = t if n @ (t[0] + t[1] + tip - 3 * c) > 0 else [t[0], t[2], t[1]]; facet(t, UQ((hue + (i * 2 + q) % 3) % 6))
def ring_(c, ax, r, h, u):
    ax = nrm(ax); x = nrm(np.cross(ax, [0, 1, .2])); y = np.cross(ax, x); m = 14; a = np.arange(m + 1) / m * 2 * np.pi; rad = np.outer(np.cos(a), x) + np.outer(np.sin(a), y); P = np.stack([c + rad * r * k + ax * h * z for k, z in ((.90, -1), (1.06, -.7), (1.06, .7), (.90, 1))]); N = np.stack([nrm(rad + ax * z) for z in (-.9, -.2, .2, .9)])
    F = gridfaces(m + 1, 4, False); tri = P.reshape(-1, 3)[F]; F = F if (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]; metal.add(P.reshape(-1, 3), N.reshape(-1, 3), st(np.full((4, m + 1), u), np.array([.3, .6, .8, .95])[:, None]).reshape(-1, 2), head_only(P.reshape(-1, 3)), np.ones((4 * m + 4, 4)), F)
BS = 2048; RC = Pm['bow_rects']
def RB(name, u, v): x0, y0, x1, y1 = RC[name]; return st((x0 + 6 + u * (x1 - x0 - 12)) / BS, 1 - (y0 + 6 + v * (y1 - y0 - 12)) / BS)
def ribbon(c, X, Y, Z, k, tails, chain_, col):
    """two full loops and streamers; X along the bow, Y up, Z facing out"""
    X, Y, Z = (nrm(np.asarray(v, float)) for v in (X, Y, Z)); to = lambda p: c + p[..., :1] * X + p[..., 1:2] * Y + p[..., 2:3] * Z; u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 8))
    for s in (1, -1):
        for back in (0, 1):
            q = u * 2 - 1; w = (.010 + .034 * ss(0, .6, v)) * np.sqrt(np.clip(1 - .75 * np.clip((v - .68) / .32, 0, 1) ** 2.4, 0, 1)); x = s * .088 * (1 - (1 - v) ** 1.3); z = (.034 * np.sin(np.pi * v ** .8) ** .8 * (1 - .35 * q * q) if not back else -.012 * np.sin(np.pi * v)) + .003 * np.sin(u * 9) * (1 - v)
            P = to(st(x, q * w + .020 * v, z) * k); N = geo_normal(P); N = N if ((N * Z).sum(-1).mean() > 0) != bool(back) else -N; F = gridfaces(7, 8, False); tri = P.reshape(-1, 3)[F]; F = F if (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
            bow.add(P.reshape(-1, 3), N.reshape(-1, 3), RB('loop', v, 1 - u).reshape(-1, 2), head_only(P), st(.8 * ss(0, .2, v), 1. if not back else .7, 1., 1.).reshape(-1, 4), F)
    for j, (pts, w0) in enumerate(tails):
        ax = spline(pts, 15); T = nrm(np.gradient(ax, axis=0)); sd = nrm(np.cross(T, Z)); uu, vv = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 15)); qq = uu * 2 - 1; tw = (.5 * np.sin(vv * 6 + j))[..., None]; w = w0 * (.55 + .45 * vv); nn = np.cross(sd, T)
        P = ax[:, None] + (sd[:, None] * np.cos(tw) + nn[:, None] * np.sin(tw)) * (qq * w)[..., None] + T[:, None] * (-.018 * (1 - np.abs(qq)) * ss(.9, 1, vv))[..., None]; i0 = JN.index(chain_ + '_1')
        W = np.zeros((P.shape[0] * 4, NB)); f = vv.ravel(); W[:, 0] = ss(.25, 0, f); W[:, i0] = (1 - W[:, 0]) * ss(.7, .35, f); W[:, i0 + 1] = 1 - W[:, 0] - W[:, i0]; N = geo_normal(P); F = gridfaces(4, 15, False); tri = P.reshape(-1, 3)[F]; F = F if (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * N.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
        for fl in (1, -1): bow.add((P - N * .0008 * (fl < 0)).reshape(-1, 3), (N * fl).reshape(-1, 3), RB('tail', uu, vv).reshape(-1, 2), W, st(.6 * ss(0, .2, vv) * (fl > 0), .9 + 0 * vv, 1., 1.).reshape(-1, 4), F if fl > 0 else F[:, ::-1])
for s in (1, -1):
    Q = Pm['tails']['L' if s > 0 else 'R']; c, ax = ties[s]; out = nrm(np.array(Q['face']) * [s, 1, 1]); out = nrm(out - ax * (out @ ax)); k = Q['orn']; up = nrm(np.cross(out, ax)); up = up if up[2] > 0 else -up; ring_(c, ax, Q['tie_r'], .0065, UQ(7)); o = c + out * (Q['tie_r'] + .004) + np.array([s * Q['out'], 0, 0])
    nm = 'ribbon' + ('L' if s > 0 else 'R'); rt = np.array(Q['ribbon'], float) * [s, 1, 1]; chain(nm, [o, o + rt[1], o + rt[-1]]); sdw = nrm(np.cross(out, [0, 0, 1.])); lean = nrm(sdw * np.cos(D(Q['bow_tilt'])) + np.array([0, 0, 1.]) * np.sin(D(Q['bow_tilt']))); lean = lean - out * (lean @ out)
    ribbon(o, lean, np.cross(out, lean) * np.sign(np.cross(out, lean)[2]), out, Q['bow'], [(np.array([o + out * .006] + [o + r + out * .004 for r in rt]), .013 * Q['bow']), (np.array([o + out * .004] + [o + r * np.array([1.05, 1, .80]) + np.array([s * .004 * i_, .010, 0]) for i_, r in enumerate(rt, 1)]), .012 * Q['bow'])], 'hair_' + nm, '')
    fr = out; X_ = nrm(np.cross(fr, [0, 0, 1.])); Y_ = np.cross(X_, fr); Y_ = Y_ if Y_[2] > 0 else -Y_; oc = o + fr * .018 * Q['bow']
    for j, (a_, l_) in enumerate(Q['fan']): e = X_ * np.sin(D(a_)) * s + Y_ * np.cos(D(a_)); crystal(oc + e * .012 * k + fr * .002 * (j % 2), e, fr, .010 * k, l_ * k, .0085 * k, j)
    crystal(oc + fr * .006, fr, Y_, .004 * k, .009 * k, .0125 * k, 4, 1., 8)
# prism clips on the fringe, her left; small cut drops on the ears
for j, (th_, ph_, a_, l_, r_) in enumerate(Pm['clips']):
    d = dirv(D(th_), D(ph_)); n = envN(d); c = env(d, .0235); e = nrm(np.cross(n, [0, 0, 1.])); u_ = np.cross(e, n); u_ = u_ if u_[2] > 0 else -u_; crystal(c, e * np.sin(D(a_)) + u_ * np.cos(D(a_)), n, l_ * .55, l_, r_, j * 2 + 3, .5)
for s in (1, -1):
    L0 = np.array(Pm['ear']['lobe']) * [s, 1, 1]; ball(metal, L0 - [0, 0, .006], (.0008, .0008, .007), UQ(7), 4, 5); crystal(L0 - [0, 0, .018], [0, 0, -1.], [0, -1., 0], .006, .016, .0062, 3 if s > 0 else 4, .8, 6)
SPRINGS = [('tailL', dict(stiffness=.55, drag=.40, gravity=.12, radius=.030, limit=7, inward=.5, facing=[.3, 0, -1])), ('tailR', dict(stiffness=.65, drag=.42, gravity=.10, radius=.026, limit=7, inward=.5, facing=[-.3, 0, -1])), *[(x, dict(stiffness=.70, drag=.45, gravity=.10, radius=.014)) for x in ('sideL', 'sideR')],
           *[(x, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for x in ('fringeL', 'fringeC', 'fringeR')], *[(x, dict(stiffness=.45, drag=.35, gravity=.10, radius=.010)) for x in ('ribbonL', 'ribbonR')]]
exec(compile(open(HERE + '/hairwrite.py').read(), 'hairwrite.py', 'exec'))
