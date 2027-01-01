"""Numbers shared by the painter and the mesh: atlas regions, hakama pleats, sleeve folds. A painted shadow always lies in a modelled fold."""
import numpy as np,os,json
H=os.path.dirname(os.path.abspath(__file__));TX=2048;PI=np.pi;BODY=os.environ.get('BODY') or H+'/../body'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
Z=iZ=lambda z:np.asarray(z,float)                                                       # heights are written for this body
# ---- atlas: R gown_trim (white cloth, cords, footwear), M gown_main (hakama, multiplied by the dress colour)
R=dict(sleeve=(0,0,1400,1000),body=(0,1012,1400,1500),collar=(0,1512,1400,1592),under=(0,1604,1400,1664),redline=(0,1676,1400,1706),lining=(1412,0,2040,420),
 tabi=(1412,432,1900,800),zori=(1412,812,1720,1000),weave=(1732,812,2040,1000),cord=(1412,1012,2040,1060),tassel=(1412,1072,1700,1300),paper=(1712,1072,2040,1300),snow=(1412,1312,1660,1560),red=(1672,1312,1760,1400),gold=(1772,1312,1860,1400),ivory=(1872,1312,1960,1400),tights=(1972,1312,2036,1376),thong=(1672,1412,2040,1460),slit=(1672,1472,2040,1700),mizu=(1412,1572,1660,1700))
M=dict(front=(0,0,2048,1080),back=(0,1092,1600,1800),belt=(0,1812,2048,1888),backbelt=(0,1900,1600,1960),ribbon=(1612,1092,1800,1800),knot=(1812,1092,2040,1320),plain=(1812,1340,2040,1560))
# ---- hakama: panel column c 0..1 (her right to her left on the front; her left to her right on the back). A pleat is (c of its fold edge, direction):
# direction +1: the cloth left of the edge lies on top and ends there. Five pleats in front, all folded towards the middle; three behind.
FRONT=[(.215,1),(.345,1),(.475,1),(.640,-1),(.775,-1)]
BACK=[(.27,1),(.50,1),(.73,-1)]
SOFT={'front':[(.09,.05),(.285,.035),(.41,.035),(.56,.05),(.71,.035),(.89,.05)],'back':[(.12,.05),(.385,.05),(.615,.05),(.87,.05)]}      # broad soft waves between them: centre, half width
def panel(key,c,t):
    """relief (0 low .. 1 high), crease shadow beside each fold edge, soft shade, light ridge along the edge"""
    c,t=np.broadcast_arrays(np.asarray(c,float),np.asarray(t,float));E=FRONT if key=='front' else BACK;e=[x for x,_ in E]
    rel=np.zeros(c.shape)+.35;cr=np.zeros(c.shape);rid=np.zeros(c.shape);sh=np.zeros(c.shape);b=[-.02]+e+[1.02]
    for k,(x,d) in enumerate(E):
        over=np.clip((x-c)*d,-1,1)                                                      # > 0: on the piece that lies on top
        prev=abs(x-(b[k] if d>0 else b[k+2]));nxt=abs((b[k+2] if d>0 else b[k])-x)
        up=np.where(over>=0,np.clip(1-over/prev,0,1),0);dn=np.where(over<0,np.clip(1+over/nxt,0,1),0)
        rel=rel+.62*up**1.5-.35*dn**1.4
        w=.010+.016*t;cr=np.maximum(cr,np.where(over<0,np.exp(-(np.maximum(-over,0)/w)**1.3),0));sh=np.maximum(sh,np.where(over<0,np.exp(-(-over/(w*3.2))**2),0));rid=np.maximum(rid,np.where(over>=0,np.exp(-((over-.006)/.007)**2),0))
    wob=.006*np.sin(t*5+c*17);wv=np.zeros(c.shape)
    for x,h in SOFT[key]:q=(c+wob-x)/h;wv=np.maximum(wv,np.exp(-(q/.55)**2)*ss(.10,.75,t))
    return rel-.38*wv,cr,np.clip(sh+.0*wv,0,1),rid,wv
# ---- sleeve folds: (around a0, along s0) -> (a1, s1), width, depth. around: 0 top fold, .25 outer face, .5 bottom, .75 inner face, 1 top. along: 0 shoulder, 1 cuff
SF=[(.07,.50,.30,.60,.030,1.),(.05,.55,.43,.72,.034,1.),(.06,.63,.36,.84,.028,.8),(.10,.74,.45,.90,.026,.9),(.05,.86,.30,.965,.020,.7),
    (.10,.42,.24,.46,.030,.8),(.03,.20,.20,.34,.030,.8),(.16,.10,.28,.30,.026,.6),(.05,.30,.30,.42,.026,.9),
    (.93,.52,.70,.64,.030,1.),(.95,.60,.58,.78,.030,1.),(.94,.72,.64,.88,.026,.8),(.92,.84,.56,.94,.022,.7),(.94,.40,.76,.48,.030,.8),(.95,.20,.80,.36,.028,.8)]
def sleeve(a,s):
    """fold depth 0..1 and ridge 0..1"""
    a,s=np.broadcast_arrays(np.asarray(a,float),np.asarray(s,float));dip=np.zeros(a.shape);rid=np.zeros(a.shape)
    for a0,s0,a1,s1,w,d in SF:
        q=np.clip((a-a0)/(a1-a0),0,1);bow=.018*np.sin(PI*q);x=s-(s0+(s1-s0)*q**1.15)-bow;ww=w*(.35+.9*q);k=np.sin(PI*np.clip(q*.93+.04,0,1))**.55*((a-a0)*(a1-a0)>0)*(np.abs(a-a0)<=abs(a1-a0))
        dip=np.maximum(dip,d*k*np.exp(-np.abs(x/ww)**1.7));rid=np.maximum(rid,d*k*np.exp(-((x-ww*1.9)/(ww*1.0))**2))
    return dip,rid*(1-dip)
# ---- body of the kosode: soft overlapping folds that start at shoulder and side and run together towards the sash.
# (place at the start, height of the start, place at the sash, width, depth); place: part of the way round, + her left. Each fold has one sharp edge (towards the middle) and falls off outwards
BF=[(.190,.03,.105,.036,1.),(.150,.20,.068,.032,.95),(.105,.45,.034,.026,.85),(.225,.42,.165,.028,.8),(-.195,.05,-.112,.036,1.),(-.155,.26,-.074,.032,.95),(-.225,.46,-.172,.028,.8),(-.05,.62,-.030,.020,.55),
    (.395,.22,.415,.034,.8),(-.395,.26,-.420,.034,.8),(.330,.48,.350,.028,.8),(-.325,.44,-.348,.028,.8),(.455,.55,.465,.024,.6),(-.480,.50,-.478,.024,.6)]
def kosode(u,v):
    """u 0..1 round the trunk (0 front middle), v 0 top .. 1 sash -> fold depth, ridge"""
    u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float));dip=np.zeros(u.shape);rid=np.zeros(u.shape);m=np.mod(u+.5,1)-.5
    for i,(a,v0,b,w,d) in enumerate(BF):
        t=np.clip((v-v0)/(1-v0),0,1);c=a+(b-a)*t**.85+.006*np.sin(PI*t)*(1 if i%2 else -1);q=(m-c)*np.sign(a)/(w*(.55+.45*t));k=d*ss(v0,v0+.30,v)*(.65+.35*t)
        dip=np.maximum(dip,k*np.where(q>0,np.exp(-1.5*np.maximum(q,0)**1.25),np.exp(-(q/.20)**2)));rid=np.maximum(rid,k*np.exp(-((q+.55)/.42)**2))
    return dip,rid*(1-dip)
