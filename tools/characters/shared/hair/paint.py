"""Painter for the hair: three-tone clump strips (2048 atlas), the highlight band mask and the accessory map.
No input images: every shape is a formula with a few chosen numbers.  Strips are anchored at the tip (v = 1), so the
tip colour stays on the tips at every hair length."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import stylecfg as SC
from PIL import Image
from scipy.ndimage import gaussian_filter
S = 2048
LSPAN, SSPAN = .82, .30                     # metres of hair along a long / short strip
LW, NL = 112, 12
LONG = [(i * LW, i * LW + LW - 4, 0, S) for i in range(NL)]                      # 0-7 back and sides, 8-11 front locks
FRINGE = [(1352 + (i % 6) * 116, 1352 + (i % 6) * 116 + 112, (i // 6) * 690, (i // 6) * 690 + 682) for i in range(12)]
INNER = (1352, 2044, 1384, 1900); CAP = (1352, 2044, 1908, 2044)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# multipliers on the material colour: base, shade (toward rose, not grey) and the light ridge
BASE = np.array([.99, .975, .94]); SHADE = np.array([.875, .745, .68]); DEEP = np.array([.79, .63, .60]); LIGHT = np.array([1., 1., .95])
TIPC = np.array([.99, .78, .95]) / BASE               # rose tip relative to the base tone
for _k, _v in SC.get('HAIR_PAINT', {}).items(): globals()[_k] = np.array(_v, float) / (BASE if _k == 'TIPC' else 1)      # BASE SHADE DEEP LIGHT TIPC of a style
def lines(u, v, rng, n, wpx, w, h, lo=.0, hi=1.):
    """a few tapered strand lines that run with the clump; returns coverage 0..1"""
    cov = np.zeros_like(u)
    for _ in range(n):
        u0 = rng.uniform(.14, .86); a = rng.uniform(lo, hi - .25); b = min(hi, a + rng.uniform(.25, .7)); drift = rng.uniform(-.05, .05); k = rng.uniform(1.5, 3.5)
        c = u0 + drift * np.sin((v - a) * k * np.pi); t = np.clip((v - a) / (b - a), 0, 1); hw = (wpx / w) * np.sin(np.pi * t) ** .6 * ((v > a) & (v < b))
        cov = np.maximum(cov, np.clip((hw - np.abs(u - c)) * w / 1.2 + .5, 0, 1) * (hw > 0))
    return cov
def strip(img, mask, box, seed, kind):
    x0, x1, y0, y1 = box; w, h = x1 - x0, y1 - y0; rng = np.random.default_rng(seed); u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h)
    # the two shaded flanks: one broad (the side that tucks under its neighbour), one narrow; their edges wander slowly
    wob = lambda f, p: .030 * np.sin(v * f * 2 * np.pi + p) + .018 * np.sin(v * f * 5.3 * np.pi + p * 2)
    e1 = .20 + wob(rng.uniform(1.2, 2.2), rng.uniform(0, 6)); e2 = .90 + .6 * wob(rng.uniform(1.2, 2.2), rng.uniform(0, 6)); soft = 2.2 / w
    sh = np.maximum(ss(e1 + soft, e1 - soft, u), ss(e2 - soft, e2 + soft, u)); deep = np.maximum(ss(.075 + soft, .075 - soft, u), ss(.965 - soft, .965 + soft, u))
    # the ridge: a lighter band off the centre, broken into a few long tapered pieces
    rc = .52 + .05 * np.sin(v * rng.uniform(1, 2) * 2 * np.pi + rng.uniform(0, 6)); rw = .085 * (.55 + .45 * np.sin(v * rng.uniform(2, 3.5) * 2 * np.pi + rng.uniform(0, 6)) ** 2)
    ridge = ss(rw + soft, rw - soft, np.abs(u - rc)) * (.35 + .65 * ss(.02, .10, v))
    groove = lines(u, v, rng, 2 if kind != 'inner' else 3, 1.5, w, h); fine = lines(u, v, rng, 1, 1.0, w, h)
    rgb = np.ones((h, w, 3)) * BASE
    if kind == 'inner':                                                              # inner hair: soft rounded clumps in a light warm tone, no hard stripes
        k = u * 6.5 + .35 * np.sin(v * 5.) + .22 * np.sin(u * 23.); c = np.abs(k - np.floor(k) - .5) * 2; sh = .50 * ss(.35, 1., c) + .12; groove = groove * .5; ridge = ridge * 0
    rgb = rgb + (LIGHT - rgb) * (ridge * .75)[..., None]; rgb = rgb * (1 + (SHADE / BASE - 1) * np.maximum(sh, groove * .85)[..., None]); rgb = rgb * (1 + (DEEP / SHADE - 1) * deep[..., None] * (kind != 'inner'))
    rgb = rgb + (LIGHT - rgb) * (fine * .45 * (1 - sh))[..., None]
    tip = np.zeros_like(v)
    if kind == 'long': tip = .78 * ss(1 - .25 / LSPAN, 1 - .0 / LSPAN, v)       # back hair: rose only over the last third, and softer
    if kind == 'inner': tip = .6 * ss(.5, 1., v)
    if kind == 'front': tip = ss(1 - .17 / LSPAN, 1 - .03 / LSPAN, v)
    rgb = rgb * (1 + (TIPC - 1) * tip[..., None])
    img[y0:y1, x0:x1] = np.clip(rgb, 0, 1); mask[y0:y1, x0:x1] = tip
    img[y0:y1, x1:min(x1 + 4, S)] = img[y0:y1, x1 - 1:x1]                            # gutter
def band(path):
    """highlight band mask: U around the head, V across the band (0 = upper edge).  One even,
    continuous soft band: its edges rise and fall slowly, with small strand teeth and a few faint splits; no blobs.
    It fades toward the back seam (u 0 / u 1)"""
    w, h = 1024, 128; rng = np.random.default_rng(5); u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); n = 34; tau = 2 * np.pi
    k = u * n; i = np.floor(k).astype(int) % n; f = k - np.floor(k); tri = 1 - np.abs(2 * f - 1); ph = rng.uniform(0, tau, 4)
    top = .5 - (.095 + .022 * np.sin(tau * 3 * u + ph[0]) + .014 * np.sin(tau * 7 * u + ph[1])) - rng.uniform(.0, .045, n)[i] * tri
    bot = .5 + (.105 + .026 * np.sin(tau * 4 * u + ph[2]) + .016 * np.sin(tau * 9 * u + ph[3])) + rng.uniform(.01, .07, n)[i] * tri; e = 8. / h
    m = ss(top - e, top + e, v) * ss(bot + e, bot - e, v)
    split = np.where(rng.random(n) < .55, rng.uniform(.12, .32, n), 0.)[i] * ss(.05, .0, f); m = m * (1 - split) * ss(.0, .09, np.minimum(u, 1 - u)); m[:3] = 0; m[-3:] = 0
    Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).convert('RGB').save(path)
def accessory(path):
    """flat swatches with a soft vertical tone: gold, pale gold, pearl, sapphire, rose gem, deep gold (columns of 64 px)"""
    w = 512; img = np.zeros((w, w, 3)); v = (np.arange(w) + .5) / w
    cols = [((1., .86, .42), (.80, .52, .22)), ((1., .95, .70), (.93, .74, .40)), ((1., .99, .96), (.86, .82, .90)), ((.62, .78, 1.), (.16, .30, .78)), ((1., .78, .86), (.86, .36, .56)), ((.86, .60, .26), (.58, .34, .16)), ((1., 1., 1.), (.98, .95, .86)), ((.75, .92, 1.), (.42, .62, .95))]
    for i, m_ in enumerate(SC.get('METALS', [])):                                     # (light, dark) hex pairs, or one hex: then the dark end is derived
        if m_: h_ = lambda h: np.array([int(h[j:j + 2], 16) / 255 for j in (1, 3, 5)]); cols[i] = (h_(m_[0]), h_(m_[1])) if isinstance(m_, (tuple, list)) else (1 - (1 - h_(m_)) * .6, h_(m_) * np.array([.72, .62, .60]))
    for i, (a, b) in enumerate(cols): img[:, i * 64:(i + 1) * 64] = (np.array(a)[None] * (1 - v[:, None]) + np.array(b)[None] * v[:, None])[:, None, :]
    Image.fromarray((img * 255).astype(np.uint8)).save(path)
def paint(out, Pm=None):
    img = np.ones((S, S, 3)) * BASE * SHADE; mask = np.zeros((S, S))
    for i, b in enumerate(LONG): strip(img, mask, b, 100 + i, 'long' if i < 8 else 'front')
    for i, b in enumerate(FRINGE): strip(img, mask, b, 200 + i, 'fringe')
    strip(img, mask, INNER, 300, 'inner'); x0, x1, y0, y1 = CAP; img[y0:y1, x0:x1] = BASE
    # RGB = the lit painting without the tip colour, A = where the tip colour goes (1 = hair colour, 0 = tip colour).
    # The shader mixes texture x soft_tip with texture x hair colour by A, so base and tip are recoloured separately.
    un = np.clip(img / (1 + (TIPC - 1) * mask[..., None]), 0, 1); rgba = np.concatenate([un, 1 - mask[..., None]], -1)
    Image.fromarray((rgba * 255 + .5).astype(np.uint8), 'RGBA').save(out + '/hair_map.png'); Image.fromarray((mask * 255).astype(np.uint8)).save(out + '/hair_tipmask.png')
    band(out + '/hair_band.png'); accessory(out + '/accessory_map.png')
if __name__ == '__main__':
    import os, sys; d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)) + '/tex'; os.makedirs(d, exist_ok=True); paint(d)
