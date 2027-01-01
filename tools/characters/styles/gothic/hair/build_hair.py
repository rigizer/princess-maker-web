"""Hair of the letter writer: straight, cut square at every end (fringe, cheek locks, long back). Numbers in params.json."""
import os, sys
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
CUT = .90                                                 # width left at the end of a clump: a straight cut, not a point
_taper, _resample, _clear_back, _sweep = taper, resample, clear_back, sweep
def taper(f, start=.55, power=1.8, root=.18, root_w=.45):
    a = (start, power, root, .18 if (root, root_w) == (.30, .40) else root_w); k = {}      # narrow where all clumps meet at the whorl
    f = np.asarray(f, float); return np.maximum(_taper(f, *a, **k), (1 - (1 - CUT) * ss(.92, 1., f)) * (f > .5))
def resample(p, n, power=1.):
    """more rings on the round of the head, fewer on the straight fall"""
    s = path_len(p); w = 1 + 1.5 * ss(1.44, 1.52, p[:, 2]); g = np.concatenate([[0], np.cumsum(np.diff(s) * .5 * (w[1:] + w[:-1]))]); t = np.interp(np.linspace(0, g[-1], n), g, s)
    return st(*[np.interp(t, s, p[:, i]) for i in range(3)]), t / s[-1], s[-1]
def clear_back(p, margin):
    """a whole guide line leaves the shoulder early and in one long curve instead of bending round it"""
    guide = p.ndim == 2 and len(p) == 109; q = _clear_back(p, margin + .012 * ss(1.12, 1.0, p[..., 2]) * guide)
    if guide:
        d = q[:, 1] - p[:, 1]; d = np.maximum(d, gaussian_filter1d(maximum_filter1d(d, 27), 11, mode='nearest')); q = p + st(0, d, 0)
    return q
def level(post, m):
    """the cut is level: the last ring of a hanging clump lies at one height"""
    def go(q):
        q = np.array(post(q) if post else q); q[-m:, 2] = q[-m:, 2].mean(); return q
    return go
def sweep(ctr, width, thick, *a, tag='', twist=0., **k):
    """every clump hangs flat to its end; the lower layers stay thin so they never show through the upper ones"""
    if np.max(width) == .086: k.update(closed=0, belly=1.1)                       # raised clumps are deep: no light between them and the head
    if tag in ('back', 'sidevol', 'under'): k['post'] = level(k.get('post'), k.get('nf', 4) + 2)
    return _sweep(ctr, width, np.asarray(thick) * (.35 if tag == 'under' or tag == 'fringe' and np.max(width) > .045 else .6 if np.max(width) == .079 else 1.), *a, tag=tag, twist=0., **k)
back_chains(); side_chains(); fringe_chains()
fringe(); side_locks(); hanging(); cap(); liner()
exec(open(HERE + '/extras.py').read())
exec(compile(open(HERE + '/hairwrite.py').read(), 'hairwrite.py', 'exec'))
