"""Atlas regions, petal layout and the fold fields of the idol outfit. Painter and mesh both import this."""
import numpy as np, pattern as P
PI = np.pi; ss = P.ss; Z = P.Z
PRISM = [('#ffe6f0', '#f9b3cf'), ('#f6e4fa', '#dcb0ec'), ('#fffbe8', '#ffecb4'), ('#e6f4ff', '#bcdcf6'), ('#e3f4ff', '#a3d3f3'), ('#efe8ff', '#c6b5f2')]      # rose, orchid, pale yellow, ice, blue, violet: light, full
SPEC = [2, 0, 1, 5, 4, 3]                                                                       # their order along a spectrum
PRISM_CUT = [('#ffe3ef', '#f48db8'), ('#f8e6fb', '#cf97e4'), ('#fffbe4', '#f6d987'), ('#eaf8ff', '#a4d3f2'), ('#e0f4ff', '#74bff0'), ('#f1e9ff', '#a48bea')]                                                          # the same hues for metal and cut stones
P.R.clear(); P.R.update({f'petal{i}': (i * 340, 0, i * 340 + 332, 520) for i in range(6)}, under=(0, 530, 2048, 800), lapel=(0, 812, 500, 1180), jacket=(512, 812, 1500, 1250), sleeve=(1512, 812, 2040, 1250), cuff=(0, 1262, 1100, 1450), frill=(1112, 1262, 1600, 1400),
    tights=(1612, 1262, 1676, 1326), gold=(1740, 1522, 1790, 1572), ivory=(1536, 1522, 1586, 1572), gem=(1812, 1262, 2040, 1450), blouse=(0, 1462, 488, 1760), collar=(500, 1462, 1100, 1562), sash=(1112, 1462, 1520, 1562), goldband=(500, 1574, 2048, 1596), rribbon=(500, 1608, 1300, 1650), rim=(1312, 1608, 2040, 1650), rloop=(500, 1662, 1000, 1844), rtail=(1012, 1662, 1512, 1844), rknot=(1524, 1662, 1692, 1844), stream=(0, 1856, 2048, 2044))
P.M.clear(); P.M.update(bodice=(0, 0, 1400, 440), mpetal0=(0, 452, 460, 1100), mpetal1=(470, 452, 930, 1100), mpetal2=(940, 452, 1400, 1100), shaft=(0, 1112, 1400, 1500), loop=(1412, 0, 2040, 460), tail=(1412, 472, 1740, 1010), knot=(1752, 472, 2040, 700), ribbon=(1412, 1022, 2040, 1098), shoe=(1412, 1110, 2040, 1600), sole=(1752, 712, 2040, 1000))
P.G.clear(); P.G.update(under=P.Gather(7, 21, gap=.34, late=.25, high=.3, sharp=.60), frill=P.Gather(31, 11, gap=.30, high=.3, late=.1, sharp=.7)); P.KU.clear(); P.KU.update(under=.30)
def petal(v):
    """half width of a petal along its length, 0 root .. 1 tip"""
    v = np.asarray(v, float); return (.90 + .10 * ss(0, .55, v)) * np.sqrt(np.clip(1 - np.clip((v - .58) / .42, 0, 1) ** 2.2, 0, 1))
def waistz(p): return Z(.978 - .012 * np.cos(np.asarray(p, float) - 1.2))                     # the sash sits a little lower on her left hip
# petals: centre angle (degrees, 0 front, + her left), half width (degrees at the widest), tip height, hue
LOW = [(-8, 26, .480, 4), (34, 26, .445, 5), (76, 27, .385, 0), (121, 28, .335, 2), (168, 27, .375, 4), (-148, 27, .445, 5), (-102, 27, .490, 0), (-54, 26, .505, 2)]
TOP = [(6, 23, .668, 0), (42, 25, .620, 1), (82, 27, .570, 2), (126, 28, .530, 0), (172, 27, .560, 1), (-142, 26, .625, 2), (-98, 25, .672, 0), (-58, 22, .700, 1), (-26, 20, .700, 2)]
P.waistz = waistz
def metal_uv(i, tone=.35): return ((i * 32 + 16) * 4, (1 - tone) * 2048)                          # swatch i of tex/metal.png in atlas px (that picture is 512 wide)
