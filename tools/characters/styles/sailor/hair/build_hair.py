"""Hair of the navigator: a short layered bob with a side-swept fringe, flicked ends and a tapered nape, pressed flat under the cap.
Numbers in params.json, tools in hairkit.py."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
import caprim as K
# ---- colours of the strand painting: shade goes to deeper blue, tips only on the bob's own strips ------------------------
paint.BASE = np.array([.965, .985, 1.]); paint.SHADE = np.array([.70, .78, .93]); paint.DEEP = np.array([.55, .64, .86]); paint.LIGHT = np.array([1., 1., 1.]); _strip = paint.strip
def strip(img, mask, box, seed, kind):
    _strip(img, mask, box, seed, kind)
    if kind == 'fringe' and box in paint.FRINGE[6:]:
        x0, x1, y0, y1 = box; v = ((np.arange(y1 - y0) + .5) / (y1 - y0))[:, None]; t = np.broadcast_to(.85 * ss(1 - .055 / SSPAN, 1 - .004 / SSPAN, v), (y1 - y0, x1 - x0))
        mask[y0:y1, x0:x1] = t; img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] * (1 + (paint.TIPC - 1) * t[..., None]), 0, 1)
paint.strip = strip
# ---- wall of the bob --------------------------------------------------------------------------------------------------------------
WL = Pm['wall']; wS, wF, wB = (PC(WL['z'], WL[k]) for k in ('side', 'front', 'back'))
def wall(th, z, off=0.):
    th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float)); q, _ = envq(dirv(th, np.pi / 2)); zc = np.clip(z, WL['z'][0], WL['z'][-1]); b = ss(-.35, .35, -np.cos(th)); ky = wF(zc) * (1 - b) + wB(zc) * b; kx = wS(zc) * (1 - .20 * ss(.15, .9, -np.cos(th)) * ss(1.44, 1.365, zc))
    p = st(q[..., 0] * kx, C[1] + q[..., 1] * ky, z); n = nrm(st(q[..., 0], q[..., 1], 0 * z)); return p + n * np.asarray(off, float)[..., None]
# ---- springs: six short chains round the head --------------------------------------------------------------------------------------
AZ = [-165, -115, -62, 62, 115, 165]; NM = ['bobR3', 'bobR2', 'bobR1', 'bobL1', 'bobL2', 'bobL3']
for a, n_ in zip(AZ, NM): chain(n_, [wall(D(a), z, .004) for z in (1.465, 1.415, 1.365)])
fringe_chains()
def bobW(P, *_):
    z = P[..., 2]; L = along(z, [1.470, 1.415, 1.370]); a = np.rad2deg(np.arctan2(P[..., 0], -(P[..., 1] - C[1]))) % 360; kn = np.array([62, 115, 165, 195, 245, 298, 422.]); ix = [3, 4, 5, 0, 1, 2, 3]; a = np.where(a < 62, a + 360, a)
    i = np.clip(np.searchsorted(kn, a, side='right') - 1, 0, 5); f = (a - kn[i]) / (kn[i + 1] - kn[i]); f = f * f * (3 - 2 * f); W = np.zeros(z.shape + (NB,)); W[..., 0] = L[..., 0]
    for c_ in range(6):
        i0 = JN.index(f'hair_{NM[c_]}_1'); m = sum(np.where(i == k, 1 - f, 0) * (ix[k] == c_) + np.where(i == k, f, 0) * (ix[k + 1] == c_) for k in range(6))
        for l in (0, 1): W[..., i0 + l] = m * L[..., l + 1]
    return W.reshape(-1, NB)
# ---- 1. where hair leaves the cap: points on its rim by azimuth -----------------------------------------------------------------------
_b = np.linspace(-np.pi, np.pi, 145); HR = K.H0 + .010; _R = K.CC_ + K.AX * HR + (np.cos(_b)[:, None] * K.FX + np.sin(_b)[:, None] * K.LX) * (K.rim(_b, HR) - .0080)[:, None]
_A = np.arctan2(_R[:, 0], -(_R[:, 1] - C[1])); _o = np.argsort(_A); _A, _R = _A[_o], _R[_o]; _A = np.concatenate([_A - 2 * np.pi, _A, _A + 2 * np.pi]); _R = np.concatenate([_R] * 3)
def root(a): return np.stack([np.interp(a, _A, _R[:, k]) for k in range(3)], -1)
def swell(zr, z, start=.0187, span=.060):
    """0 flat under the band .. 1 on the full volume, in a quarter round"""
    q = np.clip((zr - start - z) / span, 0, 1); return np.sqrt(np.maximum(0, 1 - (1 - q) ** 2))
def tipform(f, body, soft=1.9, pw=.5):
    u = np.clip((f - body) / (1 - body), 0, 1); return np.maximum(0, 1 - u ** soft) ** pw
# ---- 2. fringe: round locks that leave the visor at her left, run sideways and fall in an arc toward her right; two turn to her left ------
FR = Pm['fringe']
def bang(a0, a1, zt, w, lift, strip, n=22, nf=8, thin=.20, lit=1., tilt=5., hook=0., under=False, body=.18):
    f = np.linspace(0, 1, 120); s = np.sign(a1 - a0); a = D(a0 + (a1 - a0) * (.45 * np.sin(f * np.pi / 2) + .55 * f ** FR['arc']) + hook * ss(.6, 1, f) ** 2); r0 = root(a); zr = r0[:, 2]; z = zr - (zr - zt) * f ** 1.25
    b = swell(zr, z, FR['start'], FR['span']); off = lift * ss(0, .45, f) - FR['tuck'] * ss(.72, 1, f); p = r0 * (1 - b)[:, None] + env(zdir(a, z), off) * b[:, None]; p[:, 2] = z
    p, f, Lt = resample(p, n, 1.2); wd = w * (.72 + .28 * ss(0, .35, f)) * tipform(f, body, 1.5, .72); th_ = np.minimum(.0015 + thin * wd, .0085) * (.3 + .7 * ss(0, .3, f)) * ss(1.0, .94, f) ** .5
    sweep(np.stack([p] * 3), wd, th_, paint.FRINGE[strip], 1 - (1 - f) * Lt / SSPAN, fringeW, nf=nf, closed=4 if not under else None, tilt=D(tilt) * -s * ss(.05, .4, f), own=.34, edge=.20, line=.42 * ss(.2, .6, f) * (1 - .5 * ss(.9, 1, f)), lit=lit, fringe=True, mirror=s > 0, tag='fringe', back_lit=.6)
for q in FR['under']: bang(*q, lift=-.0035, strip=3, n=12, nf=5, thin=.10, lit=.90, under=True)
for i, q in enumerate(FR['locks']): bang(*q[:5], i % 6, hook=q[5])
for i, q in enumerate(FR['stray']): bang(*q[:5], 4 + i, n=18, nf=4, hook=q[5], body=.15, tilt=0)
# ---- 3. the bob: groups of three. They leave the rim side by side, swell, close in round the cheek or the nape and turn out at the tip ------
DZ = {k: Pm['back'][{'mid': 'tip_z', 'short': 'short_tip_z', 'long': 'long_tip_z'}[k]] - Pm['back']['tip_z'] for k in LEN}
def guide(a, zt, off, out, side, f, k='mid', ph=0.):
    """from the rim down to height zt; f 0..1 along the lock; the long form gets a slow wave"""
    r0 = root(a); zr = r0[..., 2]; z = zr - (zr - zt) * f ** 1.3; b = swell(zr, z); h = wall(a, z, off); p = r0 * (1 - b)[..., None] + h * b[..., None]; p[..., 2] = z
    rd = nrm(st(h[..., 0], h[..., 1] - C[1], 0 * z)); tg = st(-rd[..., 1], rd[..., 0], 0 * z); g = ss(.66, 1.02, f) ** 1.6; am = {'mid': .0025, 'short': .0015, 'long': .0075}[k] * ss(.25, .7, f); t = 2 * np.pi * (f * (1.25 if k == 'long' else .9)) + ph
    return p + rd * (out * g * (1.15 if k == 'short' else 1.) + am * .6 * (1 + np.sin(t * 1.0 - ph + .8)))[..., None] + tg * (side * g + am * np.sin(t))[..., None]
def clump(th, tip, w, strip, off=0., out=0., side=0., tilt=0., tag='top', lenk=1., lit=1., n=20, nf=6, ph=0., body=.40, thick=.20, spread=0., cheek=0.):
    """spread: degrees the lock leans away from its group between rim and tip"""
    Ps = []
    for k in LEN: f = np.linspace(0, 1, 110); Ps.append(resample(guide(D(th + spread * ss(.35, .95, f) - cheek * ss(.15, .68, f) * (1 - .9 * ss(.74, 1, f))), tip + lenk * DZ[k], off * ss(0, .3, f), out, side, f, k, ph), n, 1.15))
    p = np.stack([q[0] for q in Ps]); f, Lt = Ps[0][1], Ps[0][2]; wd = w * (.86 + .14 * ss(0, .35, f)) * tipform(f, body, 2.0, .62); th_ = np.minimum(.002 + thick * wd, .011) * (.25 + .75 * ss(0, .35, f)) * ss(1.0, .94, f) ** .5
    sweep(p, wd, th_, paint.FRINGE[strip], 1 - (1 - f) * Lt / SSPAN, bobW, nf=nf, closed=int(n * (.4 if tag == 'under' else .15)), tilt=D(tilt) * ss(0, .3, f), line=.45 * ss(.12, .35, f) * (1 - .4 * ss(.85, 1, f)), lit=lit, own=.34, edge=.20, mirror=th < 0, tag=tag, back_lit=.75)
for i, g_ in enumerate(Pm['groups']):
    th, tip, w, out, tag = g_['th'], g_['tip'], g_['w'], g_['out'], g_.get('tag', 'top'); s = 1 if th > 0 else -1; lk = g_.get('lenk', 1.); k_ = i * 1.3; ck = s * g_.get('cheek', 0.)
    dg = np.rad2deg(w * .40 / .118)                                                                                     # half a lock's width as an angle
    clump(th - s * dg, tip + g_.get('d1', .010), w * .70, 6 + (i * 3) % 6, off=-.0066, cheek=ck, out=out * .66, side=s * g_.get('side', .002) * .8, tag=tag, lenk=lk, ph=k_ + .5, spread=s * dg * .16, lit=.96, nf=5)
    clump(th + s * dg, tip + g_.get('d2', .015), w * .70, 6 + (i * 3 + 1) % 6, off=-.0012, cheek=ck, out=out * .72, side=s * g_.get('side', .002) * .9, tag=tag, lenk=lk, ph=k_ - .5, spread=-s * dg * .16, lit=.98, nf=5)
    clump(th, tip, w, 6 + (i * 3 + 2) % 6, off=.0052, cheek=ck, out=out, side=s * g_.get('side', .002), tag=tag, lenk=lk, ph=k_, nf=8)
for i, (th, tip, w, out) in enumerate(Pm['underlayer']): clump(th, tip, w, 6 + i % 6, off=-.0060, out=out, side=0., tag='under', lit=.86, n=13, nf=4, ph=i)
# ---- 4. one closed sheet under the clumps, so that no gap opens; its lower edge tapers into the nape -------------------------------------------
def sheet():
    nu, nv = 41, 12; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv)); a = np.pi + u * D(122); x0, x1, y0, y1 = paint.INNER; Ps = []; bk = np.cos(u * np.pi / 2) ** 2
    for k in LEN: zt = 1.402 - .022 * bk + DZ[k] * .5 + .006 * np.sin(u * 22); Ps.append(guide(a, zt, -.0085, -.002, 0., v))
    P = np.stack(Ps); T = st((x0 + 4 + (u * .5 + .5) * (x1 - x0 - 8)) / TS, 1 - (y0 + 4 + v * (y1 - y0 - 8)) / TS); N = proxyN(P[0]); W = bobW(P[0]); Cc = st(0 * v, .80 - .18 * v, 0 * v, 1 + 0 * v)
    for flip in (True, False): hair.add(P.reshape(3, -1, 3), (N if flip else -N).reshape(-1, 3), T.reshape(-1, 2), W, Cc.reshape(-1, 4), gridfaces(nu, nv, flip), 'liner')
sheet()
# ---- what the cap hides is not built ------------------------------------------------------------------------------------------------------
_P = np.concatenate(hair.P, 1)[0]; hid = K.height(_P) > K.H0 + .010; n0 = sum(map(len, hair.F)); tg = []; i = 0
for j, F_ in enumerate(hair.F): F_ = np.asarray(F_); k = ~hid[F_].all(1); tg += [t for t, q in zip(hair.tag[i:i + len(F_)], k) if q]; i += len(F_); hair.F[j] = F_[k]
hair.tag = tg; print('under the cap', n0 - len(tg), 'triangles left out')
SPRINGS = [(n_, dict(stiffness=1.0, drag=.5, gravity=.06, radius=.012, colliders=['head', 'neck'], group='ribbon', frequency=1.9, damping=.34, limit=7 if n_[-1] != '1' else 5, inward=1.5, breeze=.02)) for n_ in NM] + [(n_, dict(stiffness=1.6, drag=.55, gravity=.04, radius=.008)) for n_ in ('fringeL', 'fringeC', 'fringeR')]
exec(compile(open(HERE + '/hairwrite.py').read(), 'hairwrite.py', 'exec'))
