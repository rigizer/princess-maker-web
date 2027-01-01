"""Hair: tapered volumetric clumps, bow, tiara, earrings.  Rerun: python build_hair.py [--notex]
Everything is generated here from params.json (numbers) and paint.py (textures); the bow also points at the outfit's own
gown_main painting.  Blender axes while building: Z up, the face looks along -Y, metres."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(compile(open(HERE + '/hairkit.py').read(), 'hairkit.py', 'exec'))
back_chains(); side_chains(); fringe_chains()
fringe()
side_locks()
hanging()
# 3b. two small loose strands at the crown (ahoge), stiff: they follow the head
for a_ in Pm.get('ahoge', []):
    d0 = dirv(D(a_['th']), D(a_['ph'])); p0 = env(d0, -.004); n0 = envN(d0); fwd = nrm(np.array([np.sign(a_['th']) * .55, -.8, 0.])); fwd = nrm(fwd - n0 * (fwd * n0).sum()); sd = np.cross(n0, fwd)
    t = np.linspace(0, 1, 40); arc = np.sin(np.pi * t ** .85); p = p0 + n0 * (a_['rise'] * arc * (1 - .25 * t))[:, None] + fwd * (a_['reach'] * t ** 1.2)[:, None] + sd * (a_['side'] * t ** 2)[:, None] * np.sign(a_['th'])
    p, f, Ltot = resample(p, 11, 1.1); wd = a_['w'] * taper(f, .45, 1.6, .3, .45); sweep(np.stack([p] * 3), wd, .3 * wd + .0012 * (f < 1), paint.FRINGE[6], 1 - (1 - f) * Ltot / SSPAN, head_only, nf=2, closed=1, line=.7 * ss(0, .2, f), gloss=.4, tag='ahoge', edge=0., belly=1.)
cap()
liner()
exec(open(HERE + '/extras.py').read())           # bow, tiara, earrings (kept in a second file for length)
exec(compile(open(HERE + '/hairwrite.py').read(), 'hairwrite.py', 'exec'))
