"""Shared numbers of the outfit: atlas regions, skirt curves and the irregular fold fields. Painter and mesh read the same fields, so every
painted shadow lies in a real fold."""
import numpy as np,os,json
H=os.path.dirname(os.path.abspath(__file__));TX=2048;PI=np.pi
BODY=os.environ.get('BODY') or H+'/../body'
# ---- heights: written for a base figure, moved to the real body by its joints
REF=dict(floor=0,leftFoot=.09,leftLowerLeg=.4374,leftUpperLeg=.8181,spine=.972,chest=1.0611,upperChest=1.1583,leftUpperArm=1.2377,neck=1.2847,head=1.365,top=1.62)
_J=json.load(open(BODY+'/measures.json'));_j=dict({k:v[2] for k,v in _J['joints'].items()},floor=0,top=_J['crown'])
_k=list(REF);_a=np.array([REF[k] for k in _k]);_b=np.array([_j[k] for k in _k])
def Z(z):return np.interp(z,_a,_b)
def iZ(z):return np.interp(z,_b,_a)
# ---- atlas regions, px: x0,y0,x1,y1. R gown_trim, M gown_main (loop, tail, knot stay where the hair bow expects them)
R=dict(tier1=(0,0,2048,540),tier2=(0,552,2048,820),yokeA=(0,832,2048,1000),yokeB=(0,1012,2048,1152),puff=(0,1164,800,1684),frill=(812,1164,1500,1304),wrist=(1512,1164,2040,1304),blouse=(812,1316,1300,1684),collar=(1312,1316,2040,1410),neckfrill=(1312,1422,2040,1510),gem=(1312,1522,1462,1672),gold=(1474,1522,1524,1572),ivory=(1536,1522,1586,1572),tights=(1598,1522,1662,1586),rknot=(1674,1522,1834,1684),border=(0,1696,2048,1816),goldband=(0,1828,2048,1850),loop=(0,1862,500,2044),tail=(512,1862,1000,2044),knot=(1012,1862,1180,2044),rloop=(1192,1862,1620,2044),rtail=(1632,1862,2040,1990),rribbon=(1632,2002,2040,2044))
M=dict(over_l=(0,0,1400,496),over_r=(0,506,1400,1002),bodice=(0,1012,1400,1500),loop=(1412,0,2040,460),tail=(1412,472,1740,1010),knot=(1752,472,2040,700),ribbon=(1412,1022,2040,1098),shoe=(1412,1110,2040,1600),sole=(1752,712,2040,1000))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---- skirt curves (base heights)
ZBT,ZBB=1.195,.945                                                               # z range of the bodice painting
def waistz(p):p=np.abs(p);return Z(1.008-.040*np.exp(-(p/.36)**2)+.006*np.exp(-((p-PI)/.8)**2))
def bodtop(p):p=np.abs(p);return Z(1.150+.028*np.exp(-((p-.62)/.38)**2)-.004*np.exp(-(p/.25)**2)+.008*np.exp(-((p-PI)/.9)**2))
EDGE=np.array([(2.5,.973),(8,.920),(16,.842),(26,.758),(38,.692),(53,.643),(72,.611),(95,.592),(122,.577),(150,.562),(180,.555)])
def catmull(P,n):
    P=np.asarray(P,float);m=len(P)-1;o=[]
    for u in np.linspace(0,m,n):
        i=min(int(u),m-1);f=u-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m)];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def edge(n=1200):E=catmull(EDGE,n);E[:,0]*=PI/180;E[:,1]=Z(E[:,1]);return E
# ---- irregular gathers: lobes of uneven width and height between valleys; some valleys only open further down
class Gather:
    def __init__(s,seed,n,lo=-PI,hi=PI,gap=.42,high=.35,late=.35,sharp=.62,ends=True,where=None):
        g=np.random.default_rng(seed);w=np.exp(g.normal(0,gap,n+1)).clip(.5,1.9)
        for i in range(1,n+1):                                                   # no two neighbours alike
            if abs(w[i]/w[i-1]-1)<.18:w[i]*=1.3 if i%2 else .75
        if where is not None:w=w*where((np.arange(n+1)+.5)/(n+1))
        x=np.concatenate([[0],np.cumsum(w)/w.sum()]);s.v=lo+(hi-lo)*x;s.n=n;s.lo,s.hi=lo,hi          # s.v[0], s.v[-1]: ends
        s.hgt=np.clip(1+g.normal(0,high,n+1),.55,1.5)*np.clip(np.diff(s.v)/np.diff(s.v).mean(),.6,1.45)**.5;s.start=np.where(g.random(n+2)<late,g.uniform(.25,.60,n+2),g.uniform(-.25,.05,n+2));s.deep=g.uniform(.7,1.,n+2);s.sharp=sharp
        if ends:s.deep[0]=s.deep[-1]=0                                           # the seam is a crest
        s.lean=g.normal(0,.10,n+1)
    def strength(s,j,t):return s.deep[j]*ss(s.start[j],s.start[j]+.62,t)**1.3
    def __call__(s,x,t):
        """returns relief 0 valley .. about 1.3 crest, and valley depth 0..1"""
        x,t=np.broadcast_arrays(np.asarray(x,float),np.asarray(t,float));i=np.clip(np.searchsorted(s.v,x,side='right')-1,0,s.n);f=(x-s.v[i])/(s.v[i+1]-s.v[i]);f=np.clip(f,0,1);f=np.clip(f+s.lean[i]*np.sin(PI*f),0,1)
        lobe=np.sin(PI*f)**s.sharp;m0,m1=s.strength(i,t),s.strength(i+1,t);k=.5-.5*np.cos(PI*f);m=m0*(1-k)+m1*k;dip=(1-lobe)*m;h=s.hgt[i]
        hl=s.hgt[np.maximum(i-1,0)];hr=s.hgt[np.minimum(i+1,s.n)];e=np.where(f<.5,(h+hl)/2+(h-hl)/2*np.sin(PI*f),(h+hr)/2+(h-hr)/2*np.sin(PI*f))
        return e*(1-dip),dip
    def cols(s,per):
        """mesh columns on the valleys and across each lobe"""
        o=[]
        for i in range(s.n+1):
            for q in range(per):
                f=q/per;f=.5-.5*np.cos(PI*f) if 0 else f;o.append(s.v[i]+(s.v[i+1]-s.v[i])*f)
        return np.array(o)
front=lambda k:(lambda x:1+k*np.cos(2*PI*(x-.5)))                                # finer lobes at the back, wider in front (k>0)
G=dict(tier1=Gather(11,19,gap=.34,late=.30,sharp=.55),tier2=Gather(5,23,gap=.36,late=.25,high=.3,sharp=.62),
       yokeA=Gather(21,19,gap=.30,high=.3,late=.2,sharp=.62),yokeB=Gather(23,20,gap=.32,high=.32,late=.2,sharp=.62),
       frill=Gather(31,10,gap=.30,high=.3,late=.1,sharp=.7),wrist=Gather(33,8,gap=.25,high=.25,late=.1,sharp=.7),neckfrill=Gather(35,15,gap=.25,high=.25,late=.1,sharp=.7),
       puff=Gather(41,11,gap=.30,high=.4,late=0,sharp=.7),
       over_l=Gather(54,13,0,1,gap=.36,high=.3,late=.25,sharp=.42),over_r=Gather(67,12,0,1,gap=.38,high=.3,late=.25,sharp=.42))
# ---- the front of the layered skirt gets more texels than the covered back
def uf(p,k=.42):p=np.asarray(p,float);return .5+(p+k*np.sin(p))/(2*PI)
_pp=np.linspace(-PI,PI,4001)
def ufi(u,k=.42):return np.interp(u,uf(_pp,k),_pp)
KU=dict(tier1=.55,tier2=.25,yokeA=.45,yokeB=.45)
# ---- puff sleeve: pleats run in from both seams and fade in the full part (x around the arm, t from shoulder to band)
_pr=np.random.default_rng(77);_pa=_pr.uniform(.20,.46,8);_pb=_pr.uniform(.26,.50,8)
def _per(x,a):k=np.asarray(x,float)/(2*PI)*8%8;i=k.astype(int)%8;f=k-np.floor(k);f=f*f*(3-2*f);return a[i]*(1-f)+a[(i+1)%8]*f
def puff(x,t):
    r,d=G['puff'](x,1.);w=np.maximum(1-ss(.04,_per(x,_pa),t),ss(1-_per(x,_pb),.97,t));return 1+(r-1)*w,d*w
