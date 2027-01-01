"""Atlas places, lengths and fold fields of the outfit. Painter and mesh read the same numbers, so every painted shadow lies in a real fold."""
import numpy as np,os,json
H=os.path.dirname(os.path.abspath(__file__));TX=2048;PI=np.pi
BODY=os.environ.get('BODY') or H+'/../body'
# ---- heights: written for a base figure, moved to the real body by its joints
REF=dict(floor=0,leftFoot=.09,leftLowerLeg=.4374,leftUpperLeg=.8181,spine=.972,chest=1.0611,upperChest=1.1583,leftUpperArm=1.2377,neck=1.2847,head=1.365,top=1.62)
_J=json.load(open(BODY+'/measures.json'));_j=dict({k:v[2] for k,v in _J['joints'].items()},floor=0,top=_J['crown'])
_a=np.array([REF[k] for k in REF]);_b=np.array([_j[k] for k in REF])
def Z(z):return np.interp(z,_a,_b)
def iZ(z):return np.interp(z,_b,_a)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---- atlas regions, px: x0,y0,x1,y1. R gown_trim, M gown_main
R=dict(under=(0,0,2048,560),sleeve=(0,572,700,1172),cuff=(712,572,1500,760),collar=(712,772,1440,892),plastron=(1512,572,2040,1172),lining=(712,904,1500,1172),
 border=(0,1190,2048,1310),goldband=(0,1322,2048,1344),belt=(0,1356,2048,1420),tights=(0,1432,64,1496),ivory=(80,1432,130,1482),gold=(140,1432,190,1482),gem=(210,1432,360,1582),capeborder=(0,1600,2048,1740))
M=dict(tunic=(0,0,2048,700),cape=(0,712,1200,1500),bodice=(1212,712,2048,1212),shoe=(1212,1224,1840,1714),sole=(1852,1224,2040,1500),cap=(0,1512,500,1912),band=(520,1512,1200,1600),ribbon=(520,1612,1200,1690),loop=(520,1700,1200,2040),tail=(1212,1724,1500,2040),knot=(1512,1724,1700,2040))
def waistz(p):p=np.abs(p);return Z(1.000-.012*np.exp(-(p/.5)**2)+.006*np.exp(-((p-PI)/.8)**2))
# ---- irregular gathers: lobes of uneven width and height between valleys; some valleys only open further down
class Gather:
    def __init__(s,seed,n,lo=-PI,hi=PI,gap=.42,high=.35,late=.35,sharp=.62,ends=True):
        g=np.random.default_rng(seed);w=np.exp(g.normal(0,gap,n+1)).clip(.5,1.9)
        for i in range(1,n+1):
            if abs(w[i]/w[i-1]-1)<.18:w[i]*=1.3 if i%2 else .75
        x=np.concatenate([[0],np.cumsum(w)/w.sum()]);s.v=lo+(hi-lo)*x;s.n=n;s.lo,s.hi=lo,hi
        s.hgt=np.clip(1+g.normal(0,high,n+1),.55,1.5)*np.clip(np.diff(s.v)/np.diff(s.v).mean(),.6,1.45)**.5;s.start=np.where(g.random(n+2)<late,g.uniform(.25,.60,n+2),g.uniform(-.25,.05,n+2));s.deep=g.uniform(.7,1.,n+2);s.sharp=sharp
        if ends:s.deep[0]=s.deep[-1]=0
        s.lean=g.normal(0,.10,n+1)
    def strength(s,j,t):return s.deep[j]*ss(s.start[j],s.start[j]+.62,t)**1.3
    def __call__(s,x,t):
        """relief 0 valley .. about 1.3 crest, and valley depth 0..1"""
        x,t=np.broadcast_arrays(np.asarray(x,float),np.asarray(t,float));i=np.clip(np.searchsorted(s.v,x,side='right')-1,0,s.n);f=np.clip((x-s.v[i])/(s.v[i+1]-s.v[i]),0,1);f=np.clip(f+s.lean[i]*np.sin(PI*f),0,1)
        lobe=np.sin(PI*f)**s.sharp;m0,m1=s.strength(i,t),s.strength(i+1,t);k=.5-.5*np.cos(PI*f);m=m0*(1-k)+m1*k;dip=(1-lobe)*m;h=s.hgt[i]
        hl=s.hgt[np.maximum(i-1,0)];hr=s.hgt[np.minimum(i+1,s.n)];e=np.where(f<.5,(h+hl)/2+(h-hl)/2*np.sin(PI*f),(h+hr)/2+(h-hr)/2*np.sin(PI*f));return e*(1-dip),dip
    def cols(s,per):return np.array([s.v[i]+(s.v[i+1]-s.v[i])*q/per for i in range(s.n+1) for q in range(per)])
G=dict(under=Gather(12,17,gap=.34,high=.3,late=.35,sharp=.55),tunic=Gather(29,13,gap=.36,high=.3,late=.45,sharp=.5),cape=Gather(43,8,0,1,gap=.30,high=.3,late=.10,sharp=.55),cuff=Gather(33,8,gap=.25,high=.2,late=.1,sharp=.7))
KU=dict(under=.35,tunic=.30)
def uf(p,k=.42):p=np.asarray(p,float);return .5+(p+k*np.sin(p))/(2*PI)
_pp=np.linspace(-PI,PI,4001)
def ufi(u,k=.42):return np.interp(u,uf(_pp,k),_pp)
# ---- tunic: two long leaf-shaped panels, front and back, meeting in side slits
ZT0,ZT1=1.02,.29                                                         # height range of its painting
TIPS=np.array([(0,.318),(3,.326),(12,.366),(25,.432),(42,.516),(60,.600),(76,.664),(86,.690),(94,.690),(104,.664),(120,.596),(138,.506),(155,.420),(168,.352),(177,.308),(180,.300)])
def hem(p):a=np.degrees(np.abs(np.mod(np.asarray(p,float)+PI,2*PI)-PI));return Z(np.interp(a,TIPS[:,0],TIPS[:,1]))
HEM1=.172                                                                # hem of the long ivory skirt
