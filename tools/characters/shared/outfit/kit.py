"""Tools of the outfit: body probes, mesh store, cloth helpers. Run by build.py with exec; builds no garment."""
import bpy,sys,os,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import pattern as P;Z=P.Z
a=[x for x in sys.argv[1:] if x.endswith('.blend')];SRC=os.path.abspath(a[0] if a else P.BODY+'/body.blend');OUT=os.path.abspath(a[1] if len(a)>1 else H+'/outfit.blend')
PI=np.pi;rng=np.random.default_rng(1)
unit=lambda v:np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ------------------------------------------------------------------ body
bpy.ops.wm.open_mainfile(filepath=SRC);ARM=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
JT={b.name:np.array(ARM.matrix_world@b.head_local) for b in ARM.data.bones}
BV,BF,BW=[],[],[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('Head'):continue
    M=np.array(o.matrix_world);b=len(BV);nm={g.index:g.name for g in o.vertex_groups}
    for v in o.data.vertices:BV.append(M[:3,:3]@np.array(v.co)+M[:3,3]);BW.append({nm[g.group]:g.weight for g in v.groups if g.weight>.001})
    BF+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
BV=np.array(BV);isarm=lambda n:any(q in n for q in('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))
aw=np.array([sum(x for n,x in w.items() if isarm(n)) for w in BW]);vec=[Vector(v) for v in BV]
TORSO=BVHTree.FromPolygons(vec,[f for f in BF if max(aw[list(f)])<.5 and BV[list(f)][:,2].min()>Z(.62) and BV[list(f)][:,2].max()<Z(1.34)]);KD=KDTree(len(BV))
for i,v in enumerate(vec):KD.insert(v,i)
KD.balance()
_zs=np.linspace(Z(.80),Z(1.30),51);_ph=np.arange(72)/72*2*PI;CY=.008
def _ring(z):
    o=[]
    for p in _ph:
        d=Vector((math.sin(p),-math.cos(p),0));h=TORSO.ray_cast(Vector((0,CY,z))+d*.35,-d,.35);o.append(.35-h[3] if h[0] else np.nan)
    o=np.array(o);g=~np.isnan(o);return np.interp(_ph,_ph[g],o[g],period=2*PI) if g.any() else np.full(72,.03)
_R=np.array([_ring(z) for z in _zs])
def torso(p,z,smooth=True):
    p=np.mod(np.asarray(p,float),2*PI);z=np.asarray(z,float);p,z=np.broadcast_arrays(p,z);i=np.clip((z-_zs[0])/(_zs[1]-_zs[0]),0,len(_zs)-1.001);i0=i.astype(int);f=i-i0;j=p/(2*PI)*72;j0=j.astype(int)%72;g=j-np.floor(j);j1=(j0+1)%72
    return (_R[i0,j0]*(1-g)+_R[i0,j1]*g)*(1-f)+(_R[i0+1,j0]*(1-g)+_R[i0+1,j1]*g)*f
def pol(p,z,r):return np.stack(np.broadcast_arrays(r*np.sin(p),CY-r*np.cos(p),z),-1)
# ------------------------------------------------------------------ parts
V,N,W,C=[],[],[],[];F,UV,MT=[],[],[];RNG={};ST={};MAIN,TRIM,METAL=0,1,2
def add(name,G,uv,mat,nrm=None,w=None,wrapu=False,flip=False,line=1.,lit=1.,keep=None):
    """G (r,c,3) grid, uv (r,c',2) in atlas px with c'=c+1 when wrapu. w: list of dicts or callable(pos)."""
    G=np.asarray(G,float);r,c=G.shape[:2];b=len(V);n=0
    if nrm is None:nrm=gnorm(G,wrapu)
    if flip:nrm=-nrm
    for i in range(r):
        for j in range(c):
            V.append(G[i,j]);N.append(nrm[i,j]);W.append(w(G[i,j],i,j) if callable(w) else w);C.append((line[i,j] if np.ndim(line) else line,lit[i,j] if np.ndim(lit) else lit,1))
    for i in range(r-1):
        for j in range(c if wrapu else c-1):
            k=(j+1)%c;q=[(i,j,j),(i+1,j,j),(i+1,k,j+1),(i,k,j+1)]
            # orient by the wanted normal
            A=[G[x,y] for x,y,_ in q];fn=np.cross(A[2]-A[0],A[3]-A[1]);m=sum(nrm[x,y] for x,y,_ in q)
            if np.linalg.norm(fn)<1e-10:continue
            if fn@m<0:q=q[::-1]
            f=[b+x*c+y for x,y,_ in q]
            F.append(f);UV.append([tuple(uv[x,u]) for x,_,u in q]);MT.append(mat);n+=2
    RNG.setdefault(name,[]).append((b,len(V)));ST[name]=ST.get(name,0)+n
def gnorm(G,wrapu=False):
    if wrapu:du=np.roll(G,-1,1)-np.roll(G,1,1)
    else:du=np.gradient(G,axis=1)
    dv=np.gradient(G,axis=0);n=np.cross(dv,du);l=np.linalg.norm(n,axis=-1,keepdims=True)
    for i in range(1,len(G)):
        bad=l[i-1,:,0]<1e-12
        if bad.any() and i==1:n[0][bad]=n[1][bad]
    return unit(n)
def rawadd(name,vs,fs,uvs,mat,w,nrm=None,line=1.):
    b=len(V);vs=np.asarray(vs,float);acc=np.zeros_like(vs)
    for f in fs:fn=np.cross(vs[f[1]]-vs[f[0]],vs[f[2]]-vs[f[0]]);acc[list(f)]+=fn
    nrm=unit(acc) if nrm is None else nrm
    for v,n in zip(vs,nrm):V.append(v);N.append(n);W.append(w(v,0,0) if callable(w) else w);C.append((line,1,1))
    for f,u in zip(fs,uvs):F.append([b+i for i in f]);UV.append(u);MT.append(mat)
    RNG.setdefault(name,[]).append((b,len(V)));ST[name]=ST.get(name,0)+sum(len(f)-2 for f in fs)
def reg(r,u,v,pad=1.5):x0,y0,x1,y1=r;return np.stack(np.broadcast_arrays(x0+pad+np.asarray(u)*(x1-x0-2*pad),y0+pad+np.asarray(v)*(y1-y0-2*pad)),-1)
def norm(w):
    w={k:x for k,x in sorted(w.items(),key=lambda t:-t[1])[:4] if x>.004};s=sum(w.values());return{k:x/s for k,x in w.items()}
def bodyw(armk=1.,k=10):
    def f(p,i=0,j=0):
        o={}
        for co,ix,d in KD.find_n(Vector(p),k):
            q=1/(d+.004)**2
            for n,x in BW[ix].items():
                if isarm(n):
                    s='left' if n.startswith('left') else 'right'
                    o[n]=o.get(n,0)+q*x*armk;o['upperChest']=o.get('upperChest',0)+q*x*(1-armk)
                else:o[n]=o.get(n,0)+q*x
        return norm(o)
    return f
NCH=8;SB={}
# ------------------------------------------------------------------ skirts (run by build.py). Folds are irregular: fields in pattern.py, shared with the painter
def skirtw():                                                              # hips at the waist, then eight hanging chains
    bw=bodyw(0);a0_,a1_,l0,l1=Z(1.012),Z(.925),Z(.80),Z(.64)
    def f(p,i=0,j=0):
        z=p[2];ph=math.atan2(p[0],-(p[1]-CY))%(2*PI);u=ph/(2*PI)*NCH;a0=int(u)%NCH;g=u-int(u);g=g*g*(3-2*g);top=float(ss(a0_,a1_,z));low=float(ss(l0,l1,z));o={}
        if top<1:
            for n,x in bw(p).items():o[n]=o.get(n,0)+x*(1-top)
        for c,x in((a0,1-g),((a0+1)%NCH,g)):
            o[f'skirt_{c}_1']=o.get(f'skirt_{c}_1',0)+top*x*(1-low);o[f'skirt_{c}_2']=top*x*low
        return norm(o)
    return f
WZ=float(Z(1.014))                                                         # where the waist is narrowest
cinch=lambda p,z:(.0035+.0095*np.sin(p)**2)*np.exp(-((z-WZ-.012)/.055)**2)
def wrapabs(p):p=np.mod(p,2*PI);return np.where(p>PI,2*PI-p,p)
def prof(p,z):
    """soft bell: springs out below the waist, then falls nearly straight; a slow irregular sway keeps it from being a cone"""
    p=np.asarray(p,float);zb=P.waistz(wrapabs(p));d=np.maximum(zb-z,0);r0=torso(p,np.minimum(z,zb)*0+WZ-.004)-cinch(p,WZ-.004)*np.exp(-(d/.05)**2)
    sway=(.006*np.sin(2*p+.9)+.005*np.sin(3*p-1.7))*ss(.10,.40,d)
    return r0+.003+(.120*(1-np.exp(-(d+.35*d*d/.1)/.140))+.078*d+.030*ss(.28,.50,d))*(1-.10*np.cos(p)**2)+sway
def gathered(name,key,p,tt,at,wf,mix=.55,line=.3,hide=None,lit=None):
    """closed gathered sheet: columns p sit on the valleys and lobes of field `key`; at(p,t,flat)->positions"""
    cols,rows=len(p),len(tt);Gg=np.array([at(p,t,False) for t in tt]);B=np.array([at(p,t,True) for t in tt]);a_,b_=gnorm(Gg,True),gnorm(B,True);nn=unit(a_*mix+b_*(1-mix));x0,y0,x1,y1=P.R[key];uu=np.append(P.uf(p,P.KU.get(key,0.)),1.)
    ctr=Gg.mean((0,1));rad=Gg-np.array([0,0,0]) if name in('frill','wristfrill') else Gg-[0,CY,0];rad=Gg-Gg.mean(1,keepdims=True);nn=nn if (nn*rad).sum()>0 else -nn
    b=len(V);cnt=0
    for i in range(rows):
        for j in range(cols):V.append(Gg[i,j]);N.append(nn[i,j]);W.append(wf(Gg[i,j],i,j));C.append((1. if i==rows-1 else line,1.,1))
    for i in range(rows-1):
        for j in range(cols):
            if hide is not None and hide(p[j],Gg[i+1,j,2]):continue
            k=(j+1)%cols;q=[(i,j,uu[j]),(i+1,j,uu[j]),(i+1,k,uu[j+1]),(i,k,uu[j+1])];A=[Gg[x,y] for x,y,_ in q]
            if np.cross(A[2]-A[0],A[3]-A[1])@nn[i,j]<0:q=q[::-1]
            F.append([b+x*cols+y for x,y,_ in q]);UV.append([(x0+1+u*(x1-x0-2),y0+1.5+tt[x]*(y1-y0-3)) for x,_,u in q]);MT.append(TRIM);cnt+=2
    RNG.setdefault(name,[]).append((b,len(V)));ST[name]=ST.get(name,0)+cnt
def crest(rad,p,z):
    """largest radius of a lower layer near a point: the next layer never falls inside it"""
    return np.max([rad(p+q,z) for q in(-.07,-.035,0,.035,.07)],0)
TR={}
def tier(name,z0,z1,per,rows,off,amp,lip,hide=None,quiet=None,below=None):
    def rad(p,z,flat=False):
        t=np.clip((z0(p)-z)/(z0(p)-z1(p)),0,1);rel=.72 if flat else P.G[name](p,t)[0];a_=ss(-.1,.75,t)*(quiet(p,z) if quiet else 1);r=prof(p,z)+off+amp*a_*(rel-.72)+lip*t**3
        return np.maximum(r,crest(TR[below],p,z)+.005) if below else r
    TR[name]=rad
    def at(p,t,flat):
        z=z0(p)*(1-t)+z1(p)*t;rel=.72 if flat else P.G[name](p,t)[0];return pol(p,z-(0 if flat else .016*(rel-.72)*t**3),rad(p,z,flat))
    gathered(name,name,P.G[name].cols(per),np.linspace(0,1,rows)**.9,at,skirtw(),.55,.25,hide)
def taut(p,z):r=np.array([torso(p+o,z) for o in(-.16,-.08,0,.08,.16)]);return np.maximum(r[2],r.mean(0))
def bodr(p,z):
    return bodr0(p,z)-cinch(p,z)
def bodr0(p,z):
    r=taut(p,z);d=np.maximum(P.waistz(wrapabs(p))+.014-z,0);return r+.0085+8.*d*d+.17*d
def band(name,C_,nr,up,w,t,key,uvrep=1.,mat=TRIM,wf=None,wrap=True,line=.6,R_=None):        # raised ribbon along a closed curve
    G=np.stack([C_+up*(w*.5)-nr*.001,C_+up*(w*.45)+nr*t,C_-up*(w*.45)+nr*t,C_-up*(w*.5)-nr*.001]);n=len(C_);r=R_ or P.R[key];u=np.linspace(0,1,n+1 if wrap else n);uv=np.stack([reg(r,u,v) for v in(.02,.12,.88,.98)]);nn=np.stack([unit(nr+up*.5),unit(nr+up*.25),unit(nr-up*.25),unit(nr-up*.5)]);add(name,G,uv,mat,nn,wf,wrap,line=line)
# body seen from a point in the chest: angles phi around, e = elevation
CC=np.array([0,.008,Z(1.165)])
def shell(p,e):
    out=[]
    for a_,b_ in zip(np.ravel(p),np.ravel(e)):
        d=np.array([math.sin(a_)*math.cos(b_),-math.cos(a_)*math.cos(b_),math.sin(b_)]);h=TORSO.ray_cast(Vector(CC+d*.32),Vector(-d),.32);out.append(.32-h[3] if h[0] else np.nan)
    return np.array(out).reshape(np.shape(p))
ge=np.linspace(-.5,1.30,37);gp=np.arange(72)/72*2*PI;RS=shell(*np.meshgrid(gp,ge))
for i in range(len(RS)):
    g=~np.isnan(RS[i]);RS[i]=np.interp(gp,gp[g],RS[i][g],period=2*PI) if g.sum()>3 else np.nan
for j in range(72):
    g=~np.isnan(RS[:,j]);RS[:,j]=np.interp(ge,ge[g],RS[g,j])
def blur(R,n):
    for _ in range(n):R=np.maximum(R,.5*R+.25*(np.roll(R,1,1)+np.roll(R,-1,1)));Q=R.copy();Q[1:-1]=.5*R[1:-1]+.25*(R[2:]+R[:-2]);R=Q
    return R
RS2=blur(RS,4)
def sh(p,e,o=0):
    from scipy.ndimage import map_coordinates as mc
    p,e=np.broadcast_arrays(np.mod(p,2*PI),e);r=mc(np.concatenate([RS2,RS2[:,:2]],1),[np.clip((e+.5)/1.8*36,0,36),p/(2*PI)*72],order=1)+o
    return CC+np.stack([np.sin(p)*np.cos(e),-np.cos(p)*np.cos(e),np.sin(e)],-1)*r[...,None]
nk=lambda z:float(np.max(_ring(z)))
def frill(name,key,C0,ax,nr_,L,fl,amp,per,rows,wf,tiles=1,line=.35):
    """gathered strip around a closed curve C0(p), outward nr_(p), falling along ax"""
    p=P.G[key].cols(per);tt=np.linspace(0,1,rows);ln=L if callable(L) else (lambda p:0*p+L)
    def at(p,t,flat):
        rel=.75 if flat else P.G[key](p,t)[0];n=nr_(np.ravel(p)).reshape(*np.shape(p),3);c=C0(np.ravel(p)).reshape(*np.shape(p),3);return c+ax*((ln(p)*t*(1+(0 if flat else .10*(rel-.75))))[...,None])+n*(fl*t+amp*2*t*(rel-.75))[...,None]
    gathered(name,key,p,tt,at,lambda v,i,j:wf(v,tt[i],p[j]),.55,line)
def bow(name,c,X,Y,Zo,s,tail,wf,nu=6,nv=4,knot=True,tw=None,droop=.0,spread=.35,tl=1.,nt=5,open_=1.,drape=None,pal=None):
    """c centre, X right, Y up, Zo outward. Each loop: front and back sheets puffed around a real hollow."""
    X,Y,Zo=map(unit,(X,Y,Zo));P3=lambda x,y,z:c+(X*x+Y*y+Zo*z)*s;MM=pal or P.M;mt=TRIM if pal else MAIN;L=MM['loop']
    for sg in(1,-1):
        for face in(1,-1):
            G=np.zeros((nv,nu,3));
            for i,v in enumerate(np.linspace(-1,1,nv)):
                for j,u in enumerate(np.linspace(0,1,nu)):
                    hh=.085+.40*math.sin(min(u*1.18,1)*PI/2)**.9-.07*max(0,u-.75)/.25*(abs(v)**2);xx=.07+.93*u-.055*abs(v)**2.5*u;bl=.19*math.sin(PI*min(1,u*.97+.03))**.8*(1-abs(v)**2.2)*open_;G[i,j]=P3(sg*xx,v*hh+.05*u-droop*u*u,.02+(bl if face>0 else -bl*.5)+.05*(1-u))
            uv=np.stack([reg(L,np.linspace(0,1,nu),(1-(v+1)/2)) for v in np.linspace(-1,1,nv)]);add(name,G,uv,mt,gnorm(G)*1. if (gnorm(G)*unit(Zo)*face).sum()>0 else -gnorm(G),wf)
        if tail:
            t_=MM['tail'];G=np.zeros((nt,3,3))
            for i,t in enumerate(np.linspace(0,1,nt)):
                for j,u in enumerate((-1,0,1)):
                    w_=.055+.155*t;cut=-.10*t*(t>.99)*(1-abs(u))*-1;G[i,j]=P3(sg*(.05+spread*t)+u*w_,-.06-1.0*tl*t+cut+(.05*u*sg*t if t>.99 else 0),.03+.07*math.sin(t*5+sg)*t-.05*abs(u))
            if drape is not None:G=drape(G)
            g=gnorm(G);add(name,G,np.stack([(reg(t_,v,np.array([0,.5,1])) if pal else reg(t_,np.array([0,.5,1]),v)) for v in np.linspace(0,1,nt)]),mt,g if (g*unit(Zo)).sum()>0 else -g,wf if tw is None else tw)
    if knot:
        G=np.zeros((4,4,3))
        for i,v in enumerate(np.linspace(-1,1,4)):
            for j,u in enumerate(np.linspace(-1,1,4)):G[i,j]=P3(u*.115*(1-.12*(1-abs(v))),v*.15,.10+.10*math.sqrt(max(0,1-(abs(u)**2.5)*.9))*math.sqrt(max(0.05,1-(abs(v)**2.5)*.9)))
        g=gnorm(G);add(name,G,np.stack([reg(MM['knot'],np.linspace(0,1,4),1-(v+1)/2) for v in np.linspace(-1,1,4)]),mt,g if (g*unit(Zo)).sum()>0 else -g,wf)
def star3(c,X,Y,Zo,r,d,w,k=.52,name='stars'):
    X,Y,Zo=map(unit,(X,Y,Zo));vs=[c+Zo*d];
    for i in range(10):a_=i*PI/5;q=r if i%2==0 else r*k;vs.append(c+X*q*math.sin(a_)+Y*q*math.cos(a_)+Zo*d*.18)
    for i in range(10):a_=i*PI/5;q=r if i%2==0 else r*k;vs.append(c+(X*q*math.sin(a_)+Y*q*math.cos(a_))*.96-Zo*d*.4)
    vs=np.array(vs);fs=[];
    # facets: separate vertices so the points stay crisp
    for i in range(10):
        j=(i+1)%10;t=[vs[0],vs[1+j],vs[1+i]];n_=np.cross(t[1]-t[0],t[2]-t[0]);t=t if n_@Zo>0 else [t[0],t[2],t[1]];rawadd(name,t,[(0,1,2)],[[(4,4)]*3],METAL,w)
        q=[vs[1+i],vs[1+j],vs[11+j],vs[11+i]];n_=np.cross(q[1]-q[0],q[2]-q[0]);q=q if n_@(q[0]+q[1]-2*c)>0 else q[::-1];rawadd(name,q,[(0,1,2,3)],[[(4,4)]*4],METAL,w)
ABV=BVHTree.FromPolygons(vec,[f for f in BF if min(aw[list(f)])>.5])
def arm_frame(nm):
    """tools of one arm ('left' or 'right'): J0 J1 J2 joints, ax ax2 directions, L1 L2 lengths, ou fw (ou2 f2 on the forearm) cross directions, armr(c,axis,p) skin radius, armw(shoulder) upper-arm weights"""
    s=1 if nm=='left' else -1;J0,J1,J2=[JT[nm+x] for x in('UpperArm','LowerArm','Hand')];ax=unit(J1-J0);L1=np.linalg.norm(J1-J0);ou=unit(np.array([s*1.,0,0])-ax*(ax[0]*s));fw=np.cross(ax,ou)*-s;ax2=unit(J2-J1);L2=np.linalg.norm(J2-J1)
    if fw[1]>0:fw=-fw
    def armr(c,axx,p):
        d=ou*math.cos(p)+fw*math.sin(p);d=unit(d-axx*(d@axx));h=ABV.ray_cast(Vector(c+d*.12),Vector(-d),.12);return .12-h[3] if h[0] else .03
    def armw(shc=0):
        def f(v,i=0,j=0):
            t=(v-J0)@ax;u=float(ss(-.035,.030,t));l=float(ss(L1-.02,L1+.02,t));return norm({nm+'Shoulder':(1-u)*.7,'upperChest':(1-u)*.3,nm+'UpperArm':u*(1-l),nm+'LowerArm':u*l})
        return f
    ou2=unit(ou-ax2*(ou@ax2));f2=unit(np.cross(ax2,ou2));f2=f2 if f2@fw>0 else -f2
    from types import SimpleNamespace as NS_;return NS_(s=s,nm=nm,J0=J0,J1=J1,J2=J2,ax=ax,ax2=ax2,L1=L1,L2=L2,ou=ou,fw=fw,ou2=ou2,f2=f2,armr=armr,armw=armw)
def hand_frame(nm):
    """4x4 matrix, palm frame -> rest coordinates: origin at the centre of the palm, +Y towards the fingers, +Z out of the back of the hand, +X = Y x Z (the thumb side of the left hand, the little finger side of the right one)"""
    b=ARM.data.bones[nm+'Hand'];M=np.array(ARM.matrix_world@b.matrix_local);k=JT[nm+'MiddleProximal'];y=unit(k-JT[nm+'Hand']);z=unit(M[:3,2]-y*(M[:3,2]@y));M[:3,0]=np.cross(y,z);M[:3,1]=y;M[:3,2]=z
    c=JT[nm+'Hand']*.35+k*.65;h=ABV.ray_cast(Vector(c-z*.06),Vector(z),.08);M[:3,3]=np.array(h[0]) if h[0] else c-z*.012;return M
SHOE=compile(open(H+'/shoe.py').read(),'shoe.py','exec')
def blouse(r_,ev=(-.42,-.10,.20,.52,1.10),off=.0035,nb=40,mat=TRIM,armk=.55):
    """close upper body from under the chest to the neck, painted on atlas region r_: u 0 front .. 1 back"""
    ev=np.array(ev,float);pb=np.arange(nb)/nb*2*PI;p1=np.append(pb,2*PI);P_,E_=np.meshgrid(pb,ev);G=sh(P_,E_,off);q=np.where(np.arange(nb+1)<=nb//2,p1,2*PI-p1)/PI
    add('blouse',G,np.stack([reg(r_,q,1-(e-ev[0])/(ev[-1]-ev[0])) for e in ev]),mat,None,bodyw(armk),True)
nc=24;pc=np.arange(nc)/nc*2*PI;ring=lambda r,d,z,y:np.stack([r*np.sin(pc),y-d*np.cos(pc),np.full(nc,z)-.004*np.cos(pc)],-1)
def collar(r_,mat=TRIM):
    """standing collar round the neck, region r_"""
    G=np.array([*[ring(a_:=nr_0+.004,a_+.0012,z_,y_) for z_,y_,nr_0 in((Z(1.3385),.0105,.0352),(Z(1.327),.0110,max(.0350,nk(Z(1.327))-.001)),(Z(1.313),.0118,max(.036,nk(Z(1.3115)))),(Z(1.2975),.012,nk(Z(1.299))+.0026))]]);p1c=np.linspace(0,1,nc+1);add('collar',G,np.stack([reg(r_,p1c,v) for v in(0,.3,.7,1)]),mat,None,bodyw(0),True)
fx,fz=np.array([1.,0,0]),np.array([0,0,1.]);FR=np.array([0,-1.,0])
if 'rloop' in P.R:ROSE=dict(loop=P.R['rloop'],tail=P.R['rtail'],knot=P.R['rknot'])
def shoe(nm,bow=True):
    """the strap shoe on the foot of side nm (regions shoe, sole, rribbon ...); also sets FEET, the hidden part of the stocking"""
    A=arm_frame(nm);g=dict(globals());g.update(s=A.s,nm=nm,ax=A.ax,J0=A.J0,J1=A.J1,J2=A.J2,SHOE_BOW=bow);exec(SHOE,g);globals()['FEET']=g['FEET']
