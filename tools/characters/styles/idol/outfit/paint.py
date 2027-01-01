"""Pictures of the idol outfit: petals and facings cut into facets like a prism, white jacket, sash, boots. Writes tex/*.png"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/design']
exec(compile(open(H + '/paintkit.py').read(), 'paintkit.py', 'exec'))
import parts as Q
from scipy.spatial import Delaunay
from scipy.ndimage import distance_transform_edt as EDT, map_coordinates
DK, VI = '#4b3a9c', '#6a55c4'
mix = lambda a, b, t: a * (1 - t) + b * t
def facets(w, h, n, seed, stretch=1.):
    """cut-glass pattern: triangles over jittered points. Returns per pixel tone -1..1, a hue shift -1..1 and a thin bright edge 0..1"""
    g = np.random.default_rng(seed); nx = max(2, int(round(n))); ny = max(2, int(round(n * h / w / stretch))); gx, gy = np.meshgrid(np.arange(-1, nx + 2), np.arange(-1, ny + 2)); pts = np.stack([(gx + .5 * (gy % 2)) / nx * w, gy / ny * h], -1).reshape(-1, 2) + g.uniform(-.26, .26, (gx.size, 2)) * [w / nx, h / ny]
    D_ = Delaunay(pts); X, Y_ = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); i = D_.find_simplex(np.stack([X, Y_], -1).reshape(-1, 2)); tone = g.uniform(-1, 1, len(D_.simplices) + 1)[i].reshape(h, w); hue = g.uniform(-1, 1, len(D_.simplices) + 1)[i].reshape(h, w); i = i.reshape(h, w)
    e = np.zeros((h, w), bool); e[:, 1:] |= i[:, 1:] != i[:, :-1]; e[1:] |= i[1:] != i[:-1]; return GF(tone, .7), GF(hue, .7), np.clip(GF(e.astype(float), .9) * 1.7, 0, 1)
def put(name, r, im, pad=5): CAN.setdefault(name, []).append(((r[0] - pad, r[1] - pad), np.clip(np.pad(im, ((pad, pad), (pad, pad), (0, 0)), mode='edge'), 0, 1)))
def petal(name, r, light, full, hi, lo, seed, trim, nx=4.2, strength=1., pale=.27):
    """u across, v from the waist to the tip; the outline of the petal is the one of the mesh, so the border follows the edge"""
    w, h = r[2] - r[0], r[3] - r[1]; u, v = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h); s = Q.petal(v); inside = np.abs(u) < s - .004; inside[-3:] = False; d = EDT(np.pad(inside, ((0, 1), (1, 1))))[:-1, 1:-1]; L_, F_, H_, O_ = (hx(c) for c in (light, full, hi, lo))
    k = ss(.02, .80, v)[..., None]; im = mix(L_, F_, k * .85) if name == 'gown_trim' else mix(F_, L_, k)
    t, q, e = facets(w, h, nx, seed, 1.25); a = (ss(.30, .75, v) * strength)[..., None]; im = mix(im, np.where(t[..., None] > 0, H_, O_), np.abs(t)[..., None] * pale * a); im = mix(im, H_, e[..., None] * .36 * a)
    if name == 'gown_trim':                                                      # some facets borrow the neighbouring hue, as a prism does
        im = mix(im, hx(Q.PRISM[5 if seed != 5 else 4][1]), (np.clip(q - .45, 0, 1) * 1.1)[..., None] * a * .45); im = mix(im, hx(Q.PRISM[0 if seed != 0 else 1][1]), (np.clip(-q - .45, 0, 1) * 1.1)[..., None] * a * .40)
    for c, wd, o in ((-.42, .13, .55), (.34, .16, .5), (-.05, .05, .35)): x = u / np.maximum(s, .05); m = np.exp(-((x - c) / wd) ** 2) * (1 - ss(.35, .95, v)) * ss(-.05, .08, v); im = mix(im, O_, GF(m, 2)[..., None] * o)       # soft gathers from the waist
    im = mix(im, H_, (np.exp(-((u / np.maximum(s, .05) + .18) / .10) ** 2) * ss(.1, .3, v) * (1 - ss(.5, .8, v)) * .6)[..., None])
    b = h / 520; fade = ss(.16, .48, v); f = lambda a_, b_: (fade * ss(a_ - 1, a_ + 1, d) * (1 - ss(b_ - 1, b_ + 1, d)))[..., None]
    im = mix(im, hx(trim[1]), f(15 * b, 19 * b)); im = mix(im, hx(trim[0]), (fade * (1 - ss(11 * b - 1, 11 * b + 1, d)))[..., None]); put(name, r, im)
def spectrum(x, k=1):
    """x 0..1 -> prism colours in order, k 0 light .. 1 full"""
    C = np.array([mix(hx(a), hx(b), k) for a, b in (Q.PRISM[i] for i in Q.SPEC)]); q = np.clip(x, 0, 1) * 5; i = np.minimum(q.astype(int), 4); f = (q - i)[..., None]; return mix(C[i], C[i + 1], f)
def prism(name, r, seed, n, along='x', k=.55, rep=1.):
    w, h = r[2] - r[0], r[3] - r[1]; t, q, e = facets(w, h, n, seed); X, Y_ = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); x = (X if along == 'x' else Y_) * rep; x = 1 - np.abs(1 - (x % 2)) if rep > 1 else x; im = spectrum(np.clip(x + q * .09, 0, 1), k); im = mix(im, np.where(t[..., None] > 0, hx('#ffffff'), im * .86), np.abs(t)[..., None] * .55); put(name, r, mix(im, np.ones(3), e[..., None] * .7))
def trim():
    R = P.R; CAN['gown_trim'] = []
    for i, (a, b) in enumerate(Q.PRISM): petal('gown_trim', R[f'petal{i}'], a, b, '#ffffff', b, i, ('#fffdf8', GO))
    field('gown_trim', R['under'], fld('under'), dict(top='#eadff2', mid='#fbf5fb', hem='#fff6fa', sh='#e2cfe6', dp='#bfa6d6', hi='#ffffff'), ticks=60, tl=.3, delta=.003, blur=1.8)
    field('gown_trim', R['frill'], fld('frill'), IV | dict(top='#fbf3fa', sh='#e6d6ea', dp='#c6b2da'), ticks=34, tl=.4, delta=.006)
    prism('gown_trim', R['lapel'], 11, 6, 'y', .80); prism('gown_trim', R['cuff'], 12, 13, 'x', .58, 3.); prism('gown_trim', R['stream'], 14, 26, 'x', .62)
    r = R['under']; begin(r); path(f'M{r[0]-9} {r[3]-12}H{r[2]+9}', st='#ff8fb6', w=16); path(f'M{r[0]-9} {r[3]-26}H{r[2]+9}', st='#ffffff', w=6); path(f'M{r[0]-9} {r[3]-36}H{r[2]+9}', st=GO, w=3); end()
    r = R['frill']; begin(r); path(f'M{r[0]-9} {r[3]-6}H{r[2]+9}', st='#f58db3', w=7); end()
    # jacket: u 0 her right front edge .. .5 centre back .. 1 her left front edge, v neck .. hem
    r = R['jacket']; x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0; U = lambda u, v: (x0 + u * w, y0 + v * h); begin(r, grad('#fffefd', '#f7f0fb'))
    for m in (.27, .73): soft(D.cr([U(m - .07, .30), U(m + .07, .30), U(m + .05, 1.05), U(m - .05, 1.05)], True), '#d9c8ea', 20, .75)
    soft(f'M{x0-20} {y0-20}H{x1+20}V{y0+h*.10}H{x0-20}Z', '#dccbea', 14, .8)
    for m in (.40, .60, .12, .88):
        c = D.cr([U(m, .05), U(m + (.5 - m) * .10, .5), U(m + (.5 - m) * .16, 1.02)]); path(c, st='#d4c3e8', w=16, op=.5, ex='filter="url(#b6)"'); path(c, st='#c3aee0', w=2.6)
    path(f'M{U(.5, .03)[0]} {y0}V{y1}', st='#c3aee0', w=2.4); pass
    end()
    r = R['sleeve']; x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0; U = lambda u, v: (x0 + u * w, y0 + v * h); begin(r, grad('#fffefd', '#f8f1fc'))
    for m in (0, 1): soft(D.cr([U(m - .17, -.05), U(m - .13, .4), U(m - .15, 1.05), U(m + .15, 1.05), U(m + .13, .4), U(m + .17, -.05)], True), '#d9c8ea', 20, .8)
    for v_, a_, b_ in ((.50, .28, .05), (.545, .72, .97), (.59, .30, .04), (.46, .66, .95), (.10, .30, .12), (.12, .70, .90)): soft(blade(U(a_, v_ + .03), U(b_, v_), 20, 10), '#c9b5e2', 6, .75)
    end()
    r = R['cuff']; begin(r); path(f'M{r[0]-9} {r[3]-9}H{r[2]+9}', st='#ffffff', w=18); path(f'M{r[0]-9} {r[3]-21}H{r[2]+9}', st=GO, w=5); path(f'M{r[0]-9} {r[1]+8}H{r[2]+9}', st='#ffffff', w=16); end()
    r = R['lapel']; begin(r); x0, y0, x1, y1 = r; path(f'M{x1-9} {y0-9}V{y1+9}', st='#ffffff', w=26); path(f'M{x1-28} {y0-9}V{y1+9}', st=GO, w=6); end()
    r = R['stream']; begin(r)
    for y_ in (r[1] + 9, r[3] - 9): path(f'M{r[0]-9} {y_}H{r[2]+9}', st='#ffffff', w=18)
    end()
    r = R['blouse']; x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0; begin(r, grad('#fbf3fb', '#fffdff'))
    for i in range(8): xx = x0 + w * (.02 + .035 * i); path(f'M{xx:.1f} {y0}V{y1}', st='#dac6e4', w=2.6, op=.9); path(f'M{xx+4:.1f} {y0}V{y1}', st='#ffffff', w=3)
    end(); r = R['collar']; x0, y0, x1, y1 = r; begin(r, grad('#fffdff', '#eee0f2'))
    for i in range(30): xx = x0 + (i + .5) * (x1 - x0) / 30; path(f'M{xx} {y0-5}V{y1+5}', st='#dccae6', w=2.4)
    end()
    r = R['sash']; x0, y0, x1, y1 = r; begin(r, grad('#7d68d6', '#4b3a9c')); rng = np.random.default_rng(3)
    for i in range(5): path(D.cr([(x0 - 9 + q * 105, y0 + (i + .7) * 17 + rng.uniform(-3, 3)) for q in range(11)]), st='#382a80' if i % 2 else '#a493f0', w=4, op=.75)
    end()
    begin(R['gem'], '#8fd0f5'); end(); begin(R['gold'], GO); end(); begin(R['ivory'], '#fffaff'); end()
    r = R['goldband']; begin(r, '#efc067'); x0, y0, x1, y1 = r; path(f'M{x0} {y0+7}H{x1}', st='#fff3c8', w=6); path(f'M{x0} {y1-2}H{x1}', st='#cf9140', w=5); end()
    r = R['rim']; x0, y0, x1, y1 = r; begin(r, '#fffdf8'); path(f'M{x0-5} {y1-9}H{x1+5}', st=GO, w=9); end()
    r = R['rribbon']; x0, y0, x1, y1 = r; begin(r, grad('#7d68d6', '#4b3a9c')); path(f'M{x0} {y0+5}H{x1}', st='#b9abf5', w=3); end()
    bowset({k[1:]: v for k, v in R.items() if k in ('rloop', 'rtail', 'rknot')}, '#a999f2', '#6a55c4', '#4b3a9c', '#33267a', ('#8a76e0', '#5f4bb8'), '#d9cffc', True); tights_art(R['tights'])
NE = dict(light='#ffffff', full='#f3eef3', hi='#ffffff', lo='#c5b4cd')                                    # near white: multiplied by the dress colour
def main_():
    M = P.M; CAN['gown_main'] = []
    for i in range(3): petal('gown_main', M[f'mpetal{i}'], '#ffffff', '#eccfe0', NE['hi'], '#cfb4e2', 20 + i, ('#ffffff', '#cbb6cf'), 4.4, 0., 0.)
    r = M['bodice']; x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0; U = lambda u, v: (x0 + u * w, y0 + v * h); begin(r, grad('#ffffff', '#efe7f1'))      # u 0 front .. 1 back
    soft(D.cr([U(.20, .05), U(.42, .05), U(.40, 1.05), U(.24, 1.05)], True), '#c5b4cd', 30, .7)
    for a, b in ((.16, .11), (.36, .31), (.78, .83)): c = D.cr([U(a, -.02), U(a - .005, .35), U(b, 1.02)]); path(c, st='#bba7c6', w=24, op=.45, ex='filter="url(#b10)"'); path(c, st='#a78fb5', w=3)
    path(f'M{U(.055, 0)[0]} {y0}V{y1}', st='#a78fb5', w=3); end()
    r = M['shaft']; x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0; U = lambda u, v: (x0 + u * w, y0 + v * h); begin(r, grad('#ffffff', '#dfd4e6'))           # u around, .5 front
    for m in (.0, 1.): soft(D.cr([U(m - .15, -.1), U(m + .15, -.1), U(m + .12, 1.1), U(m - .12, 1.1)], True), '#b7a3c6', 30, .7)
    soft(D.cr([U(.30, -.1), U(.38, -.1), U(.36, 1.1), U(.31, 1.1)], True), '#ffffff', 14, 1)
    path(f'M{U(.455,0)[0]} {y0}V{y1}M{U(.545,0)[0]} {y0}V{y1}', st='#a78fb5', w=3)
    for i in range(6): a, b = U(.462, .10 + i * .15), U(.538, .19 + i * .15); c, d_ = U(.538, .10 + i * .15), U(.462, .19 + i * .15); path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}M{c[0]} {c[1]}L{d_[0]} {d_[1]}', st='#8d77a4', w=11); path(f'M{a[0]} {a[1]-2}L{b[0]} {b[1]-2}M{c[0]} {c[1]-2}L{d_[0]} {d_[1]-2}', st='#ffffff', w=6)
    end(); bowset(M, '#ffeaf3', '#c592ad', '#a86c90', '#8c5078', ('#ecc6d8', '#cb96b1'), '#ffffff'); ribbon_art(M['ribbon']); shoe_art(M['shoe']); sole_art(M['sole'])
def metal(path):
    w = 512; C_ = [(hx(a), hx(b)) for a, b in Q.PRISM_CUT] + [(hx('#fff3c8'), hx('#e9bd66')), (hx('#ffdc7a'), hx('#c98a3a')), (hx('#ffffff'), hx('#efe6fb')), (hx('#8f7ae0'), hx('#4a3a9a'))]; im = np.ones((w, w, 3)) * hx('#f0bb55'); v = ((np.arange(w) + .5) / w)[:, None]
    for i, (a, b) in enumerate(C_): im[:, i * 32:(i + 1) * 32] = (a * (1 - v) + b * v)[:, None]
    Image.fromarray((im * 255).astype(np.uint8)).save(path)
if __name__ == '__main__':
    os.makedirs(H + '/tex', exist_ok=True); metal(H + '/tex/metal.png')
    render(trim, 'gown_trim', '#f8f2fa'); render(main_, 'gown_main', '#efe8f1')
