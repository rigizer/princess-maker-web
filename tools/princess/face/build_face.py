"""Face: cage -> Catmull-Clark -> features -> painting -> face.blend / face.glb.
Files read: only the three textures this script paints into work/ in the same run."""
import bpy, numpy as np, sys, os
from scipy.interpolate import CubicSpline
from scipy import sparse
from PIL import Image, ImageDraw, ImageFilter
OUT=os.path.dirname(os.path.abspath(__file__)); W=OUT+'/work'; os.makedirs(W,exist_ok=True)
CLAY='--clay' in sys.argv
rng=np.random.default_rng(7)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
G=lambda x,s:np.exp(-.5*(np.asarray(x)/s)**2)
lerp=lambda a,b,t:a+(b-a)*t

# ------------------------------------------------------------------ 0. front construction
# U = head height / 12.
CHIN,CROWN=1.365,1.620;U=(CROWN-CHIN)/12;up=lambda k:CHIN+k*U
EYE_Z=up(4.2)        # eyes low: centre a little over a third of the head height
EYE_HW=1.0*U         # eye opening two units wide ...
EYE_HH=1.0*U         # ... and as tall as wide
EYE_X=EYE_HW*2.2     # gap between the eyes = 1.2 eye widths
NOSE_Z=up(2.65)      # nose close above the mouth
MOUTH_Z=up(1.55)     # mouth close to the chin
MOUTH_HW=.62*U;JOY_HW=1.05*U;JOY_H=1.0*U
# ------------------------------------------------------------------ 1. head form
# ring rows, crown to neck joint: yFront,zFront, halfWidth,ySide,zSide, yBack,zBack, squareness
ROWS=np.array([
 [ .018,1.6200,.0000,.018,1.6200,.018,1.6200,2.0],
 [-.030,1.6115,.0470,.018,1.6115,.066,1.6110,2.0],
 [-.0590,1.5930,.0735,.018,1.5930,.093,1.5930,2.0],
 [-.0775,1.5670,.0900,.019,1.5670,.109,1.5660,2.05],
 [-.0865,1.5370,.0970,.020,1.5370,.117,1.5360,2.15],
 [-.0895,1.5080,.0980,.020,1.5080,.118,1.5060,2.35],
 [-.0895,1.4820,.0955,.020,1.4830,.114,1.4780,3.10],
 [-.0880,1.4540,.0922,.020,1.4560,.105,1.4540,3.35],
 [-.0882,1.4250,.0862,.020,1.4335,.091,1.4330,2.90],
 [-.0864,1.3975,.0770,.019,1.4130,.075,1.4150,2.58],
 [-.0818,1.3770,.0614,.018,1.3946,.061,1.3990,2.34],
 [-.0712,1.3652,.0428,.016,1.3815,.052,1.3870,2.10],
 [-.0450,1.3668,.0362,.013,1.3745,.048,1.3750,2.0],
 [-.0265,1.3655,.0325,.010,1.3690,.0455,1.3640,2.0],
 [-.0250,1.3450,.0320,.010,1.3450,.0450,1.3450,2.0]])
# age: -1 = 13 (age_young), 0 = 18 (base), 1 = 30 (age_mature)
def aged(a):
    R=ROWS.copy();k=lambda *v:np.array([0]*(15-len(v)-3)+list(v)+[0]*3)
    if a<0:
        R[:,2]*=1+k(.010,.029,.050,.054,.030); R[:,0]+=k(0,0,.0006,.0020,.0026); R[:,4]-=k(0,.0008,.0028,.0030,.0010)
    if a>0:
        R[:,2]*=1-k(.012,.034,.054,.062,.048); R[:,1]-=k(0,0,.0026,.0066,.0076); R[:,4]-=k(0,0,.0010,.0042,.0056); R[:,0]-=k(0,0,.0004,.0012,.0016)
    return CubicSpline(np.arange(15),R)
SPLS={a:aged(a)for a in(-1,0,1)};AGE=0
# eye: dz, width, height, iris ; nose, chin relief ; brow dz
AG={-1:dict(dz=-.0080,w=1.11,h=1.13,i=1.13,nose=.45,chin=.4,brow=-.0052,mw=.86),0:dict(dz=0,w=1,h=1,i=1,nose=1,chin=1,brow=0,mw=1),1:dict(dz=.0060,w=.985,h=.735,i=.895,nose=1.4,chin=1.6,brow=.0032,mw=1.10)}
def base(th,v,jaw=0.):
    """analytic head: th azimuth (0 front, + = character left, +X), v row parameter"""
    th=np.asarray(th,float); v=np.asarray(v,float)
    yf,zf,w,ys,zs,yb,zb,n=np.moveaxis(SPLS[AGE](v),-1,0)
    w=w*(1+jaw*.085*np.exp(-.5*((v-9.6)/1.25)**2)); s,c=np.sin(th),np.cos(th)
    r=(np.abs(s)**n+np.abs(c)**n)**(-1/n)
    x=w*s*r
    y=ys-np.where(c>0,ys-yf,yb-ys)*c*r
    k=np.where(c>0,abs(s)**1.95,s*s)
    z=np.where(c>0,zf,zb)*(1-k)+zs*k
    return np.stack([x,y,z],-1)
def solve(x,z,jaw=0.):
    """front-view (x,z) -> (th,v) by Newton"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    th=np.clip(x/.095,-1,1)*1.1; v=6+(1.482-z)/.0285
    for _ in range(30):
        p=base(th,v,jaw); e=1e-4
        a=(base(th+e,v,jaw)-p)/e; b=(base(th,v+e,jaw)-p)/e
        rx,rz=x-p[...,0],z-p[...,2]
        d=a[...,0]*b[...,2]-a[...,2]*b[...,0]; d=np.where(abs(d)<1e-9,1e-9,d)
        th=np.clip(th+np.clip((rx*b[...,2]-rz*b[...,0])/d,-.15,.15),-1.5,1.5); v=np.clip(v+np.clip((a[...,0]*rz-a[...,2]*rx)/d,-.4,.4),4,11)
    return th,v
def relief(x,z):
    """small sculpted features, y offset in metres (negative = forward)"""
    ax=abs(x);g=AG[AGE]
    nose=-.0112*g['nose']*G(x,.0062)*np.where(z>NOSE_Z,G(z-NOSE_Z,.0095),G(z-NOSE_Z,.0044))
    bridge=-.0010*G(x,.008)*G(z-1.442,.012)
    socket=.0030*G(ax-.034,.013)*G(z-1.458,.016)-.0008*G(ax-.060,.016)*G(z-1.462,.014)
    cheek=-.0012*G(ax-.060,.018)*G(z-1.434,.014)
    lips=-.0036*G(x,.011)*(G(z-MOUTH_Z-.0040,.0032)+.9*G(z-MOUTH_Z+.0055,.0032))
    under=.0036*G(x,.012)*G(z-MOUTH_Z+.0125,.0035)
    chin=-.0042*g['chin']*G(x,.013)*G(z-1.3745,.006)
    return nose+bridge+socket+cheek+lips+under+chin
JAW=0.   # jaw slider of the variant being built, so eyes, lashes and brows follow the reshaped skin
def front(x,z,jaw=None):
    jaw=JAW if jaw is None else jaw
    th,v=solve(x,z,jaw=jaw); p=base(th,v,jaw)
    return np.stack([x,p[...,1]+relief(x,z),z],-1),th,v

# ------------------------------------------------------------------ 2. feature outlines (front view, metres)
ECX,EA=EYE_X,EYE_HW                     # eye centre x and half width
EYE=dict(z0=EYE_Z-.16*EYE_HH,tilt=-.0006,up=1.14*EYE_HH,lo=.82*EYE_HH)
ECZ=EYE['z0']+(EYE['up']-EYE['lo'])/2
def eye_rim(phi,mode):
    x,z=eye_rim0(phi,mode);g=AG[AGE]
    return ECX+(x-ECX)*g['w'],ECZ+(z-ECZ)*g['h']+g['dz']
def eye_rim0(phi,mode):
    """phi 0 = outer corner, +90deg = up"""
    c,s=np.cos(phi),np.sin(phi); t=np.sign(c)*abs(c)**.92
    x=ECX+EA*t; z0=EYE['z0']+EYE['tilt']*t
    up=s>0
    z=z0+np.where(up,EYE['up']*abs(s)**.84*(1-.03*t),-EYE['lo']*abs(s)**.90*(1+.06*t))
    if mode=='open': return x,z
    if mode=='smile': return x,z+np.where(up,-.0010*abs(s),.0030*abs(s))
    eps=-.0005*np.sign(s)*abs(s)   # lids overlap a hair so that no age opens a gap
    if mode=='blink': return ECX+.0005+EA*t,1.4450+.0004*t-.0056*(1-t*t)+eps
    if mode=='joy':   return ECX+EA*.96*t,1.4455-.0010*t+.0125*(1-abs(t)**2.1)+eps
MZ=MOUTH_Z
def mouth_rim(phi,mode):
    x,z=mouth_rim0(phi,mode);return x*AG[AGE]['mw'],z
def mouth_rim0(phi,mode):
    c,s=np.cos(phi),np.sin(phi); t=np.sign(c)*abs(c)**.95; eps=.00010*s
    if mode=='joy':
        a=JOY_HW; zc=MZ+.0065
        return a*np.sign(c)*abs(c)**.86, zc+np.where(s>0,.0006-.0010*(1-t*t), -JOY_H*1.06*abs(s)**.84)+.0012*t*t
    if mode=='smile': return .0140*t, MZ-.0012+.0040*abs(t)**2.0+eps
    return MOUTH_HW*t, MZ-.0010+.0027*abs(t)**2+eps

# ------------------------------------------------------------------ 3. cage
deg=np.radians
COLS=[0,4.6,9.8,18,27,36.5,46,55.5,66,78,118,180]
NC=len(COLS); TH=[deg(c) for c in COLS]+[-deg(c) for c in COLS[-2:0:-1]]; NT=len(TH)
RV=[1,2.6,4.4,5.48,6.05,6.6,7.15,7.65,8.1,8.62,9.05,9.5,9.97,10.45,11.05,11.7,13]
# lattice blocks replaced by radial loops: eye rows 5..10 cols 2..8 ; mouth rows 11..14 cols -2..2
ER=(3,8); EC=(2,8); MR=(9,12); MC=3
def build_cage(mouth='open',eyeL='open',eyeR='open',jaw=0.,drop=0.,age=0):
    global AGE;AGE=age
    P=[];T=[];F=[];tag={}
    def add(p,t): P.append(p);T.append(t);return len(P)-1
    def onsurf(th,v):
        p=base(th,v,jaw)
        if abs(th)<1.45 and 4.5<v<11.2: p=p+np.array([0,relief(p[0],p[2]),0])
        return p
    top=add(base(0,0),(0,0)); grid={}
    for r,v in enumerate(RV):
        for c,th in enumerate(TH):
            s=c if c<NC else c-NT
            if ER[0]<r<ER[1] and EC[0]<abs(s)<EC[1]: continue
            if MR[0]<r<MR[1] and abs(s)<MC: continue
            grid[r,s]=add(onsurf(th,v),(th,v))
    sg=lambda c:(c if c<NC else c-NT)
    for c in range(NT):
        F.append((top,grid[0,sg(c)],grid[0,sg((c+1)%NT)]))
        for r in range(len(RV)-1):
            a,b=sg(c),sg((c+1)%NT); lo=min(abs(a),abs(b)); hi=max(abs(a),abs(b))
            if ER[0]<=r<ER[1] and lo>=EC[0] and hi<=EC[1]: continue
            if MR[0]<=r<MR[1] and hi<=MC: continue
            F.append((grid[r,a],grid[r+1,a],grid[r+1,b],grid[r,b]))
    def patch(bnd,centre,rimf,name,ring_f,depth,mirror=1):
        n=len(bnd); pos=np.array([P[i] for i in bnd])
        d=pos[:,[0,2]]-centre; d[:,0]*=mirror; true=np.unwrap(np.arctan2(d[:,1]*1.1,d[:,0]))
        even=true[0]+np.sign(true[-1]-true[0])*np.arange(n)*2*np.pi/n
        even+=np.mean(true-even); phi=lerp(true,even,.75)
        rx,rz=rimf(phi); rx=rx*mirror
        rings=[bnd]
        for f in ring_f:
            x=lerp(pos[:,0],rx,f); z=lerp(pos[:,2],rz,f); q,th,v=front(x,z,jaw)
            if f==1: q[:,1]-=.0006
            rings.append([add(q[i],(th[i],v[i])) for i in range(n)])
        mx,mz=(rx.min()+rx.max())/2,(rz.min()+rz.max())/2
        q,th,v=front(mx+(rx-mx)*1.14,mz+(rz-mz)*1.14,jaw); q[:,1]+=depth   # lid/lip thickness, flared so it stays hidden from the front
        rings.append([add(q[i],(th[i],v[i])) for i in range(n)])
        for a,b in zip(rings,rings[1:]):
            for i in range(n):
                j=(i+1)%n; f=(a[i],a[j],b[j],b[i]); F.append(f if mirror<0 else f[::-1])
        tag[name]=(rings[-2],phi)
    for s,nm in((1,'eyeL'),(-1,'eyeR')):
        r0,r1=ER;c0,c1=EC
        b=[(r0,c) for c in range(c0,c1)]+[(r,c1) for r in range(r0,r1)]+[(r1,c) for c in range(c1,c0,-1)]+[(r,c0) for r in range(r1,r0,-1)]
        m=eyeL if s>0 else eyeR
        patch([grid[r,c*s] for r,c in b],np.array([ECX*s,ECZ]),lambda p,m=m:eye_rim(p,m),nm,(.36,.68,.90,1),.0058,s)
    r0,r1=MR
    b=[(r0,c) for c in range(-MC,MC)]+[(r,MC) for r in range(r0,r1)]+[(r1,c) for c in range(MC,-MC,-1)]+[(r,-MC) for r in range(r1,r0,-1)]
    patch([grid[r,c] for r,c in b],np.array([0,MZ]),lambda p:mouth_rim(p,mouth),'mouth',(.50,.84,1),.0060)
    P=np.array(P);T=np.array(T)
    if drop:   # jaw opening: lower face follows
        w=ss(1.402,1.380,P[:,2])*ss(.065,.02,abs(P[:,0]))*ss(-.045,-.066,P[:,1]); P[:,2]-=drop*w
    return P,T,F,tag,[grid[len(RV)-1,sg(c)] for c in range(NT)]
def catmull(F,n):
    """one Catmull-Clark step -> sparse matrix, faces, edge->index"""
    nf=len(F);E={};vf=[[]for _ in range(n)];ve=[[]for _ in range(n)]
    for fi,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(fi)
        for a in f: vf[a].append(fi)
    K=list(E);ei={k:i for i,k in enumerate(K)}
    for k in K: ve[k[0]].append(k);ve[k[1]].append(k)
    R=[];C=[];D=[]
    def put(r,c,d):R.append(r);C.append(c);D.append(d)
    def putf(r,fi,w):
        for a in F[fi]:put(r,a,w/len(F[fi]))
    for v in range(n):
        be=[k for k in ve[v] if len(E[k])==1]
        if be:
            put(v,v,.75)
            for k in be[:2]:put(v,k[0]if k[1]==v else k[1],.125)
        else:
            m=len(vf[v]);put(v,v,(m-2)/m)
            for fi in vf[v]:putf(v,fi,1/m/m)
            for k in ve[v]:put(v,k[0]if k[1]==v else k[1],1/m/m)
    for i,k in enumerate(K):
        r=n+i
        if len(E[k])==1:put(r,k[0],.5);put(r,k[1],.5)
        else:
            put(r,k[0],.25);put(r,k[1],.25)
            for fi in E[k]:putf(r,fi,.25)
    for fi in range(nf):putf(n+len(K)+fi,fi,1)
    N=n+len(K)+nf;NF=[]
    for fi,f in enumerate(F):
        m=len(f)
        for i in range(m):
            a,b,c=f[i-1],f[i],f[(i+1)%m]
            NF.append((b,n+ei[min(b,c),max(b,c)],n+len(K)+fi,n+ei[min(a,b),max(a,b)]))
    return sparse.csr_matrix((D,(R,C)),(N,n)),NF,lambda a,b:n+ei[min(a,b),max(a,b)]
P0,T0,F0,TAG,LAST=build_cage(); M,F1,EIDX=catmull(F0,len(P0))
def loop1(l):
    o=[]
    for a,b in zip(l,l[1:]+l[:1]):o+=[a,EIDX(a,b)]
    return o
TAGPHI=np.sin(np.interp(np.arange(2*len(TAG['mouth'][1])),2*np.arange(len(TAG['mouth'][1])),TAG['mouth'][1]));RIM={k:loop1(list(v[0])) for k,v in TAG.items()}; LASTR=loop1(LAST)
VAR={'Basis':{},'blink_L':dict(eyeL='blink'),'blink_R':dict(eyeR='blink'),
 'smile':dict(eyeL='smile',eyeR='smile',mouth='smile'),'joy':dict(eyeL='joy',eyeR='joy',mouth='joy',drop=.0030),
 'jaw_min':dict(jaw=-1.),'jaw_max':dict(jaw=1.),'age_young':dict(age=-1),'age_mature':dict(age=1)}
# correctives: weight = product of both parts, so lids close exactly at every age
for n_,a_ in(('age_young',-1),('age_mature',1)):
    for e_ in('blink_L','blink_R','joy'):VAR[n_+'__'+e_]=dict(VAR[e_],age=a_)
def setage(k):
    global AGE,JAW;AGE=VAR[k].get('age',0);JAW=VAR[k].get('jaw',0.);return AG[AGE]
# neck joint ring, index 0 front, counter-clockwise from above, stitched to the head (52 -> 32)
na=np.arange(32)*2*np.pi/32
JOINT=np.stack([.032*np.sin(na),.010-.035*np.cos(na),np.full(32,1.345)],-1)
HV={k:np.vstack([M@build_cage(**v)[0],JOINT]) for k,v in VAR.items()}
AGE=0;HEAD=HV['Basis']; NH=len(HEAD); J0=NH-32
S1=M@T0; ang=np.arctan2(HEAD[:-32,0],-(HEAD[:-32,1]-.02)); S1[:,0]=np.where(abs(ang)>1.9,ang,S1[:,0])
S1=np.vstack([S1,np.stack([np.where(na>np.pi,na-2*np.pi,na),np.full(32,14.)],-1)])
HF=[tuple(f) for f in F1]; m=len(LASTR); i=j=0
angl=np.array([np.arctan2(HEAD[v,0],-(HEAD[v,1]-.01))for v in LASTR])%(2*np.pi); k0=int(np.argmin(np.minimum(angl,2*np.pi-angl)));LR=LASTR[k0:]+LASTR[:k0]
al=np.append(np.unwrap([angl[(k0+i)%m] if i else 0 for i in range(m)]),2*np.pi)
while i<m or j<32:
    if j>=32 or(i<m and al[i+1]<=na[j]+2*np.pi/32): HF.append((LR[i],J0+j%32,LR[(i+1)%m]));i+=1
    else: HF.append((LR[i%m],J0+j%32,J0+(j+1)%32));j+=1
def fnormals(V,F):
    N=np.zeros_like(V)
    for f in F:
        p=V[list(f)];n=np.zeros(3)
        for a in range(1,len(f)-1):n+=np.cross(p[a]-p[0],p[a+1]-p[0])
        for a in f:N[a]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
GN=fnormals(HEAD,HF)
def proxy(V,N,k=.78):
    """calm shading: blend to a tall smooth ellipsoid on the face only"""
    e=(V-np.array([0,.012,1.475]))/np.array([.098,.108,.135])**2; e/=np.linalg.norm(e,axis=1,keepdims=True)
    w=k*ss(-.02,-.05,V[:,1])*ss(1.366,1.380,V[:,2]); o=lerp(N,e,w[:,None]); return o/np.linalg.norm(o,axis=1,keepdims=True)
HN=proxy(HEAD,GN); HN[J0:]=np.stack([np.sin(na)/.032,-np.cos(na)/.035,na*0],-1); HN[J0:]/=np.linalg.norm(HN[J0:],axis=1,keepdims=True)

# ------------------------------------------------------------------ 4. ears (rings from scalp to concha)
def ear(s):
    n=12;a=np.arange(n)*2*np.pi/n
    oy=.0150*np.cos(a)*(1+.18*np.sin(a)); oz=.0250*np.sin(a); oy*=np.where(np.sin(a)<0,1-.38*abs(np.sin(a)),1)
    spec=[(.72,-.0060),(.90,.0040),(1.0,.0095),(.90,.0118),(.68,.0066),(.34,.0046)]
    V=[];T=[]
    for k,(f,o) in enumerate(spec):
        for i in range(n):
            y=oy[i]*f;z=oz[i]*f; out=o+ .0045*(y/.015)*(k>0)+.0012*(z/.026)
            V.append((s*(.0850+out),.0235+y+.0030*(z/.026),1.4400+z)); T.append((.5+y/.034,.5+z/.058))
    V.append((s*(.0850+.0040),.0235,1.4400));T.append((.5,.5)); V=np.array(V)
    F=[]
    for k in range(len(spec)-1):
        for i in range(n):
            j=(i+1)%n;q=(k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i);F.append(q if s>0 else q[::-1])
    k=(len(spec)-1)*n
    for i in range(n):
        q=(k+i,k+(i+1)%n,len(V)-1);F.append(q if s>0 else q[::-1])
    return V,np.array(T),F

# ------------------------------------------------------------------ 5. eyes, lashes, brows, mouth interior
# atlas rectangles in a 2048 square: x0,y0,x1,y1 (top-left origin)
AT=2048;RECT=dict(white=(8,8,1016,760),mouth=(1032,8,2040,760),lash=(8,776,2040,1288),low=(8,1304,1016,1528),brow=(8,1544,1016,1784),glint=(1032,1304,1768,2040),lip=(8,1800,1016,2040))
def auv(name,u,v):
    x0,y0,x1,y1=RECT[name];return np.stack([(x0+u*(x1-x0))/AT,1-(y1-v*(y1-y0))/AT],-1)
class Part:
    def __init__(s):s.V={k:[]for k in VAR};s.N=[];s.UV=[];s.F=[];s.n=0
    def add(s,V,N,UV,F):
        for k in VAR:s.V[k].append(V.get(k,V.get(k.split('__')[0],V['Basis'])))
        s.N.append(N);s.UV.append(UV);s.F+=[tuple(i+s.n for i in f)for f in F];s.n+=len(UV)
def gridF(r,c): return [(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j)for i in range(r-1)for j in range(c-1)]
def orient(V,F):
    o=[]
    for f in F:
        p=V[list(f)];n=np.cross(p[1]-p[0],p[2]-p[0]); o.append(f if n[1]<=0 else f[::-1])
    return o
def eyeplane(x,z):
    """curved plane the eyeballs sit on: the skin surface itself, so offsets are true depths"""
    return front(x,z)[0][...,1]+(.0012 if JAW<0 else 0)   # a little deeper under the slim jaw, clear of closed lids
def disc(s,cx,cz,rx,rz,dep,bowl,rings,seg):
    V=[];T=[];sx=s*cx
    for k in range(rings+1):
        f=k/rings
        for i in range(seg if k else 1):
            a=2*np.pi*i/seg;V.append((sx+rx*f*np.cos(a),cz+rz*f*np.sin(a),f));T.append((.5+.5*f*np.cos(a),.5+.5*f*np.sin(a)))
    V=np.array(V); y=eyeplane(V[:,0],V[:,1])+dep+bowl*(1-V[:,2]**2)
    P=np.stack([V[:,0],y,V[:,1]],-1);F=[]
    idx=lambda k,i:0 if k==0 else 1+(k-1)*seg+i%seg
    for i in range(seg):
        F.append((0,idx(1,i),idx(1,i+1)))
        for k in range(1,rings):F.append((idx(k,i),idx(k+1,i),idx(k+1,i+1),idx(k,i+1)))
    return P,np.array(T),orient(P,F)
DET=Part();IRI=Part()
flat=lambda V:np.tile([0,-1.,0],(len(V),1))
IX,IZ,IRX,IRZ=ECX-.0006,ECZ+.0012,.0196,.0226
WH=.0250
def byage(f):
    o={}
    for k in('Basis','age_young','age_mature','jaw_min','jaw_max'):
        g=setage(k);o[k]=f(g)
    setage('Basis');return o
for s in(1,-1):   # whites and iris bowls
    X,Z=np.meshgrid(np.linspace(-1,1,7),np.linspace(-1,1,5));k=np.sqrt(np.clip(1-.30*(X**2)*(Z**2),0,1))
    def f(g):
        x=s*(ECX+X*k*EA*1.12*g['w']);z=ECZ+Z*k*WH*max(g['h'],1)+g['dz'];return np.stack([x,eyeplane(x,z)+.0048,z],-1).reshape(-1,3)
    V=byage(f);DET.add(V,flat(V['Basis']),auv('white',(.5+X*k/2).ravel(),(.5+Z*k/2).ravel()),orient(V['Basis'],gridF(5,7)))
    _,T,F=disc(s,IX,IZ,IRX,IRZ,.0030,.0013,2,32);V=byage(lambda g:disc(s,IX,IZ+g['dz'],IRX*g['i'],IRZ*g['i'],.0030,.0013,2,32)[0]);IRI.add(V,flat(T),T,F)
# mouth interior: static cup behind the lips, sized for joy
mw,mz0,mz1=.0285,MZ-.0225,MZ+.0110;X,Z=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,6));X=X*lerp(.66,1,ss(0,.55,Z));x=X*mw;z=lerp(mz0,mz1,Z)
yy=front(x.ravel(),z.ravel())[0][:,1].reshape(x.shape)+.0062+.006*(1-X**2)*np.sin(np.pi*np.clip(Z*.9,0,1))
V=np.stack([x,yy,z],-1).reshape(-1,3);DET.add({'Basis':V},flat(V),auv('mouth',(X/2+.5).ravel(),Z.ravel()),orient(V,gridF(6,9)))
for s in(1,-1):   # limbal ring + highlight card, in front of the iris
    _,T,F=disc(s,IX,IZ,IRX*1.10,IRZ*1.08,.0017,0,2,24);V=byage(lambda g:disc(s,IX,IZ+g['dz'],IRX*1.10*g['i'],IRZ*1.08*g['i'],.0017,0,2,24)[0]);DET.add(V,flat(T),auv('glint',T[:,0],T[:,1]),F)
# lash strips follow the real lid rim of every variant
def rimcurve(H,nm,upper):
    s=1 if nm=='eyeL'else -1
    ids=RIM[nm];B=HEAD[ids];phi=np.arctan2(B[:,2]-(EYE['z0']+EYE['tilt']*(s*B[:,0]-ECX)/EA),s*B[:,0]-ECX)
    sel=np.where(phi>-.02 if upper else(phi<.55)|(phi>np.pi-.02))[0]
    o=sel[np.argsort(-phi[sel] if upper else np.where(phi[sel]>1,phi[sel]-2*np.pi,phi[sel]))]   # inner -> outer
    return H[ids][o].copy(),B[o],s
def resample(q,q0,t):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q0[:,[0,2]],axis=0),axis=1))];d/=d[-1]
    return np.stack([np.interp(t,d,q[:,i])for i in range(3)],-1)
def smooth(c,n=2):
    for _ in range(n):c=np.vstack([c[:1],.25*c[:-2]+.5*c[1:-1]+.25*c[2:],c[-1:]])
    return c
def strip(H,nm,upper,closed):
    q,q0,s=rimcurve(H,nm,upper);nt=25 if upper else 17;t=np.linspace(0,1,nt);c=smooth(resample(q,q0,t*(.80 if upper and not closed else 1)))
    if upper:   # short soft outer corner, slightly drooping
        tip=np.array({None:[s*.0062,.0030,-.0062],'joy':[s*.0036,.0018,-.0026],'blink':[s*.0042,.0016,.0004]}[closed])
        v0=(c[-1]-c[-3])*1.5;n_=6   # smooth curve from the rim direction to the tip
        c=np.vstack([c]+[c[-1:]+v0*(k*(1-k)**2)+tip*(k*k*(3-2*k)*.6+k*.4)for k in(np.arange(1,n_+1)/n_)]);t=np.linspace(0,1,len(c))
    tan=np.gradient(c[:,[0,2]],axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True)+1e-12
    nr=np.stack([-tan[:,1],tan[:,0]],-1)*s; nr=smooth(nr,4)
    if upper:
        # outer corner lash fans up-and-out instead of following the vertical rim
        k=ss(.55,.95,t)[:,None];nr=lerp(nr,np.array([s*.50,.86]),k*.8)
        if closed=='joy':nr=lerp(nr,np.array([s*.35,.9]),.5*ss(.6,1,t)[:,None])
    R=[]
    if upper:
        th=(.0032+.0056*ss(0,.45,t)+.0018*ss(.55,.9,t))*(.78 if closed else 1)
        levels=[(-.30,.0016),(.12,-.0010),(.55,-.0024),(1.,-.0036)]
    else:
        th=np.full(len(t),.0042)*(.35 if closed else 1);levels=[(.35,.0010),(-.15,-.0006),(-.75,-.0012)]
    for f,o in levels:
        x=c[:,0]+nr[:,0]*th*f;z=c[:,2]+nr[:,1]*th*f
        y=np.minimum(front(x,z)[0][:,1],c[:,1]+.0012)+o*(.75+.5*ss(.3,1,t))-.0006
        if f<0 and upper:y=c[:,1]-.0006
        R.append(np.stack([x,y,z],-1))
    T=np.stack([np.tile(t,len(levels)),np.repeat(np.linspace(0,1,len(levels)) if upper else np.linspace(1,0,len(levels)),len(t))],-1)
    return np.vstack(R),T,(len(levels),len(t))
V={}   # lower-lip light: a small strip under the lip line that follows every mouth shape
for k,a_ in VAR.items():
    setage(k);ids=[i for i in RIM['mouth']];H=HV[k][ids];B=HEAD[ids];lo=np.array([p[1]for p in zip(ids,TAGPHI)])<.02
    q=H[lo][np.argsort(B[lo][:,0])];d=np.linspace(-1,1,11);x0=q[:,0];c=np.interp(d*x0.max()*.86,x0,q[:,2]);x=d*x0.max()*.86;R=[]
    for f in(.0002,.0022,.0046):
        z=c-f*(1-.45*d*d);y=np.minimum(front(x,z,a_.get('jaw',0.))[0][:,1],front(x,z+a_.get('drop',0.),a_.get('jaw',0.))[0][:,1])-.0008;R.append(np.stack([x,y,z],-1))
    V[k]=np.vstack(R)
setage('Basis');t=np.linspace(0,1,11);DET.add(V,flat(V['Basis']),auv('lip',np.tile(t,3),np.repeat([1,.5,0],11)),orient(V['Basis'],gridF(3,11)))
for upper in(False,True):
    for nm in('eyeL','eyeR'):
        V={}
        for k,a in VAR.items():
            setage(k);m_=a.get(nm,'open');V[k],T,sh=strip(HV[k],nm,upper,m_ if m_ in('blink','joy') else None)
        setage('Basis');DET.add(V,flat(T),auv('lash'if upper else'low',T[:,0],T[:,1]),orient(V['Basis'],gridF(*sh)))
for s in(1,-1):
    V={}
    for k in VAR:
        setage(k);t=np.linspace(0,1,8);up=AG[AGE]['brow']+{'joy':.0030,'smile':.0012}.get(k.split('__')[-1],0)-(.0012 if k.split('__')[-1]==('blink_L'if s>0 else'blink_R')else 0)
        x=s*(.0265+.0410*t);zc=1.4930+.0050*np.sin(np.pi*t*.86)-.0026*t+up;R=[]
        for f in(-1,0,1):
            z=zc+f*.0034;q=front(x,z)[0];q[:,1]-=.0011+.0006*(f==0);R.append(q)
        V[k]=np.vstack(R)
    setage('Basis')
    if s>0:NB=DET.n   # brows: last in the face mesh, hair-tinted through vertex blue 0
    T=np.stack([np.tile(t,3),np.repeat([0,.5,1],8)],-1);DET.add(V,flat(T),auv('brow',T[:,0],T[:,1]),orient(V['Basis'],gridF(3,8)))

# ------------------------------------------------------------------ 6. painting
def fu(th):  # azimuth -> u, most texels on the front
    a=np.degrees(np.abs(th));return .5+np.sign(th)*np.where(a<75,a/75*.40,.40+(a-75)/105*.095)
def fui(u):
    d=np.abs(u-.5);return np.sign(u-.5)*np.radians(np.where(d<.40,d/.40*75,75+(d-.40)/.095*105))
VK=np.array([0,4.5,11.2,14]);VU=np.array([.99,.90,.16,.10])   # row -> v
fv=lambda v:np.interp(v,VK,VU)
EARR=[(.02,.005,.12,.09),(.14,.005,.24,.09)]
def taper_line(x,z,cx,cz,w0,soft,prof):
    val=np.zeros(x.shape);n=len(cx)
    for i in range(n-1):
        ax,az,bx,bz=cx[i],cz[i],cx[i+1],cz[i+1];ux,uz=bx-ax,bz-az;L=ux*ux+uz*uz+1e-15
        k=np.clip(((x-ax)*ux+(z-az)*uz)/L,0,1);d=np.hypot(x-ax-k*ux,z-az-k*uz);t=(i+k)/(n-1)
        a=1-ss(0,1,(d-w0*prof(t))/soft);val=np.maximum(val,a*np.clip(prof(t)*1.5,0,1))
    return val
def linedist(x,z,cx,cz):
    d=np.full(x.shape,9.)
    for i in range(len(cx)-1):
        ux,uz=cx[i+1]-cx[i],cz[i+1]-cz[i];L=ux*ux+uz*uz+1e-15
        k=np.clip(((x-cx[i])*ux+(z-cz[i])*uz)/L,0,1);d=np.minimum(d,np.hypot(x-cx[i]-k*ux,z-cz[i]-k*uz))
    return d
def inside(x,z,cx,cz):
    o=np.zeros(x.shape,bool)
    for i in range(len(cx)-1):
        if cz[i]!=cz[i+1]:o^=((cz[i]>z)!=(cz[i+1]>z))&(x<(cx[i+1]-cx[i])*(z-cz[i])/(cz[i+1]-cz[i])+cx[i])
    return o
def paint_face(N=2048):
    v,u=np.mgrid[0:N,0:N];u=(u+.5)/N;v=1-(v+.5)/N
    th=fui(u);rv=np.interp(v,VU[::-1],VK[::-1]);B=base(th,rv);x,z=B[...,0],B[...,2];ax=abs(x);fr=ss(1.40,1.10,abs(th))
    I=np.ones((N,N,3))
    def mul(a,c):
        nonlocal I;I=I*(1-a[...,None]*(1-np.array(c)))
    # form tint: cheek sides, jaw edge and temples deepen softly
    mul(.35*ss(.80,1.40,abs(th))*(1-ss(9,11,rv)),(1,.89,.90))
    mul(.36*ss(9.6,11.0,rv)*(1-ss(12.6,13.6,rv)),(1,.89,.90))
    mul(.40*ss(10.8,12.0,rv)*(1-ss(12.5,13.7,rv)),(.985,.83,.85))
    # soft shadow the fringe throws on the forehead
    mul(.50*ss(1.468,1.505,z)*fr,(.985,.85,.86))
    # blush: large soft cloud low on the cheek under the outer half of the eye
    bx,bz=(ax-.0560),(z-1.4245)
    rx_,rz_=eye_rim(np.linspace(0,2*np.pi,73),'open');bf=lerp(.40,1,ss(0,.0050,linedist(ax,z,rx_,rz_)))   # paler at the lid, so a closing lid does not pull a bar of colour up
    mul(bf*.42*np.exp(-.5*((bx/.0150)**2+(bz/.0080)**2))*fr,(1,.72,.78))
    mul(bf*.07*np.exp(-.5*((bx/.0085)**2+((bz-.001)/.0050)**2))*fr,(1,.72,.78))
    # nose: under-shade and a tiny accent
    mul(.34*np.exp(-.5*((x/.0040)**2+((z-NOSE_Z+.0050)/.0022)**2)),(.99,.74,.72))
    mul(.50*np.exp(-.5*(((x+.0006)/.0015)**2+((z-NOSE_Z+.0040)/.0008)**2)),(.93,.58,.55))
    R=np.linspace(0,2*np.pi,73)
    for s in(1,-1):
        m=(s*x>.014)&(s*x<.090)&(z>1.415)&(z<1.505)&(fr>0);X=s*x[m];Z=z[m]
        ex,ez=eye_rim(R,'open');ins=inside(X,Z,ex,ez)
        dd=np.where(ins,0,linedist(X,Z,ex,ez));up=ss(1.446,1.458,Z);a=np.zeros(x.shape)
        a[m]=.40*np.exp(-(dd/.0040)**2)*lerp(.50,1,up);mul(a,(.97,.72,.70))
        a[:]=0;a[m]=.70*np.exp(-(dd/.0009)**2)*lerp(.45,1,up);mul(a,(.80,.50,.48))
        # lid crease
        ph=np.linspace(np.pi*.86,np.pi*.16,30);cx,cz=eye_rim(ph,'open');cx=ECX+(cx-ECX)*1.03;cz=cz+.0074+.0008*np.cos(ph)
        a[:]=0;a[m]=.05*taper_line(X,Z,cx,cz,.00030,.00042,lambda t:np.sin(np.pi*np.clip(t*.94+.03,0,1))**.7);mul(a,(.82,.53,.49))
        a[:]=0;a[m]=.05*taper_line(X,Z,cx,cz-.0014,.0008,.0026,lambda t:np.sin(np.pi*t)**.6);mul(a,(1,.78,.76))
    # mouth: light lip tint and a thin line
    mul(.24*np.exp(-.5*((x/.0070)**2+((z-MZ+.0035)/.0021)**2)),(1,.68,.68))
    mul(.12*np.exp(-.5*((x/.0062)**2+((z-MZ-.0018)/.0015)**2)),(1,.72,.72))
    ph=np.linspace(np.pi,0,41);cx,cz=mouth_rim(ph,'open');m=(ax<.02)&(abs(z-MZ)<.01)&(fr>0);a=np.zeros(x.shape)
    a[m]=.92*taper_line(x[m],z[m],cx,cz,.00052,.00034,lambda t:.15+.85*np.sin(np.pi*t)**.6);mul(a,(.84,.46,.44))
    mul(.14*np.exp(-.5*((x/.0060)**2+((z-MZ+.0095)/.0016)**2)),(1,.82,.80))
    for x0,y0,x1,y1 in EARR:
        m=(u>x0-.004)&(u<x1+.004)&(v>y0-.004)&(v<y1+.004);U=(u-x0)/(x1-x0)*2-1;Vv=(v-y0)/(y1-y0)*2-1
        r=np.hypot(U,Vv);I[m]=np.array([1,.972,.962])
        mul(np.where(m,.75*(1-ss(.35,.80,r)),0),(1,.82,.82));mul(np.where(m,.35*np.exp(-((r-.68)/.07)**2),0),(.95,.66,.64))
    k=ss(12.4,13.4,rv)*(v>.095)
    I=lerp(I,np.array([1.,.992,.992]),k[...,None])   # exact body skin value at the neck joint
    I=I+(rng.normal(0,.0022,I.shape[:2])*(1-k))[...,None]
    Image.fromarray((np.clip(I,0,1)*255+.5).astype('uint8')).save(W+'/face_tex.jpg',quality=93,subsampling=0)
def paint_iris(N=1024):
    """neutral painting, tinted by material colour; slight hue play survives the tint"""
    v,u=np.mgrid[0:N,0:N];X=(u+.5)/N*2-1;Y=1-(v+.5)/N*2;r=np.hypot(X,Y);a=np.arctan2(Y,X)
    g=lerp(1.,.40,ss(-.50,.45,Y));I=np.stack([g*lerp(.84,.88,ss(-.5,.5,Y)),g*1.0,g*.98],-1)
    def mix(c,k):
        nonlocal I;k=np.clip(k,0,1)[...,None];I=I*(1-k)+np.array(c)*k
    f=np.zeros_like(r)
    for n_,am in((38,.5),(61,.35),(97,.25)):f+=am*np.sin(a*n_+rng.uniform(0,6)+2.2*np.sin(a*5+n_))
    I*=(1+.085*f*ss(.30,.55,r)*ss(.96,.75,r))[...,None]
    mix((1,1,.97),.62*np.exp(-.5*((r-.66)/.15)**2)*ss(.05,-.60,Y))
    mix((1.,1.,1.),.20*ss(.05,-.9,Y)*ss(.95,.7,r))
    mix((1,1,1),.42*np.clip(np.cos(a*13+.4),0,1)**2*np.exp(-.5*((r-.58)/.12)**2)*ss(.15,-.35,Y))
    mix((.24,.20,.36),.80*ss(.05,.90,Y))
    pr=np.hypot(X/.27,(Y-.02)/.31);mix((.19,.17,.30),.80*(1-ss(.82,1.10,pr)));mix((.30,.28,.40),.45*np.exp(-((pr-1.12)/.28)**2))
    mix((.26,.23,.38),.85*ss(.86,.97,r)*lerp(.65,1,ss(-.6,.3,Y)))
    I*=(lerp(1.22,.52,ss(-.30,.55,Y))*lerp(1,.42,ss(.80,.95,r)))[...,None]   # deep under the lid, bright below, dark rim
    Image.fromarray((np.clip(I,0,1)*255+.5).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)).save(W+'/iris_tex.jpg',quality=93,subsampling=0)
def paint_atlas():
    A=np.zeros((AT,AT,4))
    def uvgrid(n):
        x0,y0,x1,y1=RECT[n];Y,X=np.mgrid[y0-7:y1+7,x0-7:x1+7];return (slice(y0-7,y1+7),slice(x0-7,x1+7)),(X+.5-x0)/(x1-x0),1-(Y+.5-y0)/(y1-y0)
    # white with lash shade
    sl,u,v=uvgrid('white');X=(u-.5)*2;Z=(v-.5)*2;zz=ECZ+Z*WH
    c=np.ones(u.shape+(3,))*np.array([.995,.985,.995])
    def sh(a,k):
        nonlocal c;c=c*(1-a[...,None]*(1-np.array(k)))
    sh(ss(1.459,1.476,zz+.006*abs(X)**2),(.74,.72,.85));sh(.5*ss(.60,1.0,abs(X)),(.95,.84,.88));sh(.5*ss(1.442,1.430,zz),(.98,.86,.88))
    A[sl][...,:3]=c;A[sl][...,3]=1
    # mouth: dark warm cavity, tongue, teeth strip
    sl,u,v=uvgrid('mouth');xx=(u-.5)*2*mw;zz=lerp(mz0,mz1,v)-MZ+1.3990
    c=lerp(np.array([.76,.32,.36]),np.array([.52,.18,.24]),ss(1.383,1.400,zz)[...,None])
    t=1-ss(.90,1.06,np.hypot(xx/.0130,(zz-1.3805)/.0100));c=lerp(c,lerp(np.array([.97,.60,.61]),np.array([.88,.46,.50]),ss(1.380,1.391,zz)[...,None]),t[...,None])
    c=lerp(c,np.array([.80,.38,.43]),(.45*np.exp(-(xx/.0009)**2)*ss(1.3905,1.384,zz)*t)[...,None])
    te=ss(1.4003,1.4011,zz-.0011*(xx/.015)**2)*(1-ss(.0258,.0270,abs(xx)));c=lerp(c,np.array([1.,.975,.965]),te[...,None])
    c=lerp(c,np.array([.86,.70,.74]),(te*.5*ss(1.4022,1.4050,zz))[...,None])
    A[sl][...,:3]=c;A[sl][...,3]=1
    # lash painting, supersampled polygons
    def canvas(n,k=2):x0,y0,x1,y1=RECT[n];w,h=(x1-x0)*k,(y1-y0)*k;im=Image.new('L',(w,h),0);return im,ImageDraw.Draw(im),w,h
    im,d,w,h=canvas('lash')
    t=np.linspace(0,1,200);lo=.10+.03*ss(.80,1,t);hi=.15+.42*ss(0,.26,t)+.14*ss(.30,.58,t)-.58*ss(.64,1.0,t)
    d.polygon([(a*w,(1-b)*h)for a,b in zip(t,lo)]+[(a*w,(1-b)*h)for a,b in zip(t[::-1],np.maximum(hi,lo+.01)[::-1])],fill=255)
    def spike(x0,wd,tipx,tipy,by):
        B=[((x0+(tipx-x0)*q**1.5,by+(tipy-by)*q),wd*(1-q)**.85)for q in np.linspace(0,1,14)]
        d.polygon([((c[0]-k)*w,(1-c[1])*h)for c,k in B]+[((c[0]+k)*w,(1-c[1])*h)for c,k in B[::-1]],fill=255)
    for p in((.52,.030,.600,.84),(.66,.032,.765,.84)): spike(*p,.30)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(5)).resize((w//2,h//2),Image.LANCZOS))/255.
    sl,u,v=uvgrid('lash');a=np.pad(a,7,mode='edge')*ss(.0,.07,u)
    c=lerp(np.array([.19,.105,.12]),np.array([.46,.26,.24]),(ss(.30,.85,v)*.75)[...,None]);c=lerp(c,np.array([.52,.29,.27]),(.65*ss(.22,.0,u))[...,None]);c=lerp(c,np.array([.48,.25,.25]),(.45*ss(.80,1,u))[...,None])
    # soft skin-light halo round the strokes: invisible on fair skin, separates the lashes on deep skin
    if 'halo':
        b=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(26));h=np.clip(np.asarray(b)/255.*1.9,0,1)
        h=.42*h*ss(0,.10,u)*ss(1,.94,u)*ss(0,.06,v)*ss(1,.86,v);q=a+h*(1-a);c=(c*a[...,None]+np.array([1,.86,.80])*(h*(1-a))[...,None])/np.maximum(q,1e-4)[...,None];a=q
    A[sl][...,:3]=c;A[sl][...,3]=a
    # lower lip light
    sl,u,v=uvgrid('lip');A[sl][...,:3]=[1,.80,.76];A[sl][...,3]=.50*np.clip(1-abs(2*u-1)**2.4,0,1)*ss(0,.55,v)*ss(1,.72,v)
    # lower lash: thin line, few short hairs toward the outer corner
    im,d,w,h=canvas('low');t=np.linspace(0,1,100);ce=.66;hw=.016+.060*ss(.25,.9,t)
    d.polygon([(a*w,(1-ce-b)*h)for a,b in zip(t,hw)]+[(a*w,(1-ce+b)*h)for a,b in zip(t[::-1],hw[::-1])],fill=255)
    for x0,l in((.60,.18),(.71,.25),(.81,.30)):spike(x0,.012,x0+.035,ce-l,ce)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(5)).resize((w//2,h//2),Image.LANCZOS))/255.
    sl,u,v=uvgrid('low');A[sl][...,:3]=np.array([.52,.29,.28]);A[sl][...,3]=np.pad(a,7,mode='edge')*lerp(.35,.95,ss(.10,.70,u))*ss(0,.05,u)*(1-ss(.97,1,u))
    # brow: soft honey brown, multiplied by the hair tint (white for the default painted hair)
    sl,u,v=uvgrid('brow');pr=.30*ss(-.02,.16,u)*(1-.72*ss(.35,1,u))*ss(1.0,.97,u)
    hairs=.5+.5*np.sin((u*95+(v-.5)*5)+1.2*np.sin(u*31));A[sl][...,:3]=(.90+.10*hairs)[...,None]*np.array([.80,.58,.46]);A[sl][...,3]=(1-ss(0,1,(abs(v-.5)-pr*.62)/(pr*.38+.05)))*lerp(.40,.68,ss(0,.35,u))*ss(0,.04,pr)
    # limbal softener, upper shade and highlights
    sl,u,v=uvgrid('glint');X=(u-.5)*2*1.10;Y=(v-.5)*2*1.08;r=np.hypot(X,Y);c=np.ones(u.shape+(3,))*np.array([.20,.17,.30]);a=.55*np.exp(-((r-.985)/.045)**2)*lerp(.40,1,ss(-.7,.3,Y))
    def over(col,k):
        nonlocal c,a;o=k+a*(1-k);c=(np.array(col)*k[...,None]+c*(a*(1-k))[...,None])/np.maximum(o,1e-6)[...,None];a=o
    over((.18,.14,.28),.42*ss(.25,.85,Y)*ss(1.02,.95,r))
    def e(cx,cy,rx,ry,ro=0,soft=.10):
        dx,dy=X-cx,Y-cy;return 1-ss(1-soft,1+soft,np.hypot((dx*np.cos(ro)+dy*np.sin(ro))/rx,(-dx*np.sin(ro)+dy*np.cos(ro))/ry))
    over((.80,.90,1.),.28*e(-.36,.34,.42,.36,.3,.5));over((1,1,1),.98*e(-.38,.36,.27,.29,.35))
    over((1,1,1),.92*e(.38,-.40,.115,.115));over((1,1,1),.70*e(-.13,.08,.055,.055));over((.93,1,1),.45*e(.06,-.62,.50,.20,0,.5))
    # soft skin-light halo round the strokes: invisible on fair skin, separates the lashes on deep skin
    if 'halo':
        b=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(26));h=np.clip(np.asarray(b)/255.*1.9,0,1)
        h=.42*h*ss(0,.10,u)*ss(1,.94,u)*ss(0,.06,v)*ss(1,.86,v);q=a+h*(1-a);c=(c*a[...,None]+np.array([1,.86,.80])*(h*(1-a))[...,None])/np.maximum(q,1e-4)[...,None];a=q
    A[sl][...,:3]=c;A[sl][...,3]=a
    # lower lip light
    sl,u,v=uvgrid('lip');A[sl][...,:3]=[1,.80,.76];A[sl][...,3]=.50*np.clip(1-abs(2*u-1)**2.4,0,1)*ss(0,.55,v)*ss(1,.72,v)
    Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8')).save(W+'/eye_tex.png',optimize=True)
if not CLAY: paint_face();paint_iris();paint_atlas()

# ------------------------------------------------------------------ 7. Blender objects
bpy.ops.wm.read_factory_settings(use_empty=True)
arm=bpy.data.armatures.new('Luna_rig');ao=bpy.data.objects.new('Luna_rig',arm);bpy.context.scene.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao
bpy.ops.object.mode_set(mode='EDIT')
b=arm.edit_bones.new('neck');b.head=(0,.016,1.2847);b.tail=(0,.010,1.365);h_=arm.edit_bones.new('head');h_.head=(0,.010,1.365);h_.tail=(0,.010,1.5);h_.parent=b
bpy.ops.object.mode_set(mode='OBJECT')
def material(n,img,col,blend,**props):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.9
    for k,v in props.items():m[k]=v
    if CLAY:p.inputs['Base Color'].default_value=(*col,1);return m
    t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);t.extension='EXTEND'
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*col,1)
    nt.links.new(t.outputs['Color'],mx.inputs[6]);nt.links.new(mx.outputs[2],p.inputs['Base Color'])
    if blend:nt.links.new(t.outputs['Alpha'],p.inputs['Alpha']);m.surface_render_method='BLENDED'
    return m
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(0,2,4))
def make(name,VV,N,loopuv,F,mat,weights=None):
    me=bpy.data.meshes.new(name);me.from_pydata(VV['Basis'].tolist(),[],F);me.update();uv=me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',np.array([loopuv(f,v)for f in F for v in f]).ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(F));me.normals_split_custom_set_from_vertices(N.tolist())
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat)
    o.shape_key_add(name='Basis')
    VV={k:(v if'__'not in k else v-VV[k.split('__')[0]]-VV[k.split('__')[1]]+2*VV['Basis'])for k,v in VV.items()}
    for k in VAR:
        if k=='Basis' or abs(VV[k]-VV['Basis']).max()<1e-7:continue
        sk=o.shape_key_add(name=k,from_mix=False);sk.data.foreach_set('co',VV[k].ravel())
    g=o.vertex_groups.new(name='head');g2=o.vertex_groups.new(name='neck')
    w=weights if weights is not None else np.ones(len(N))
    for i,a in enumerate(w):
        if a>.001:g.add([i],float(a),'REPLACE')
        if a<.999:g2.add([i],float(1-a),'REPLACE')
    md=o.modifiers.new('rig','ARMATURE');md.object=ao;o.parent=ao
    return o
EV=[ear(1),ear(-1)];VV={};off=NH;F=list(HF);N=[HN];UV=[np.stack([fu(S1[:,0]),fv(S1[:,1])],-1)]
for k in VAR:VV[k]=np.vstack([HV[k]]+[e[0] for e in EV])
for e,(x0,y0,x1,y1) in zip(EV,EARR):
    F+=[tuple(i+off for i in f)for f in e[2]];off+=len(e[0]);n=fnormals(e[0],e[2]);N.append(n);UV.append(np.stack([x0+e[1][:,0]*(x1-x0),y0+e[1][:,1]*(y1-y0)],-1))
UV=np.vstack(UV);N=np.vstack(N);Vb=VV['Basis'];side={}
def uvface(f,v):
    if v<NH and abs(UV[v,0]-.5)>.485:
        if f not in side:side[f]=np.sign(np.mean([Vb[i,0]for i in f])+1e-9)
        return(.5+side[f]*abs(UV[v,0]-.5),UV[v,1])
    return UV[v]
wh=ss(1.349,1.385,Vb[:,2]+.25*np.clip(Vb[:,1]*-1-.03,0,1));wh[J0:NH]=0;wh[NH:]=1
SK=make('face',VV,N,uvface,F,material('skin_face',W+'/face_tex.jpg',lin('ffe3d6'),0),wh)
VC=np.ones((len(Vb),4))
for nm in RIM:
    VC[RIM[nm],0]=0
ca=SK.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
# no line on the lid and lip rims; soft shade under the chin
VC[:,1]=np.where((Vb[:,2]<1.385)&(Vb[:,1]>-.068),lerp(1,.62,ss(-.068,-.050,Vb[:,1])*ss(1.349,1.362,Vb[:,2])*ss(1.386,1.378,Vb[:,2])),1);VC[NH:,1]=1
# the line fades out on the neck and under the jaw (the body skin has none)
VC[:NH,0]*=np.where(Vb[:NH,1]>-.058,ss(1.366,1.380,Vb[:NH,2]),1)
ca.data.foreach_set('color',VC.ravel());SK.data.color_attributes.active_color=ca
def fin(p,name,mat):
    u=np.vstack(p.UV);return make(name,{k:np.vstack(a)for k,a in p.V.items()},np.vstack(p.N),lambda f,v:u[v],p.F,mat)
a=fin(IRI,'eye_iris',material('iris',W+'/iris_tex.jpg',lin('8cc0ff'),0))
b=fin(DET,'eye_detail',material('face',W+'/eye_tex.png',(1,1,1),1))
n_=len(b.data.vertices);VC=np.ones((n_,4));VC[:,0]=0;VC[NB:,2]=0;ca=b.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',VC.ravel());b.data.color_attributes.active_color=ca
OB=[SK,a,b];tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons);print('TRIS',{o.name:tri(o)for o in OB},sum(map(tri,OB)))
me=SK.data;bad=sum(1 for p in me.polygons if all(v<J0 for v in p.vertices) and np.dot(p.normal,np.mean([HN[v]for v in p.vertices],0))<-.3);print('flipped',bad,'nan',np.isnan(HEAD).any())
bpy.ops.wm.save_as_mainfile(filepath=OUT+('/work/clay.blend'if CLAY else'/face.blend'),compress=True)
g=OUT+('/work/clay.glb'if CLAY else'/face.glb')
bpy.ops.export_scene.gltf(filepath=g,export_format='GLB',export_morph=True,export_morph_normal=False,export_yup=True,export_skins=True,export_animations=False,export_extras=True,export_vertex_color='ACTIVE');print('GLB',os.path.getsize(g)//1024,'KB')
