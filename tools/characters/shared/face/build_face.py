"""Face: cage -> Catmull-Clark -> features -> painting -> face.blend / face.glb.
Shapes and drawings live in design.py. Files read: only the textures painted
into work/ in the same run.  Options: --clay  --hl N (default highlight cell)  --nopaint (reuse work/face_tex.jpg)"""
import bpy, numpy as np, sys, os
from scipy.interpolate import CubicSpline
from scipy import sparse
from PIL import Image
OUT=os.path.dirname(os.path.abspath(__file__)); W=OUT+'/work'; os.makedirs(W,exist_ok=True); sys.path.insert(0,OUT)
import design as D
CLAY='--clay' in sys.argv
opt=lambda n,d:sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
HLCELL=int(opt('--hl','0')); NAME=opt('--name','face')
rng=np.random.default_rng(7)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
G=lambda x,s:np.exp(-.5*(np.asarray(x)/s)**2)
lerp=lambda a,b,t:a+(b-a)*t
mm=1e-3

# ------------------------------------------------------------------ 0. front construction
# U = head height / 12. Eye opening, iris and lash shapes: design.py (millimetres, eye frame).
CHIN,CROWN=1.365,1.620;U=(CROWN-CHIN)/12;up=lambda k:CHIN+k*U
EYE_X=.0475          # eye centre from the middle; the gap between the eyes is about one eye width
EYE_Z0=1.4495        # height of the eye corners
NOSE_Z=up(2.65)      # nose close above the mouth
MOUTH_Z=up(1.55)     # mouth close to the chin
MOUTH_HW=.0100;SMILE_HW=.0150;JOY_HW=.0172;JOY_H=.0160
# ------------------------------------------------------------------ 1. head form
# ring rows, crown to neck joint: yFront,zFront, halfWidth,ySide,zSide, yBack,zBack, squareness
ROWS=np.array([
 [ .018,1.6200,.0000,.018,1.6200,.018,1.6200,2.0],
 [-.030,1.6115,.0470,.018,1.6115,.066,1.6110,2.0],
 [-.0590,1.5930,.0735,.018,1.5930,.093,1.5930,2.0],
 [-.0775,1.5670,.0900,.019,1.5670,.109,1.5660,2.05],
 [-.0865,1.5370,.0970,.020,1.5370,.117,1.5360,2.15],
 [-.0902,1.5080,.0980,.020,1.5080,.118,1.5060,2.35],
 [-.0895,1.4820,.0955,.020,1.4830,.114,1.4780,3.10],
 [-.0866,1.4540,.0922,.020,1.4560,.105,1.4540,3.35],
 [-.0882,1.4250,.0870,.020,1.4370,.091,1.4330,2.90],
 [-.0872,1.3975,.0800,.019,1.4200,.075,1.4150,2.58],
 [-.0815,1.3770,.0700,.018,1.4075,.061,1.4060,2.34],
 [-.0712,1.3652,.0600,.016,1.3975,.052,1.4000,2.10],
 [-.0450,1.3684,.0440,.013,1.3890,.048,1.3900,2.0],
 [-.0265,1.3655,.0335,.010,1.3715,.0455,1.3640,2.0],
 [-.0250,1.3450,.0320,.010,1.3450,.0450,1.3450,2.0]])
# age: -1 = 13 (age_young), 0 = 18 (base), 1 = 30 (age_mature)
# the back half of the lower rings narrows to the nape, so the jaw line can run up to the ear without a wide bowl behind it
BACK=CubicSpline(np.arange(15),[1,1,1,1,1,1,1,1,1,.96,.88,.71,.82,.97,1])
def aged(a):
    R=ROWS.copy();k=lambda *v:np.array([0]*(15-len(v)-3)+list(v)+[0]*3)
    if a<0:
        R[:,2]*=1+k(.010,.029,.050,.054,.030); R[:,0]+=k(0,0,.0006,.0020,.0026); R[:,4]-=k(0,.0008,.0028,.0030,.0010)
    if a>0:
        R[:,2]*=1-k(.012,.034,.054,.062,.048); R[:,1]-=k(0,0,.0026,.0066,.0076); R[:,4]-=k(0,0,.0010,.0042,.0056); R[:,0]-=k(0,0,.0004,.0012,.0016)
    return CubicSpline(np.arange(15),R)
SPLS={a:aged(a)for a in(-1,0,1)};AGE=0
# eye: dz, width, height, iris ; nose, chin relief ; brow dz
AG={-1:dict(dz=-.0062,w=1.07,h=1.09,i=1.09,nose=.45,chin=.4,brow=-.0052,mw=.86,bl=1.02),0:dict(dz=0,w=1,h=1,i=1,nose=1,chin=1,brow=0,mw=1,bl=1),1:dict(dz=.0056,w=.985,h=.77,i=.90,nose=1.4,chin=1.6,brow=.0032,mw=1.10,bl=.94)}
def base(th,v,jaw=0.):
    """analytic head: th azimuth (0 front, + = character left, +X), v row parameter"""
    th=np.asarray(th,float); v=np.asarray(v,float)
    yf,zf,w,ys,zs,yb,zb,n=np.moveaxis(SPLS[AGE](v),-1,0)
    w=w*(1+jaw*.085*np.exp(-.5*((v-9.6)/1.25)**2)); s,c=np.sin(th),np.cos(th)
    r=(np.abs(s)**n+np.abs(c)**n)**(-1/n)
    x=w*s*r*np.where(c>0,1,lerp(1,BACK(v),ss(0,.5,-c)))
    y=ys-np.where(c>0,ys-yf,yb-ys)*c*r
    k=np.where(c>0,abs(s)**lerp(1.95,2.10,ss(9.8,11,v)),s*s)      # the jaw line rises to the ear earlier than the cheek rings do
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
    nose=-.0138*g['nose']*G(x,.0060)*np.where(z>NOSE_Z,G(z-NOSE_Z,.0098),G(z-NOSE_Z,.0036))-.0026*g['nose']*G(x,.0040)*G(z-NOSE_Z-.0004,.0028)+.0013*G(x,.0075)*G(z-NOSE_Z+.0088,.0030)
    bridge=-.0010*G(x,.008)*G(z-1.442,.012)
    socket=.0030*G(ax-.034,.013)*G(z-1.458,.016)-.0008*G(ax-.060,.016)*G(z-1.462,.014)
    cheek=-.0012*G(ax-.060,.018)*G(z-1.434,.014)
    lips=-.0056*G(x,.011)*(G(z-MOUTH_Z-.0036,.0029)+.88*G(z-MOUTH_Z+.0048,.0030))
    under=.0046*(.45+.55*min(g['chin'],1))*G(x,.012)*G(z-MOUTH_Z+.0125,.0035)      # shallower on the young chin, or the dip overhangs and draws a line
    chin=-.0064*g['chin']*G(x,.013)*G(z-1.3750,.006)
    return nose+bridge+socket+cheek+lips+under+chin
JAW=0.   # jaw slider of the variant being built, so eyes, lashes and brows follow the reshaped skin
def front(x,z,jaw=None):
    jaw=JAW if jaw is None else jaw
    th,v=solve(x,z,jaw=jaw); p=base(th,v,jaw)
    return np.stack([x,p[...,1]+relief(x,z),z],-1),th,v


# ------------------------------------------------------------------ 2. feature outlines (front view, metres)
ECX=EYE_X;SHAPE='soft';S0=D.SHAPES['soft'];EA=S0['hw']*mm
ECZ=EYE_Z0+(S0['up']-S0['lo'])/2*mm      # middle of the opening: ages scale the eye about it
def eye_rim(phi,mode):
    x,z=D.rim(phi,D.SHAPES[SHAPE],mode);g=AG[AGE]
    return ECX+x*mm*g['w'],ECZ+(EYE_Z0+z*mm-ECZ)*g['h']+g['dz']
MZ=MOUTH_Z
def mouth_rim(phi,mode):
    x,z=mouth_rim0(phi,mode);return x*AG[AGE]['mw'],z
def mouth_rim0(phi,mode):
    c,s=np.cos(phi),np.sin(phi); t=np.sign(c)*abs(c)**.95; eps=.00010*s
    if mode=='joy':      # upper lip nearly straight with lifted corners, lower lip one round bowl
        zc=MZ+.0050
        return JOY_HW*c, zc+np.where(s>0,.0002+.0022*c*c,-JOY_H*abs(s)**1.10+.0016*c*c)
    if mode=='smile': return SMILE_HW*t, MZ-.0024+.0060*abs(t)**1.8+eps
    return MOUTH_HW*t, MZ-.0008+.0021*abs(t)**2+eps

# ------------------------------------------------------------------ 3. cage
deg=np.radians
COLS=[0,4.6,9.8,18,27,36.5,46,55.5,66,78,118,180]
NC=len(COLS); TH=[deg(c) for c in COLS]+[-deg(c) for c in COLS[-2:0:-1]]; NT=len(TH)
RV=[1,2.6,4.4,5.48,6.05,6.6,7.15,7.65,8.3,8.62,9.05,9.5,9.97,10.45,11.05,11.7,13]
# lattice blocks replaced by radial loops: eye rows 5..10 cols 2..8 ; mouth rows 11..14 cols -2..2
ER=(3,8); EC=(2,8); MR=(9,12); MC=3
def build_cage(mouth='open',eyeL='open',eyeR='open',jaw=0.,drop=0.,age=0,shape='soft'):
    global AGE,SHAPE;AGE=age;SHAPE=shape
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
# eye-shape options: morphs of the same mesh, with the same kind of correctives
for n_ in('droopy','upturned'):
    VAR['eye_'+n_]=dict(shape=n_)
    for e_ in('blink_L','blink_R','joy'):VAR['eye_'+n_+'__'+e_]=dict(VAR[e_],shape=n_)
# highlight options: morphs that swap which highlight card sits in front of the iris (section 5)
HLV=list(D.HL);HLORDER=[HLV[HLCELL]]+[k for k in HLV if k!=HLV[HLCELL]]
for k in HLORDER[1:]:VAR['hl_'+k]={}
def setage(k):
    global AGE,JAW,SHAPE;AGE=VAR[k].get('age',0);JAW=VAR[k].get('jaw',0.);SHAPE=VAR[k].get('shape','soft');return AG[AGE]
# neck joint ring, index 0 front, counter-clockwise from above, stitched to the head (52 -> 32)
na=np.arange(32)*2*np.pi/32
JOINT=np.stack([.032*np.sin(na),.010-.035*np.cos(na),np.full(32,1.345)],-1)
HV={k:np.vstack([M@build_cage(**v)[0],JOINT]) for k,v in VAR.items()}
AGE=0;SHAPE='soft';HEAD=HV['Basis']; NH=len(HEAD); J0=NH-32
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
    sd=ss(.55,1.25,abs(S1[:,0]));w=k*ss(-.02,-.05,V[:,1])*ss(lerp(11.0,12.6,sd),lerp(10.3,10.6,sd),S1[:,1]); o=lerp(N,e,w[:,None]); return o/np.linalg.norm(o,axis=1,keepdims=True)      # stops at the jaw edge (ring 11), which now rises to the ear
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
def ear_long(s,length=52,rise=30,back=34,out=14,width=1.,n=20):
    """pointed ear: the same rings, the upper half drawn out into a leaf towards (out, back, rise). length in mm from the ear's middle to the tip"""
    a=np.arange(n)*2*np.pi/n;h=np.maximum(0,np.sin(a));ax=np.array([out,back,rise],float);ax/=np.linalg.norm(ax);nr=np.array([1.,-.30,0]);nr-=ax*(nr@ax);nr/=np.linalg.norm(nr);sd=np.cross(nr,ax);sd=sd if sd[1]>0 else -sd
    lo=np.minimum(0,np.sin(a));wd=.0155*width*np.cos(a)*np.where(h>0,(1-h*.999)**.30*(1+.55*h),1-.38*abs(lo));T=[];V=[];C0=np.array([.0850,.0235,1.4400])
    spec=[(.72,-.0060,.16),(.93,.0020,.94),(1.0,.0075,1.),(.90,.0092,.955),(.66,.0040,.86),(.34,.0030,.55)]
    for f,o,g in spec:
        for i in range(n):
            up=h[i]*length*.001*g;base=np.array([0,0,lo[i]*.0235*f]);k=1-.35*h[i] if o>0 else 1
            p=C0+base+ax*up+sd*(wd[i]*f)+nr*(o*k);V.append((s*p[0],p[1],p[2]));T.append((.5+.0150*np.cos(a[i])*f/.034,.5+.0250*np.sin(a[i])*f/.058))
    p=C0+nr*.0030+ax*.006;V.append((s*p[0],p[1],p[2]));T.append((.5,.5));V=np.array(V);F=[]
    for k in range(len(spec)-1):
        for i in range(n):
            j=(i+1)%n;q=(k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i);F.append(q if s>0 else q[::-1])
    k=(len(spec)-1)*n
    for i in range(n):q=(k+i,k+(i+1)%n,len(V)-1);F.append(q if s>0 else q[::-1])
    return V,np.array(T),F
_E=D.SC.get('EARS')
if callable(_E):ear=_E
elif _E:ear=lambda s:ear_long(s,**{k:v for k,v in _E.items() if k!='kind'})

# ------------------------------------------------------------------ 5. eyes, lashes, brows, mouth interior: layers of the `face` atlas
AT=D.AT
def auv(name,u,v):
    x0,y0,x1,y1=D.RECT[name];return np.stack([(x0+u*(x1-x0))/AT,1-(y1-v*(y1-y0))/AT],-1)
class Part:
    def __init__(s):s.V={k:[]for k in VAR};s.N=[];s.UV=[];s.F=[];s.n=0;s.layer={}
    def add(s,V,N,UV,F,layer=None):
        for k in VAR:s.V[k].append(V.get(k,V.get(k.split('__')[-1],V.get(k.split('__')[0],V['Basis']))))
        if layer:s.layer.setdefault(layer,[]).append((s.n,s.n+len(UV)))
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
def sink(z):
    """the eyeball leans back under the upper lid, so the lid overhangs it and the eye has depth from the side"""
    return .0014*ss(ECZ-.004,ECZ+.022,z)
DEP_W,DEP_I,BOWL,DEP_S,DEP_H=.0052,.0034,.0013,.0025,.0017     # white, iris edge, iris bowl, lid shadow, highlight (metres behind the skin)
def disc(s,cx,cz,rx,rz,dep,bowl,rings,seg):
    V=[];T=[];sx=s*cx
    for k in range(rings+1):
        f=k/rings
        for i in range(seg if k else 1):
            a=2*np.pi*i/seg;V.append((sx+rx*f*np.cos(a),cz+rz*f*np.sin(a),f));T.append((.5+D.IRIS_UV*f*np.cos(a),.5+D.IRIS_UV*f*np.sin(a)))
    V=np.array(V); y=eyeplane(V[:,0],V[:,1])+dep+bowl*(1-V[:,2]**2)+sink(V[:,1])
    P=np.stack([V[:,0],y,V[:,1]],-1);F=[]
    idx=lambda k,i:0 if k==0 else 1+(k-1)*seg+i%seg
    for i in range(seg):
        F.append((0,idx(1,i),idx(1,i+1)))
        for k in range(1,rings):F.append((idx(k,i),idx(k+1,i),idx(k+1,i+1),idx(k,i+1)))
    return P,np.array(T),orient(P,F)
DET=Part();IRI=Part()
flat=lambda V:np.tile([0,-1.,0],(len(V),1))
I_=D.IRIS;IX,IRX,IRZ=ECX+I_['x']*mm,I_['rx']*mm,I_['rz']*mm
iz=lambda g:ECZ+(EYE_Z0+I_['z']*mm-ECZ)*g['h']+g['dz']
WH=(S0['up']+S0['lo'])/2*1.13*mm
def byage(f):
    o={}
    for k in('Basis','age_young','age_mature','jaw_min','jaw_max'):
        g=setage(k);o[k]=f(g)
    setage('Basis');return o
for s in(1,-1):   # 1. eye whites   (iris discs: own mesh)
    X,Z=np.meshgrid(np.linspace(-1,1,7),np.linspace(-1,1,5));k=np.sqrt(np.clip(1-.30*(X**2)*(Z**2),0,1))
    def f(g):
        x=s*(ECX+X*k*EA*1.14*g['w']);z=ECZ+Z*k*WH*max(g['h'],1)+g['dz'];return np.stack([x,eyeplane(x,z)+DEP_W+sink(z),z],-1).reshape(-1,3)
    V=byage(f);DET.add(V,flat(V['Basis']),auv('sclera',(.5+X*k/2).ravel(),(.5+Z*k/2).ravel()),orient(V['Basis'],gridF(5,7)),'sclera')
    _,T,F=disc(s,IX,iz(AG[0]),IRX,IRZ,DEP_I,BOWL,3,32);V=byage(lambda g:disc(s,IX,iz(g),IRX*g['i'],IRZ*g['i'],DEP_I,BOWL,3,32)[0]);IRI.add(V,flat(T),T,F)
# 2. mouth interior: static cup behind the lips, sized for joy
mw,mz0,mz1=[v*mm for v in D.MOUTH];X,Z=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,6));X=X*lerp(.62,1,ss(0,.55,Z));x=X*mw;z=MZ+lerp(mz0,mz1,Z)
def cup(g):      # rebuilt for every age and jaw: the chin moves, and a fixed cup would come through it
    yy=front(x.ravel(),z.ravel())[0][:,1].reshape(x.shape)+.0062+.006*(1-X**2)*np.sin(np.pi*np.clip(Z*.9,0,1));return np.stack([x,yy,z],-1).reshape(-1,3)
V=byage(cup);DET.add(V,flat(V['Basis']),auv('mouth',(x/mw/2+.5).ravel(),Z.ravel()),orient(V['Basis'],gridF(6,9)),'mouth')
# strips that follow the real lid rim of every variant
def rimcurve(H,nm,upper):
    s=1 if nm=='eyeL'else -1
    ids=RIM[nm];B=HEAD[ids];phi=np.arctan2(B[:,2]-(EYE_Z0+S0['tilt']*mm*(s*B[:,0]-ECX)/EA),s*B[:,0]-ECX)
    sel=np.where(phi>-.02 if upper else(phi<.62)|(phi>np.pi-.02))[0]
    o=sel[np.argsort(-phi[sel] if upper else np.where(phi[sel]>1,phi[sel]-2*np.pi,phi[sel]))]   # inner -> outer
    return H[ids][o].copy(),s
def strip(H,nm,kind,closed):
    q,s=rimcurve(H,nm,kind!='lower');loc=np.stack([(s*q[:,0]-ECX)/mm,(q[:,2]-EYE_Z0)/mm],-1)      # eye frame, mm, +x outer
    if kind=='upper':
        c,nr,t=D.upper_line(loc,closed,flick=D.SHAPES[SHAPE].get('flick',0.));rows=D.UP['closed'] if closed else D.UP['rows'];r0=D.UP['rows'];u=t/(D.UP['rim']+D.UP['tail'])
        off=np.interp(r0,[-2.6,0,2.6,6.8,9.2],[.0010,-.0007,-.0012,-.0022,-.0028])
    elif kind=='lower':
        c,nr,t=D.lower_line(loc,closed);rows=D.LO['closed'] if closed else D.LO['rows'];r0=D.LO['rows'];u=t/D.LO['rim'];off=np.array([.0006,-.0007,-.0009,-.0012])
    else:
        c,depth,u=D.shadow_line(loc);r0=D.SHD['rows']
    cy=np.array([q[np.argmin((loc[:,0]-p[0])**2+(loc[:,1]-p[1])**2),1]for p in c]);cy=D.smooth(cy[:,None],2)[:,0];R=[]
    for i,d in enumerate(r0):
        if kind=='shadow':
            p=c-np.stack([0*depth,depth*d*(.2 if closed else 1)],-1);x=s*(ECX+p[:,0]*mm);z=EYE_Z0+p[:,1]*mm;y=eyeplane(x,z)+DEP_S+sink(z)
        else:
            p=c+nr*rows[i];x=s*(ECX+p[:,0]*mm);z=EYE_Z0+p[:,1]*mm
            y=np.minimum(front(x,z)[0][:,1],cy+.0012)+off[i]
            if rows[i]<0:y=cy+off[i]
        R.append(np.stack([x,y,z],-1))
    v=(r0-r0[0])/(r0[-1]-r0[0]) if kind!='shadow' else (1-r0)/1.25
    T=np.stack([np.tile(u,len(r0)),np.repeat(v,len(u))],-1)
    return np.vstack(R),T,(len(r0),len(u))
def strips(kind,rect):
    for nm in('eyeL','eyeR'):
        V={}
        for k,a in VAR.items():
            setage(k);m_=a.get(nm,'open');V[k],T,sh=strip(HV[k],nm,kind,m_ if m_ in('blink','joy') else None)
        setage('Basis');DET.add(V,flat(T),auv(rect,T[:,0],T[:,1]),orient(V['Basis'],gridF(*sh)),rect)
strips('shadow','shadow')                                   # 3. lid shadow on white and iris
# 4. highlights: own cards in front of the iris, never mirrored
HIDE=.0030                                                   # a waiting card shrinks to a point this far behind the iris disc
for s in(1,-1):
    X,Z=np.meshgrid(np.linspace(-1,1,5),np.linspace(-1,1,5))
    def fg(g):
        x=s*IX+X*D.HLR*IRX*g['i'];z=iz(g)+Z*D.HLR*IRZ*g['i'];return np.stack([x,eyeplane(x,z)+DEP_H+.0005+sink(z),z],-1).reshape(-1,3)
    V=byage(fg);DET.add(V,flat(V['Basis']),auv('glow',(.5+X/2).ravel(),(.5+Z/2).ravel()),orient(V['Basis'],gridF(5,5)),'glow')      # crescent glow: fixed to the iris
    for n_ in HLORDER:
        def f(g,back=0.):
            k=.02 if back else 1;x=s*IX+k*X*D.HLR*IRX*g['i'];z=iz(g)+k*Z*D.HLR*IRZ*g['i'];return np.stack([x,eyeplane(x,z)+DEP_H+sink(z)+back,z],-1).reshape(-1,3)
        on=n_==HLORDER[0];V=byage(lambda g:f(g,0. if on else HIDE))
        for m_ in HLORDER[1:]:V['hl_'+m_]=f(AG[0],0. if m_==n_ else HIDE)
        DET.add(V,flat(V['Basis']),auv(f'hl{HLV.index(n_)}',(.5+X/2).ravel(),(.5+Z/2).ravel()),orient(V['Basis'],gridF(5,5)),'highlight')
for s in(1,-1):                                             # 5. blush: soft sheet just off the cheek
    X,Z=np.meshgrid(np.linspace(-1,1,9),np.linspace(-1,1,6));V={}
    for k in VAR:
        g=setage(k);e=k.split('__')[-1];lift={'joy':.0030,'smile':.0018}.get(e,0)
        x=s*(.0530+X*.0190)*g['bl'];z=1.4215+g['dz']*.6+lift+Z*.0115;q=front(x.ravel(),z.ravel())[0];q[:,1]-=.0011;V[k]=q
    setage('Basis');DET.add(V,flat(V['Basis']),auv('blush',(.5+s*X/2).ravel(),(.5+Z/2).ravel()),orient(V['Basis'],gridF(6,9)),'blush')
V={}   # 6. lower-lip light: a small strip under the lip line that follows every mouth shape
for k,a_ in VAR.items():
    setage(k);ids=[i for i in RIM['mouth']];H=HV[k][ids];B=HEAD[ids];lo=np.array([p[1]for p in zip(ids,TAGPHI)])<.02
    q=H[lo][np.argsort(B[lo][:,0])];d=np.linspace(-1,1,11);x0=q[:,0];c=np.interp(d*x0.max()*.86,x0,q[:,2]);x=d*x0.max()*.86;R=[]
    for f in(.0002,.0022,.0046):
        z=c-f*(1-.45*d*d);y=np.minimum(front(x,z,a_.get('jaw',0.))[0][:,1],front(x,z+a_.get('drop',0.),a_.get('jaw',0.))[0][:,1])-.0008;R.append(np.stack([x,y,z],-1))
    V[k]=np.vstack(R)
setage('Basis');t=np.linspace(0,1,11);DET.add(V,flat(V['Basis']),auv('lip',np.tile(t,3),np.repeat([1,.5,0],11)),orient(V['Basis'],gridF(3,11)),'lip')
strips('lower','low');strips('upper','lash')                # 7. lashes
BROW=dict(x0=.0255,x1=.0660,z=1.4950,arch=.0046,slope=-.0030,hw=.0027)
for _k,_d,_m in(('brow_z','z',.001),('brow_arch','arch',.001),('brow_slope','slope',.001),('brow_w','hw',.001)):      # mm added by a style
    if D._F(_k,0):BROW[_d]+=D._F(_k,0)*_m
for s in(1,-1):                                             # 8. brows: last in the face mesh, hair-tinted through vertex blue 0
    V={}
    for k in VAR:
        setage(k);e=k.split('__')[-1];t=np.linspace(0,1,9);up=AG[AGE]['brow']+{'joy':.0034,'smile':.0016}.get(e,0)-(.0012 if e==('blink_L'if s>0 else'blink_R')else 0)
        up=up+{'droopy':-.0004,'upturned':.0004}.get(SHAPE,0)
        x=s*lerp(BROW['x0'],BROW['x1'],t);zc=BROW['z']+BROW['arch']*np.sin(np.pi*t*.80)+BROW['slope']*t+up;R=[]
        for f in(-1,0,1):
            z=zc+f*BROW['hw'];q=front(x,z)[0];q[:,1]-=.0011+.0006*(f==0);R.append(q)
        V[k]=np.vstack(R)
    setage('Basis')
    if s>0:NB=DET.n
    T=np.stack([np.tile(t,3),np.repeat([0,.5,1],9)],-1);DET.add(V,flat(T),auv('brow',T[:,0],T[:,1]),orient(V['Basis'],gridF(3,9)),'brow')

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
    """skin: soft form tints only. Every drawn shape (lashes, crease, brows, blush, highlights) is a vector layer in the atlas."""
    v,u=np.mgrid[0:N,0:N];u=(u+.5)/N;v=1-(v+.5)/N
    th=fui(u);rv=np.interp(v,VU[::-1],VK[::-1]);B=base(th,rv);x,z=B[...,0],B[...,2];ax=abs(x);fr=ss(1.40,1.10,abs(th))
    I=np.ones((N,N,3))
    def mul(a,c):
        nonlocal I;I=I*(1-a[...,None]*(1-np.array(c)))
    # form tint: cheek sides, jaw edge and temples deepen softly
    mul(np.where(th>0,.50,.18)*ss(.85,1.36,abs(th))*(1-ss(9.6,11,rv))*ss(1.482,1.464,z),(.976,.80,.765))      # cheek side, strong on her left
    sd=ss(.45,1.25,abs(th))
    mul(.34*ss(lerp(10.9,10.2,sd),lerp(11.6,12.2,sd),rv)*(1-ss(12.2,13.5,rv)),(1,.89,.90))
    mul(.40*ss(lerp(11.1,10.8,sd),lerp(12.0,12.6,sd),rv)*(1-ss(12.3,13.6,rv)),(.985,.83,.85))
    # no fringe shadow here: the shader draws it
    # a breath of warmth on the cheek under the blush layer
    mul(.10*np.exp(-.5*(((ax-.055)/.017)**2+((z-1.421)/.010)**2))*fr,(1,.78,.80))
    # nose: small soft under-shade, a short accent on the shadow side and a speck of light on the tip
    mul(.30*np.exp(-.5*((x/.0036)**2+((z-NOSE_Z+.0048)/.0019)**2)),(.99,.76,.74))
    mul(.55*np.exp(-.5*(((x+.0007)/.0013)**2+((z-NOSE_Z+.0040)/.0008)**2)),(.93,.60,.57))
    mul(.30*np.exp(-.5*(((x-.0048-.25*(z-NOSE_Z))/.0018)**2+((z-NOSE_Z+.0012)/.0038)**2)),(.957,.72,.71))      # nose side, her left
    I=I+(.05*np.exp(-.5*((x/.0022)**2+((z-NOSE_Z-.0012)/.0022)**2)))[...,None]*np.array([.0,.06,.08])
    R=np.linspace(0,2*np.pi,97)
    for s in(1,-1):
        m=(s*x>.012)&(s*x<.092)&(z>1.412)&(z<1.508)&(fr>0);X=s*x[m];Z=z[m]
        ex,ez=eye_rim(R,'open');ins=inside(X,Z,ex,ez)
        dd=np.where(ins,0,linedist(X,Z,ex,ez));upw=ss(ECZ-.004,ECZ+.008,Z);a=np.zeros(x.shape)
        a[m]=.34*np.exp(-(dd/.0046)**2)*lerp(.55,1,upw);mul(a,(.97,.74,.72))               # soft socket warmth
        a[:]=0;a[m]=.55*np.exp(-(dd/.0008)**2)*lerp(.55,1,upw);mul(a,(.84,.55,.52))         # thin lid edge where no lash is drawn
    # mouth: a thin tapered line, a touch of lip colour under it
    mul(.26*np.exp(-.5*((x/.0062)**2+((z-MZ+.0034)/.0019)**2)),(1,.66,.67))
    mul(.10*np.exp(-.5*((x/.0058)**2+((z-MZ-.0016)/.0013)**2)),(1,.72,.72))
    ph=np.linspace(np.pi,0,41);cx,cz=mouth_rim(ph,'open');m=(ax<.02)&(abs(z-MZ)<.01)&(fr>0);a=np.zeros(x.shape)
    a[m]=.95*taper_line(x[m],z[m],cx,cz,.00056,.00034,lambda t:.10+.90*np.sin(np.pi*t)**.55);mul(a,(.80,.42,.42))
    mul(.34*np.exp(-.5*((x/.0060)**2+((z-MZ+.0082)/.0019)**2)),(.976,.80,.765))      # under the lip
    for x0,y0,x1,y1 in EARR:
        m=(u>x0-.004)&(u<x1+.004)&(v>y0-.004)&(v<y1+.004);Uu=(u-x0)/(x1-x0)*2-1;Vv=(v-y0)/(y1-y0)*2-1
        r=np.hypot(Uu,Vv);I[m]=np.array([1,.972,.962])
        mul(np.where(m,.75*(1-ss(.35,.80,r)),0),(1,.82,.82));mul(np.where(m,.35*np.exp(-((r-.68)/.07)**2),0),(.95,.66,.64))
    k=ss(12.4,13.4,rv)*(v>.095)
    I=lerp(I,np.array([1.,.992,.992]),k[...,None])   # exact body skin value at the neck joint
    I=I+(rng.normal(0,.0022,I.shape[:2])*(1-k))[...,None]
    Image.fromarray((np.clip(I,0,1)*255+.5).astype('uint8')).save(W+'/face_tex.jpg',quality=93,subsampling=0)
if not CLAY:
    if not('--nopaint' in sys.argv and os.path.exists(W+'/face_tex.jpg')):paint_face()
    D.iris(W+'/iris_tex.png');Image.open(W+'/iris_tex.png').convert('RGB').save(W+'/iris_tex.jpg',quality=93,subsampling=0)
    D.atlas(W+'/eye_tex.png')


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
SIDE=ss(.45,1.25,abs(S1[:,0]))
VC[:NH,1]=lerp(1,.62,ss(lerp(11.1,10.6,SIDE),lerp(11.7,12.5,SIDE),S1[:,1])*ss(13.7,12.5,S1[:,1]))
# the line fades out on the neck and under the jaw (the body skin has none)
VC[:NH,0]*=ss(11.8,11.2,S1[:,1])*lerp(1,.12,ss(.70,1.40,abs(S1[:,0]))*ss(10.0,10.8,S1[:,1]))
ca.data.foreach_set('color',VC.ravel());SK.data.color_attributes.active_color=ca
def fin(p,name,mat):
    u=np.vstack(p.UV);return make(name,{k:np.vstack(a)for k,a in p.V.items()},np.vstack(p.N),lambda f,v:u[v],p.F,mat)
a=fin(IRI,'eye_iris',material('iris',W+'/iris_tex.jpg',lin(D.SC.num('COLOURS','iris','#8cc0ff').lstrip('#')),0,soft_depth=.05,soft_lid=.45))
b=fin(DET,'eye_detail',material('face',W+'/eye_tex.png',(1,1,1),1,soft_slide=.003,soft_lid=.45))
def lidshade(V):
    """lid shadow: 1 none .. 0 full, fading out about 40 % of the eye height below the upper lid"""
    top=EYE_Z0+S0['up']*mm;return 1-.55*ss(top-.40*(S0['up']+S0['lo'])*mm,top-.002,V[:,2])
n_=len(b.data.vertices);VC=np.ones((n_,4));VC[NB:,2]=0;Vd=np.vstack(DET.V['Basis'])
for i0,i1 in DET.layer['sclera']:VC[i0:i1,1]=lidshade(Vd[i0:i1])
for i0,i1 in DET.layer['highlight']:VC[i0:i1,3]=0
ca=b.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',VC.ravel());b.data.color_attributes.active_color=ca
VC=np.ones((len(a.data.vertices),4));VC[:,1]=lidshade(np.vstack(IRI.V['Basis']));ca=a.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',VC.ravel());a.data.color_attributes.active_color=ca
OB=[SK,a,b];tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons);print('TRIS',{o.name:tri(o)for o in OB},sum(map(tri,OB)));print('LAYERS',DET.layer)
me=SK.data;bad=sum(1 for p in me.polygons if all(v<J0 for v in p.vertices) and np.dot(p.normal,np.mean([HN[v]for v in p.vertices],0))<-.3);print('flipped',bad,'nan',np.isnan(HEAD).any())
bpy.ops.wm.save_as_mainfile(filepath=OUT+('/work/clay.blend'if CLAY else f'/{NAME}.blend'),compress=True)
g=OUT+('/work/clay.glb'if CLAY else f'/{NAME}.glb')
bpy.ops.export_scene.gltf(filepath=g,export_format='GLB',export_morph=True,export_morph_normal=False,export_yup=True,export_skins=True,export_animations=False,export_extras=True,export_vertex_color='ACTIVE');print('GLB',os.path.getsize(g)//1024,'KB')
