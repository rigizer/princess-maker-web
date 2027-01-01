"""Numbers of the navigation coat-dress shared by the painter and the builder: picture regions, panel edges, profile."""
import numpy as np
from pattern import *
# px: x0,y0,x1,y1.  R = gown_trim (ivory, gold, coral; own colours), M = gown_main (near white, multiplied by the coat colour)
R=dict(under=(0,0,2048,560),collar=(0,572,1400,1000),lapel=(1412,572,2040,1000),hemband=(0,1012,2048,1092),blouse=(0,1104,400,1500),stand=(412,1104,1000,1190),cuff=(412,1202,1300,1400),
 cravat=(1312,1104,1700,1500),crown=(1712,1104,2040,1432),capside=(0,1512,1400,1640),dial=(1412,1512,1668,1768),gold=(1680,1512,1720,1552),ivory=(1732,1512,1772,1552),tights=(1790,1512,1854,1576),
 coral=(1866,1512,2040,1700),goldband=(0,1780,2048,1802),piping=(0,1814,2048,1836),bootcuff=(0,1848,1000,1960))
M=dict(bodice=(0,0,2048,560),front=(0,572,900,1300),side=(912,572,1480,1300),back=(1492,572,2040,1300),sleeve=(0,1312,900,1800),boot=(912,1312,1400,1800),flap=(1412,1312,1700,1480),sole=(1412,1492,1700,1700),visor=(1712,1312,2040,1480),lapel=(1012,1812,1400,1880),
 belt=(0,1812,1000,1880),capband=(0,1892,2048,1980),shoe=(1712,1492,2040,1800),ribbon=(0,1992,2048,2040))
WAIST,HEM,UHEM=.985,.418,.394
# vertical openings between the panels: angle from the front (left half, mirrored), where the slit starts, half width at the hem (radians)
SLITS=((.66,.800,.085),(1.62,.760,.075),(2.48,.800,.085))
def slit(i,z):
    p,z0,w=SLITS[i];t=np.clip((z0-np.asarray(z,float))/(z0-HEM),0,1);return p,w*t**.85
