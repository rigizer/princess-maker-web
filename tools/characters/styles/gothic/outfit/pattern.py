"""Shared numbers of the outfit: atlas regions, hems and fold fields. Painter and mesh read the same fields."""
import os,sys,importlib.util,numpy as np
H=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('BODY',H+'/../body');SH=os.path.normpath(H+'/../base/outfit')       # the shared tables and the fold generator
_s=importlib.util.spec_from_file_location('base_pattern',SH+'/pattern.py');B=importlib.util.module_from_spec(_s);_s.loader.exec_module(B)
PI,TX,ss,Z,iZ,Gather,uf,ufi,BODY=B.PI,B.TX,B.ss,B.Z,B.iZ,B.Gather,B.uf,B.ufi,B.BODY
# ---- atlas, px from the top left. R gown_trim (fixed colours), M gown_main (multiplied by the dress colour)
R=dict(tier2=(0,0,2048,470),lace=(0,482,2048,590),laces=(0,602,2048,684),border=(0,696,2048,806),cape=(0,818,1400,1180),corset=(0,1192,1100,1560),
 collar=(1412,818,2040,920),neckfrill=(1412,932,2040,1010),goldband=(1412,1022,2040,1044),ribbon=(1412,1056,2040,1120),loop=(1412,1132,1740,1262),tail=(1752,1132,2040,1262),knot=(1412,1274,1540,1402),seal=(1552,1274,1808,1530),
 boot=(0,1572,760,2040),hat=(772,1572,1240,1730),brim=(772,1742,1240,1830),feather=(772,1842,1240,2040),rose=(1252,1542,1532,1800),leaf=(1252,1812,1400,2040),stem=(1412,1812,1480,2040),
 gold=(1820,1274,1870,1324),sole=(1882,1274,1932,1324),tights=(1944,1274,2040,1340),sgold=(1820,1336,1932,1392),sleeveband=(1492,1812,2040,1870),hatband=(1492,1882,2040,1950),letter=(1112,1192,1396,1400),welt=(1544,1534,1592,1572))
M=dict(tier1=(0,0,2048,800),tier3=(0,812,2048,1180),bodice=(0,1192,1300,1660),sleeve=(1312,1192,2040,2040),loop=(0,1672,420,1900),tail=(432,1672,760,1900),knot=(772,1672,960,1860),ribbon=(0,1912,760,1990))
KU=dict(tier1=.45,tier2=.35,tier3=.30,lace=0.,laces=0.,cape=.35)
# ---- heights
ZBT,ZBB=1.200,.945
waistz=B.waistz
def wa(p):p=np.mod(np.asarray(p,float),2*PI);return np.where(p>PI,2*PI-p,p)
def bodtop(p):return Z(1.190+0*wa(p))
def corset(p):
    """top and bottom edge of the waist cincher: points at the front and back"""
    a=wa(p);return Z(1.066+.030*np.exp(-(a/.30)**1.4)-.006*ss(.4,1.2,a)+.014*np.exp(-((a-PI)/.35)**2)),waistz(a)-.008
NP=10                                                   # envelope points round the overskirt, one of them in front
def point(p):
    """0 in the notch between two points .. 1 at the tip"""
    f=np.mod(np.asarray(p,float)/(2*PI)*NP+.5,1);return np.clip(1-np.abs(2*f-1),0,1)
PTS=np.arange(2*NP)*PI/NP-PI                            # tips and notches
def hem1(p):return Z(.640-.050*point(p)**1.15-.040*np.exp(-(wa(p)/.30)**2)-.012*np.exp(-((wa(p)-PI)/.6)**2))
def hem2(p):return Z(.428-.006*np.cos(2*p))
def hem3(p):return Z(.262-.004*np.cos(2*p))
def capehem(p):
    """elevation of the cape's edge seen from the chest: an envelope flap with its tip in front, a smaller one behind"""
    a=wa(p);f=-.38+.98*np.clip(a/.86,0,1)**.92;b=.06+.46*np.clip((PI-a)/.95,0,1)**.9;s=.46+0*a
    k=ss(.70,1.0,a);q=f*(1-k)+np.minimum(f,s)*k if False else np.minimum(f,s);return np.minimum(q,b)
G=dict(tier1=Gather(54,21,gap=.34,high=.30,late=.35,sharp=.50),tier2=Gather(11,23,gap=.34,late=.25,high=.32,sharp=.56),tier3=Gather(5,27,gap=.34,late=.20,high=.32,sharp=.60),
 lace=Gather(61,38,gap=.18,high=.18,late=.0,sharp=.75),laces=Gather(63,16,gap=.16,high=.2,late=0,sharp=.75),neckfrill=Gather(35,17,gap=.22,high=.25,late=.1,sharp=.7),
 cape=Gather(71,11,gap=.25,high=.18,late=.5,sharp=.5))
