"""Outfit of the idol: cropped white jacket with a cut-glass shawl collar and wide cuffs, sash with a hip bow, two rings of petals over a knee-length underskirt, laced boots."""
import os
H = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(H + '/kit.py').read(), 'kit.py', 'exec'))
import parts as Q
from scipy.interpolate import PchipInterpolator as PC
ROSE = dict(loop=P.R['rloop'], tail=P.R['rtail'], knot=P.R['rknot']); fx, fz, FR = np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([0, -1., 0]); bw0 = bodyw(0)
# ---- high-necked blouse, bodice
nb = 40; pb = np.arange(nb) / nb * 2 * PI; p1 = np.append(pb, 2 * PI); half = np.where(np.arange(nb + 1) <= nb // 2, p1, 2 * PI - p1) / PI
ev = np.array([-.10, .20, .52, 1.00, 1.27]); P_, E_ = np.meshgrid(pb, ev); GB = sh(P_, E_, .0035); rc = nk(Z(1.299)) + .0044; GB[-1] = np.stack([rc * np.sin(pb), .012 - (rc + .001) * np.cos(pb), 0 * pb + Z(1.3035)], -1)          # the top row meets the collar
add('bodice', GB, np.stack([reg(P.R['blouse'], half, 1 - (e - ev[0]) / (ev[-1] - ev[0])) for e in ev]), TRIM, None, bodyw(.55), True)
def bodyr(p, z): return taut(p, z) + .0080 - .55 * cinch(p, z)
zt, zb = Z(1.172) + 0 * pb, Q.waistz(pb) - .012; tv = np.linspace(0, 1, 8); ZZ = zt * (1 - tv[:, None]) + zb * tv[:, None]; add('bodice', pol(pb[None], ZZ, bodyr(pb[None], ZZ)), np.stack([reg(P.M['bodice'], half, t) for t in tv]), MAIN, None, bw0, True)
# collar and a violet neck ribbon with a cut stone
nc = 24; pc = np.arange(nc) / nc * 2 * PI; ring = lambda r, d, z, y: np.stack([r * np.sin(pc), y - d * np.cos(pc), np.full(nc, z) - .004 * np.cos(pc)], -1); G = []
for z_, y_, n0 in ((Z(1.337), .0105, .0352), (Z(1.327), .0110, max(.0350, nk(Z(1.327)) - .001)), (Z(1.313), .0118, max(.036, nk(Z(1.3115)))), (Z(1.2975), .012, nk(Z(1.299)) + .0026)): G.append(ring(n0 + .004, n0 + .0052, z_, y_))
add('collar', np.array(G), np.stack([reg(P.R['collar'], np.linspace(0, 1, nc + 1), v) for v in (0, .3, .7, 1)]), TRIM, None, bw0, True)
Cn = ring(max(.0362, nk(Z(1.3155))) + .0032, max(.0372, nk(Z(1.3155))) + .0042, Z(1.3155), .0115); band('necktie', Cn, unit((Cn - [0, .012, 0]) * [1, 1, 0]), np.tile([0, 0, 1.], (nc, 1)), .0115, .0022, 'rribbon', wf=bw0)
def stone(name, c, X, Y, Zo, r, d, hue, wf, m=8, ky=1.):
    """cut stone: a table and two rows of facets, each facet one swatch of the metal picture"""
    X, Y, Zo = map(unit, (X, Y, Zo)); a_ = np.arange(m) / m * 2 * PI; rg = lambda q, h: c + np.outer(np.cos(a_) * r * q, X) + np.outer(np.sin(a_) * r * q * ky, Y) + Zo * h; A, B = rg(.55, d), rg(1., d * .25); T = c + Zo * d * 1.05; lo = rg(.92, -d * .3)
    for i in range(m):
        j = (i + 1) % m
        for q, t in enumerate(([T, A[i], A[j]], [A[i], B[i], B[j]], [A[i], B[j], A[j]], [B[i], lo[i], lo[j]], [B[i], lo[j], B[j]])):
            n_ = np.cross(t[1] - t[0], t[2] - t[0]); ok = n_ @ (Zo if q < 1 else t[0] + t[1] + t[2] - 3 * c + Zo * .001) > 0; t = t if ok else [t[0], t[2], t[1]]; n_ = unit(n_ if ok else -n_); rawadd(name, t, [(0, 1, 2)], [[Q.metal_uv((hue + i + 2 * (q > 0)) % 6, float(np.clip(.5 - .45 * (n_ @ unit(np.array([-.5, -.4, .75]))), .04, .96)))] * 3], METAL, wf)
pc_ = sh(np.array([0.]), np.array([.78]), .016)[0]; zn = unit([0, -1, .45]); yy = unit(np.cross(zn, fx)); yy = yy if yy[2] > 0 else -yy
bow('chestbow', pc_, fx, yy, zn, .050, True, bw0, nu=7, nv=5, knot=False, spread=.30, tl=.95, nt=4, pal=ROSE); stone('brooch', pc_ + zn * .010, fx, yy, zn, .0125, .0075, 4, bw0)
for i, z_ in enumerate((1.125, 1.085, 1.045)): r_ = float(bodyr(np.array([0.]), np.array([Z(z_)]))[0]); stone('brooch', np.array([0, CY - r_ - .0005, float(Z(z_))]), fx, fz, unit([0, -1, .05]), .0088, .0052, i * 2 + 1, bw0, 6)
# ---- cropped jacket. Surface coordinates: p around the body, s height: above 0 the elevation seen from the chest, below 0 straight down the ribs
Z0 = CC[2]; HJ = .112
def js(p, s, o=0.):
    p, s = np.broadcast_arrays(np.asarray(p, float), np.asarray(s, float)); up = sh(p, np.maximum(s, 0), .0125 + o); z = Z0 + np.minimum(s, 0) * HJ; lo = pol(p, z, np.maximum(taut(p, z), taut(p, z + .02) - .004) + .0150 + .010 * np.clip(-s, 0, 1) ** 2 + o); k = ss(.12, -.12, s)[..., None]; return up * (1 - k) + lo * k
pf = PC([-1.1, -.7, -.3, .15, .55, .85, 1.06], [.98, .72, .52, .40, .34, .33, .42]); hem = lambda p: -1. + .10 * np.cos(p) - .16 * np.exp(-((wrapabs(p) - PI) / .5) ** 2)
ncj, tj = 41, np.linspace(0, 1, 10); cj = np.linspace(0, 1, ncj); cj = cj + .035 * np.sin(4 * PI * cj) * -1
def jgrid(o=0.):
    rows = []
    for t in tj:
        s_ = 1.06 * (1 - t) + hem(PI) * t; p = pf(s_) + cj * (2 * PI - 2 * pf(s_)); s2 = 1.06 * (1 - t) + hem(p) * t; rows.append(js(p, s2, o))
    return np.array(rows)
JG = jgrid(); nj = gnorm(JG); nj = nj if (nj * (JG - [0, CY, Z0])).sum() > 0 else -nj; add('jacket', JG, np.stack([reg(P.R['jacket'], cj, t) for t in tj]), TRIM, nj, bodyw(.30), line=.9)
def edging(name, C_, out, up, w, t, key='goldband'): band(name, C_, out, up, w, t, key, wf=bodyw(.30), wrap=False)
C_ = JG[-1]; edging('jackettrim', C_ + nj[-1] * .0004, nj[-1], np.tile([0, 0, 1.], (ncj, 1)), .0085, .0024)
for j in (0, -1): C_ = JG[3:, j]; edging('jackettrim', C_ + nj[3:, j] * .0004, nj[3:, j], unit(np.cross(nj[3:, j], unit(np.gradient(C_, axis=0)))), .0085, .0024)
# shawl collar: inner edge on the jacket's edge, outer edge laid over shoulders and back; it ends in two points on the chest
kq = np.array([0, .16, .34, .46, .58, .74, 1.]); bp, bs = PC(kq, [pf(-.45), pf(-.10), pf(.45), pf(.85), .80, 1.7, PI]), PC(kq, [-.45, -.10, .45, .85, 1.03, 1.06, 1.06]); op, os_ = PC(kq, [pf(-.45) + .04, .74, 1.10, 1.28, 1.52, 2.1, PI]), PC(kq, [-.40, .02, .38, .52, .66, .76, .78])
qs = np.concatenate([np.linspace(0, .34, 9), np.linspace(.34, 1, 19)[1:]]); kk = np.array([0, .12, .4, .72, .94, 1.]); cutg = lambda q: .085 * (1 - 2 * np.abs((np.clip((q - .34) / .66, 0, 1) * 4.5) % 1 - .5)) * ss(.56, .70, q)      # the shawl ends in cut corners like a crystal
for sg in (1, -1):
    G = np.array([js(sg * (bp(qs) * (1 - k) + op(qs) * k), bs(qs) * (1 - k) + (os_(qs) - cutg(qs)) * k, .0036 + .0060 * np.sin(PI * min(1, k * .62)) + .0110 * k - .003 * (k > .99)) for k in kk]); g_ = gnorm(G); g_ = g_ if (g_ * (G - [0, CY, Z0])).sum() > 0 else -g_; add('lapel', G, np.stack([reg(P.R['lapel'], k, qs) for k in kk]), TRIM, g_, bodyw(.30), line=.9)
    c = js(np.array([sg * .60]), np.array([-.50]), .003)[0]; n_ = unit([sg * math.sin(.6), -math.cos(.6), .05]); star3(c, unit(np.cross(n_, fz)), fz, n_, .0085, .004, bodyw(.3))
# ---- sleeves, cuffs, inner frill
SLEEVE_CHAINS = {}; caps = []
for s, nm in ((1, 'left'), (-1, 'right')):
    A = arm_frame(nm); LT = A.L1 + .70 * A.L2; tt = np.concatenate([[-.030, -.012, .010, .035, .070, .115, .165, .210], A.L1 + np.array([-.040, -.018, 0, .018, .040]), np.linspace(A.L1 + .068, LT, 4)]); nu = 18; th = np.arange(nu) / nu * 2 * PI; G, NN = [], []
    for t in tt:
        k = float(ss(A.L1 - .03, A.L1 + .03, t)); c = A.J0 + A.ax * min(t, A.L1) + A.ax2 * max(t - A.L1, 0); ax = unit(A.ax * (1 - k) + A.ax2 * k); o_, f_ = unit(A.ou * (1 - k) + A.ou2 * k), unit(A.fw * (1 - k) + A.f2 * k); r0 = np.mean([A.armr(c, ax, q) for q in th[::3]]) if t > .05 else .0335
        ease = np.interp(t, [-.03, .0, .03, .08, .16, A.L1, LT], [.0070, .0150, .0190, .0165, .0100, .0078, .0095]); r = r0 + ease + .0016 * np.sin(5 * th + t * 60) * ss(.1, .2, t) * np.exp(-((t - A.L1) / .05) ** 2); n_ = np.outer(np.cos(th), o_) + np.outer(np.sin(th), f_); G.append(c + n_ * np.reshape(r, (-1, 1)) + o_ * .006 * math.exp(-((t - .03) / .04) ** 2)); NN.append(n_)
    G, NN = np.array(G), np.array(NN); g_ = gnorm(G, True); g_ = g_ if (g_ * NN).sum() > 0 else -g_; uu = (np.append(th, 2 * PI) / (2 * PI) + .5) % 1; uu = np.append(th, 2 * PI) / (2 * PI); wa = bodyw(1.)
    arm_ = A.armw(0); add('sleeve', G, np.stack([reg(P.R['sleeve'], uu, (t - tt[0]) / (tt[-1] - tt[0])) for t in tt]), TRIM, g_, (lambda v, i, j, a_=arm_, q=wa, L=A.L1, J=A.J0, x=A.ax: a_(v) if (v - J) @ x < L - .06 else q(v)), True)
    n2 = lambda p, A=A: np.outer(np.cos(p), A.ou2) + np.outer(np.sin(p), A.f2); c0 = A.J1 + A.ax2 * (.60 * A.L2); r0 = np.mean([A.armr(c0, A.ax2, q) for q in th[::3]]) + .0125; LC = .36 * A.L2; tc = np.array([0, .04, .22, .48, .76, 1., 1.0]); up_ = np.clip(-np.cos(th), 0, 1); nu2 = 22; th2 = np.arange(nu2) / nu2 * 2 * PI; G = []
    for i, t in enumerate(tc): fl = .001 + .030 * t ** 1.5; G.append(c0 + A.ax2 * (LC * t + (.010 * np.cos(th2) * t)[:, None] * 1.) + n2(th2) * (r0 + fl + .0022 * np.cos(11 * th2) * t - (.003 if i == 6 else 0) - (.004 if i == 0 else 0))[:, None])
    G = np.array(G); nn = np.stack([unit(n2(th2) - A.ax2 * (-.1 + .45 * t)) for t in tc]); nn[-1] = A.ax2
    kn = [f'sleeve_{nm}_outer', f'sleeve_{nm}_inner']
    def cw(v, i=0, j=0, A=A, c0=c0, LC=LC, kn=kn, nm=nm): t = float(np.clip((v - c0) @ A.ax2 / LC, 0, 1)); q = v - c0; x = float(q @ A.ou2); a_ = .5 + .5 * np.clip(x / .035, -1, 1); k = .6 * float(ss(.15, 1, t)); return norm({nm + 'LowerArm': 1 - k, kn[0]: k * a_, kn[1]: k * (1 - a_)})
    add('cuff', G, np.stack([reg(P.R['cuff'], np.linspace(0, 1, nu2 + 1), v) for v in (0, .04, .22, .48, .76, .97, 1.)]), TRIM, nn, cw, True, line=.9)
    frill('wristfrill', 'frill', lambda p, A=A: A.J1 + A.ax2 * (.80 * A.L2) + n2(p) * .0255, A.ax2, n2, .040, .0130, .0042, 3, 3, lambda v, t, p: cw(v), 1)
    for k_, d in zip(kn, (1, -1)): SLEEVE_CHAINS[k_] = ([c0 + A.ou2 * d * r0, c0 + A.ax2 * LC + A.ou2 * d * (r0 + .03)], nm + 'LowerArm')
    caps += [dict(a=(A.J0 - A.ax * .05).round(4).tolist(), b=A.J1.round(4).tolist(), radius=.05), dict(a=A.J1.round(4).tolist(), b=(A.J1 + A.ax2 * .62 * A.L2).round(4).tolist(), radius=.05)]
# ---- sash
SW = .024; zs = np.array([1., .80, .25, -.3, -.85, -1.]); C0 = Q.waistz(pb); G = np.stack([pol(pb, C0 + q * SW, np.maximum(bodyr(pb, C0 + q * SW), bodyr(pb, C0)) + (.0052 if abs(q) < .99 else .001) + .0016 * (i % 2)) for i, q in enumerate(zs)]); add('sash', G, np.stack([reg(P.R['sash'], np.abs((p1 / PI * 2) % 2 - 1), v) for v in np.linspace(0, 1, 6)]), TRIM, None, bw0, True)
# ---- underskirt and petals
WT = lambda p: Q.waistz(p) - .016
def base_r(p, z):
    """the skirt without petals: close at the hip, then an even flare"""
    p = np.asarray(p, float); d = np.maximum(WT(p) - z, 0); return torso(p, 0 * d + WZ - .004) + .006 + (.088 * (1 - np.exp(-d / .085)) + .170 * d) * (1 - .08 * np.cos(p) ** 2) + .004 * np.sin(2 * p + .6) * ss(.1, .4, d)
prof = base_r; hem_ = lambda p: Z(.462 - .012 * np.cos(p - 2.2)); skw = skirtw()
def under(p, t, flat): z = WT(p) * (1 - t) + hem_(p) * t; rel = .72 if flat else P.G['under'](p, t)[0]; return pol(p, z - (0 if flat else .012 * (rel - .72) * t ** 3), base_r(p, z) - .004 + .024 * ss(0, .7, t) * (rel - .72) + .012 * t ** 3)
gathered('under', 'under', P.G['under'].cols(4), np.linspace(0, 1, 7) ** .9, under, skw, .55, .25)
INNER = []
def petal(name, deg, hw, ztip, key, mat_, off, flick, turn, R_, nu=9, nv=12, rim=None, top=0.):
    """one petal: leaves the sash, lies over the skirt, lifts along its edges and flicks outwards at the tip; rim = width of a light border laid on its edge"""
    pc, hw = math.radians(deg), math.radians(hw); zt = float(Z(ztip)); zw = WT(pc) - .006 + 4 * top
    def surf(u, v, o=0.):
        s_ = np.maximum(Q.petal(v), .012); p = pc + u * s_ * hw + math.radians(turn) * v ** 2; z = zw + (zt - zw) * v + .012 * (u * s_) ** 2 * (1 - v)
        r = base_r(p, z) + off * ss(-.02, .22, v) + .016 * ss(0, .25, v) * (1 - .9 * (u * s_) ** 2) + top + (.0026 + .014 * ss(0, .35, v)) * (.5 + .5 * u) + flick * ss(.55, 1.05, v) ** 1.6 - .0035 * np.exp(-(u / .10) ** 2) * ss(.1, .5, v) + o; return pol(p, z + flick * .55 * ss(.72, 1, v) ** 2, r), p
    def normals(G, p): g_ = gnorm(G); rad = unit(np.stack([np.sin(p), -np.cos(p), 0 * p + .15], -1)); g_ = g_ if (g_ * rad).sum() > 0 else -g_; return unit(g_ * .75 + rad * .25)
    u, v = np.meshgrid(np.linspace(-1, 1, nu), 1 - (1 - np.linspace(0, 1, nv)) ** 1.9) if not rim else np.meshgrid(np.linspace(-1, 1, nu), .986 * (1 - (1 - np.linspace(0, 1, nv)) ** 1.9)); G, p = surf(u, v); edge = np.maximum(np.abs(u) ** 6, v ** 12); add(name, G, reg(R_[key], .5 + .5 * u * np.maximum(Q.petal(v), .012), v), mat_, normals(G, p), skw, line=(.25 + .75 * edge) * (.3 if rim else 1))
    i0 = 3; pi_ = p[i0:]; Gi = G[i0:] - gnorm(G)[i0:] * np.sign((gnorm(G) * np.stack([np.sin(p), -np.cos(p), 0 * p], -1)).sum()) * .0016; gi = unit(np.stack([-.45 * np.sin(pi_), .45 * np.cos(pi_) - .55, 0 * pi_ + .60], -1)); x0, y0, x1, y1 = R_[key]; n0 = len(V); add(name + '_in', Gi[:, ::-1], np.stack([np.stack([0 * u[0] + (x0 + x1) / 2 + u[0] * 20, 0 * u[0] + y0 + (y1 - y0) * (.10 + .10 * q)], -1) for q in v[i0:]]), mat_, gi, skw, line=0.); INNER.append((n0, len(V)))
    if rim:
        q = (1 - (1 - np.linspace(0, 1, nv)) ** 1.9)[1:]; nq = len(q); ve = np.concatenate([q, q[-2::-1]]); ue = np.concatenate([-np.ones(nq), np.ones(nq - 1)]); rows, pp = [], []
        fd = np.where(ue > 0, ss(.12, .48, ve), ss(.34, .62, ve))
        for w_, o in ((0, -.0006), (0, .0020), (.85, .0022), (1, .0004)): du = rim * w_ * fd / (hw * .24 * np.maximum(Q.petal(ve), .14)); dv = rim * 1.3 * w_ / (zw - zt) * ss(.72, .98, ve); g_, p_ = surf(ue * (1 - np.minimum(du, .95)), ve - dv, o); rows.append(g_); pp.append(p_)
        G = np.array(rows); x0, y0, x1, y1 = P.R['rim']; add('rim', G, np.stack([np.stack([x0 + 4 + np.linspace(0, 1, 2 * nq - 1) * (x1 - x0 - 8), 0 * ve + y0 + 2 + k * (y1 - y0 - 4)], -1) for k in (.02, .08, .92, .98)]), TRIM, normals(G, np.array(pp)), skw, line=.8)
for i, (a_, hw, zt, hue) in enumerate(Q.LOW): petal('petal_low', a_, hw, zt, f'petal{hue}', TRIM, .010, .016 + .005 * (i % 3), 2 if i % 2 else -2, P.R)
for i, (a_, hw, zt, k) in enumerate(Q.TOP): petal('petal_top', a_, hw, zt, f'mpetal{k}', MAIN, .026, .016 + .004 * ((i + 1) % 3), -2 if i % 2 else 2, P.M, rim=.0085, top=.004)
# hip bow on her right, two streamers of spectrum ribbon
ph = math.radians(-44); zc = float(WT(ph)) + .010; rb = float(bodyr(np.array([ph]), np.array([zc]))[0]); nb_ = np.array([math.sin(ph), -math.cos(ph), .10]); cb = np.array([0, CY, zc]) + nb_ * (rb + .016); X_ = unit(np.cross(fz, nb_))
def streamer(p0, p1_, z1, w, off, n=12, seed=0):
    t = np.linspace(0, 1, n); z = zc - .010 + (z1 - zc) * t; p = p0 + (p1_ - p0) * t ** .8 + .035 * np.sin(t * 7 + seed) * t; rows = []
    for q in (-1, 0, 1): r = base_r(p, z) + off + .030 * ss(0, .25, t) + .010 * np.sin(t * 9 + seed + q * .6) * t; rows.append(pol(p + q * w * (.45 + .55 * t) / np.maximum(r, .05), z + (.016 * (abs(q) < .5) if 1 else 0) * (t > .99), r + .004 * (q == 0)))
    G = np.array(rows).transpose(1, 0, 2); g_ = gnorm(G); g_ = g_ if (g_ * (G - [0, CY, 0]) * [1, 1, 0]).sum() > 0 else -g_; R_ = P.R['stream']; add('stream', G, np.stack([reg(R_, seed * .37 % .5 + .5 * t_, np.array([0, .5, 1.])) for t_ in t]), TRIM, g_, skw, line=.8)
streamer(ph - .05, ph - .30, float(Z(.40)), .020, .048, seed=1); streamer(ph + .05, ph + .12, float(Z(.53)), .018, .052, seed=2)
bow('hipbow', cb, X_, unit([0, 0, 1.] - nb_ * .1), unit(nb_), .088, False, bw0, nu=8, nv=6, pal=ROSE, droop=.18); stone('brooch', cb + unit(nb_) * .020, X_, fz, unit(nb_), .0165, .0095, 0, bw0)
# ---- boots: shared shoe, a laced shaft, a cut-glass cuff
import runpy; leg_at = runpy.run_path(P.BODY + '/design.py')['leg_at']
for s, nm in ((1, 'left'), (-1, 'right')):
    ka = 1.; exec(SHOE); nu = 20; th = np.arange(nu) / nu * 2 * PI; zz = np.array([.052, .066, .082, .100, .125, .155, .190, .222]); G = []
    for z in zz:
        r, x, y = [float(q) for q in leg_at(max(z, .100))]; k = float(ss(.115, .055, z)); rf, rb_ = r + .0075 + .036 * k, r + .0085 + .010 * k; G.append(np.stack([s * x + (r + .0075 + .006 * k) * np.sin(th), y - np.where(np.cos(th) > 0, rf, rb_) * np.cos(th), 0 * th + z - .014 * k * np.cos(th)], -1))
    G = np.array(G); fw_ = bodyw(1.); uu = (np.append(th, 2 * PI) / (2 * PI) + .5); add('shaft', G, np.stack([reg(P.M['shaft'], np.linspace(0, 1, nu + 1), 1 - (z - zz[0]) / (zz[-1] - zz[0])) for z in zz]), MAIN, None, fw_, True) if False else None
    roll_ = nu // 2; G2 = np.roll(G, roll_, 1); g_ = gnorm(G2, True); ctr = G2.mean(1, keepdims=True); g_ = g_ if (g_ * (G2 - ctr)).sum() > 0 else -g_; add('shaft', G2, np.stack([reg(P.M['shaft'], np.linspace(0, 1, nu + 1), 1 - (z - zz[0]) / (zz[-1] - zz[0])) for z in zz]), MAIN, g_, fw_, True)
    r, x, y = [float(q) for q in leg_at(.222)]; G = np.stack([np.stack([s * x + (r + q) * np.sin(th), y - (r + q) * np.cos(th), 0 * th + z + .006 * np.cos(th) * (z < .21)], -1) for q, z in ((.0060, .222), (.0090, .227), (.0110, .221), (.0118, .205), (.0125, .186), (.0100, .186))]); g_ = unit(G - G.mean(1, keepdims=True)); g_[1] = unit(g_[1] + fz); add('bootcuff', G, np.stack([reg(P.R['cuff'], np.linspace(0, 1, nu + 1), v) for v in (0, .03, .15, .55, .96, 1.)]), TRIM, g_, fw_, True)
# ---- hand-off
SKIRT_R = lambda p, z: float(base_r(np.array([p]), np.array([z]))[0]); CHAIN_Z = tuple(map(float, (Z(.945), Z(.74), Z(.50))))
COVER = dict(capsules=caps, boxes=[dict(min=[-.125, -.2, round(WZ - .02, 4)], max=[.125, .2, round(float(Z(1.296)), 4)]), dict(min=[-.2, -.2, .085], max=[.2, .2, .205])]); COLOURS = dict(gown_main='#ff7fb2')
rim = lambda z: [round(max(float(np.linalg.norm(v[:2] - [0, CY])) for v in map(np.asarray, V) if abs(v[2] - z) < .03 and abs(abs(math.degrees(math.atan2(v[0], -(v[1] - CY)))) - a_) < 9 and 1e-3 < np.linalg.norm(v[:2]) < .5), 3) for a_ in (40, 60, 80, 95)]; print('SKIRT radii', {z: rim(z) for z in (.60, .65, .70, .75, .80, .85)})
ST['TOTAL'] = sum(ST.values()); exec(open(H + '/finish.py').read())
