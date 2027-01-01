"""Builds outfit.blend on the body: python build.py [body.blend] [out.blend]"""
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
exec(compile(open(H+'/skirt.py').read(),'skirt.py','exec'))
# ------------------------------------------------------------------ bodice and blouse
nb=40;pb=np.arange(nb)/nb*2*PI;ap=wrapabs(pb);rb=8;tv=np.linspace(0,1,rb);zt=P.bodtop(ap);zw=P.waistz(ap)-.007
def taut(p,z):r=np.array([torso(p+o,z) for o in(-.16,-.08,0,.08,.16)]);return np.maximum(r[2],r.mean(0))
def bodr(p,z):
    return bodr0(p,z)-cinch(p,z)
def bodr0(p,z):
    r=taut(p,z);d=np.maximum(P.waistz(wrapabs(p))+.014-z,0);return r+.0085+8.*d*d+.17*d
ZZ=zt*(1-tv[:,None])+zw*tv[:,None];G=pol(pb[None],ZZ,bodr(pb[None],ZZ));MB=P.M['bodice']
def uvb(p,z):
    q=np.where(np.arange(len(p))<=nb//2,p,2*PI-p);return np.stack([MB[0]+2+np.broadcast_to(q,z.shape)/PI*(MB[2]-MB[0]-4),MB[1]+np.clip((P.ZBT-P.iZ(z))/(P.ZBT-P.ZBB),0,1)*(MB[3]-MB[1])],-1)
p1=np.append(pb,2*PI);add('bodice',G,uvb(p1,np.concatenate([ZZ,ZZ[:,:1]],1)),MAIN,None,bodyw(0),True)
def band(name,C_,nr,up,w,t,key,uvrep=1.,mat=TRIM,wf=None,wrap=True,line=.6,R_=None):        # raised ribbon along a closed curve
    G=np.stack([C_+up*(w*.5)-nr*.001,C_+up*(w*.45)+nr*t,C_-up*(w*.45)+nr*t,C_-up*(w*.5)-nr*.001]);n=len(C_);r=R_ or P.R[key];u=np.linspace(0,1,n+1 if wrap else n);uv=np.stack([reg(r,u,v) for v in(.02,.12,.88,.98)]);nn=np.stack([unit(nr+up*.5),unit(nr+up*.25),unit(nr-up*.25),unit(nr-up*.5)]);add(name,G,uv,mat,nn,wf,wrap,line=line)
zup=np.tile([0,0,1.],(nb,1));rad=pol(pb,0*pb,1.)-[0,CY,0]
band('bodytrim',pol(pb,zt,bodr(pb,zt))+rad*.0005,rad,zup,.0058,.0022,'goldband',wf=bodyw(0));band('bodytrim',pol(pb,zw+.001,bodr(pb,zw)),rad,zup,.0066,.0024,'goldband',wf=bodyw(0))
# blouse and the ruffled yoke follow the chest from above: angles phi around, e = elevation seen from the chest centre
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
ev=np.array([-.42,-.10,.20,.52,1.10]);P_,E_=np.meshgrid(pb,ev);G=sh(P_,E_,.0035);q=np.where(np.arange(nb+1)<=nb//2,p1,2*PI-p1)/PI
add('blouse',G,np.stack([reg(P.R['blouse'],q,1-(e-ev[0])/(ev[-1]-ev[0])) for e in ev]),TRIM,None,bodyw(.55),True)
def yoke(key,e0,e1,off,amp,per,rows,lift):
    """gathered cape: falls over shoulders and chest following the blouse"""
    p=P.G[key].cols(per);tt=np.linspace(0,1,rows);rs=nk(Z(1.299))+.0046
    def at(p,t,flat):
        e=e0(p)*(1-t)+e1(p)*t;rel=.75 if flat else P.G[key](p,t)[0];g=sh(p,e-(0 if flat else .03*(rel-.7)*ss(.7,1,t)),off+amp*t**1.1*2*rel+lift*t*t)
        if key=='yokeA':g=g+(np.stack([rs*np.sin(p),.012-(rs+.001)*np.cos(p),0*p+Z(1.3010)],-1)-sh(p,e0(p),off))*((1-t)**2.2)[...,None]      # gathered into the collar seam
        return g
    gathered(key,key,p,tt,at,bodyw(.35),.55)
fr=lambda p:np.exp(-(wrapabs(p)/.75)**2);sd_=lambda p:np.exp(-((wrapabs(p)-PI/2)/.50)**2);bk=lambda p:np.exp(-((wrapabs(p)-PI)/.8)**2)
yoke('yokeB',lambda p:.80+0*p,lambda p:.10+.27*sd_(p)-.02*fr(p)+.16*bk(p),.0060,.0048,4,3,.004)
yoke('yokeA',lambda p:1.06+0*p,lambda p:.48+.10*sd_(p)-.06*fr(p)+.05*bk(p),.0100,.0046,4,4,.003)
# collar
nc=24;pc=np.arange(nc)/nc*2*PI;ring=lambda r,d,z,y:np.stack([r*np.sin(pc),y-d*np.cos(pc),np.full(nc,z)-.004*np.cos(pc)],-1)
G=np.array([*[ring(a_:=nr_0+.004,a_+.0012,z_,y_) for z_,y_,nr_0 in((Z(1.3385),.0105,.0352),(Z(1.327),.0110,max(.0350,nk(Z(1.327))-.001)),(Z(1.313),.0118,max(.036,nk(Z(1.3115)))),(Z(1.2975),.012,nk(Z(1.299))+.0026))]]);p1c=np.linspace(0,1,nc+1);add('collar',G,np.stack([reg(P.R['collar'],p1c,v) for v in(0,.3,.7,1)]),TRIM,None,bodyw(0),True)
Cn=ring(max(.0362,nk(Z(1.3155)))+.0032,max(.0372,nk(Z(1.3155)))+.0042,Z(1.3155),.0115);nr=unit((Cn-[0,.012,0])*[1,1,0]);band('necktie',Cn,nr,np.tile([0,0,1.],(nc,1)),.0125,.0022,'ribbon',mat=MAIN,wf=bodyw(0),R_=P.M['ribbon'])
def frill(name,key,C0,ax,nr_,L,fl,amp,per,rows,wf,tiles=1,line=.35):
    """gathered strip around a closed curve C0(p), outward nr_(p), falling along ax"""
    p=P.G[key].cols(per);tt=np.linspace(0,1,rows);ln=L if callable(L) else (lambda p:0*p+L)
    def at(p,t,flat):
        rel=.75 if flat else P.G[key](p,t)[0];n=nr_(np.ravel(p)).reshape(*np.shape(p),3);c=C0(np.ravel(p)).reshape(*np.shape(p),3);return c+ax*((ln(p)*t*(1+(0 if flat else .10*(rel-.75))))[...,None])+n*(fl*t+amp*2*t*(rel-.75))[...,None]
    gathered(name,key,p,tt,at,lambda v,i,j:wf(v,tt[i],p[j]),.55,line)
frill('neckfrill','neckfrill',lambda p:np.stack([.0388*np.sin(p),.0105-.0400*np.cos(p),Z(1.336)-.004*np.cos(p)],-1),np.array([0,0,1.]),lambda p:np.stack([np.sin(p),-np.cos(p),0*p],-1),lambda p:.0125-.002*np.cos(p),.0085,.0026,3,2,lambda v,t,p:{'neck':1.},2)
# ------------------------------------------------------------------ bows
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
ROSE=dict(loop=P.R['rloop'],tail=P.R['rtail'],knot=P.R['rknot'])
fx,fz=np.array([1.,0,0]),np.array([0,0,1.]);FR=np.array([0,-1.,0])
def chestpt(z,o):r=float(bodr(np.array([0.]),np.array([z]))[0]);return np.array([0,CY-r-o,z])
bw0=bodyw(0)
for z in map(Z,(1.122,1.086,1.050)):star3(chestpt(z,.0012),fx,fz,unit([0,-1,.06]),.0092,.0046,bw0)
pc_=sh(np.array([0.]),np.array([.66]),.034)[0];zn=unit([0,-1,.35]);yy=unit(np.cross(zn,fx));yy=yy if yy[2]>0 else -yy
bow('chestbow',pc_,fx,yy,zn,.056,True,bw0,nu=7,nv=5,knot=False,spread=.26,tl=1.05,nt=4,pal=ROSE)
star3(pc_+zn*.0125,fx,yy,zn,.0185,.005,bw0,k=.66)
g=[];cg=pc_+zn*.0150;ng=10;vs=[cg+zn*.0058]+[cg+(fx*math.sin(i/ng*2*PI)+yy*math.cos(i/ng*2*PI))*.0062+zn*.0042 for i in range(ng)]+[cg+(fx*math.sin(i/ng*2*PI)+yy*math.cos(i/ng*2*PI))*.0092-zn*.001 for i in range(ng)]
gr=P.R['gem'];guv=lambda v:((gr[0]+gr[2])/2+(v-cg)@fx/.0094*88,(gr[1]+gr[3])/2-(v-cg)@yy/.0094*88);fs=[];
for i in range(ng):j=(i+1)%ng;fs+=[(0,1+i,1+j),(1+i,11+i,11+j,1+j)]
vs=np.array(vs);fs=[f if np.cross(vs[f[1]]-vs[f[0]],vs[f[2]]-vs[f[0]])@zn>0 else f[::-1] for f in fs];rawadd('gem',vs,fs,[[guv(vs[i]) for i in f] for f in fs],TRIM,bw0,line=.5)
# back bow, its tails ride on the skirt chains
zc=float(Z(.980));rb_=float(bodr(np.array([PI]),np.array([zc]))[0]);cb=np.array([0,CY+rb_+.012,zc-.004])
_ts=skirtw()
def tailw(v,i=0,j=0):                                                      # the tails lie on the overskirt and move with it
    return _ts(np.array([v[0],max(v[1],CY+.05),v[2]]))
def drape(G):
    for i in range(len(G)):
        for j in range(3):
            v=G[i,j];p=math.atan2(v[0],-(v[1]-CY));y_=osurf(np.array([min(abs(p),PI-.0)]),np.array([min(v[2],float(Z(1.)))]))[0];r=np.hypot(y_[0],y_[1]-CY)+.010+.006*(j==1);q=v[0]/max(r,abs(v[0])+1e-4);v[1]=max(CY+r*math.sqrt(max(0,1-q*q)),CY+rb_+.012)
    return G
bow('backbow',cb,-fx,unit([0,.16,1]),unit([0,1,-.10]),.110,True,bw0,nu=8,nv=6,tw=tailw,spread=.40,tl=2.45,nt=7,droop=.50,drape=drape,pal=P.R)
star3(cb+np.array([0,.0285,0]),-fx,fz,np.array([0,1.,0]),.015,.006,bw0)
# moon charm at the point of the bodice
zm=P.waistz(0)-.007;cm=chestpt(zm,.0035);star3(cm+[0,0,-.001],fx,fz,FR,.0105,.0045,bw0)
# ------------------------------------------------------------------ sleeves
SHOE=compile(open(H+'/shoe.py').read(),'shoe.py','exec')
ABV=BVHTree.FromPolygons(vec,[f for f in BF if min(aw[list(f)])>.5])
for s,nm in((1,'left'),(-1,'right')):
    J0,J1,J2=[JT[nm+x] for x in('UpperArm','LowerArm','Hand')];ax=unit(J1-J0);L1=np.linalg.norm(J1-J0);ou=unit(np.array([s*1.,0,0])-ax*(ax[0]*s));fw=np.cross(ax,ou)*-s;ax2=unit(J2-J1);L2=np.linalg.norm(J2-J1)
    if fw[1]>0:fw=-fw
    def armr(c,axx,p):
        d=ou*math.cos(p)+fw*math.sin(p);d=unit(d-axx*(d@axx));h=ABV.ray_cast(Vector(c+d*.12),Vector(-d),.12);return .12-h[3] if h[0] else .03
    def armw(shc):
        def f(v,i=0,j=0):
            t=(v-J0)@ax;u=float(ss(-.035,.030,t));l=float(ss(L1-.02,L1+.02,t));return norm({nm+'Shoulder':(1-u)*.7,'upperChest':(1-u)*.3,nm+'UpperArm':u*(1-l),nm+'LowerArm':u*l})
        return f
    ra=np.array([armr(J0+ax*.09,ax,p) for p in np.linspace(0,2*PI,12)]).mean();ka=ra/.0318;tb=.114*L1/.2919;pp=P.G['puff'].cols(3);nu=len(pp);th=pp            # th 0: outer side of the arm, +-pi under it
    tv=np.array([0,.07,.18,.33,.50,.67,.82,.93,1.]);rr=ka*__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator([0,.07,.18,.34,.52,.70,.85,.95,1.],[.0375,.0455,.0505,.0535,.0540,.0515,.0455,.0385,.0360])(tv);G=[]
    for t,r in zip(tv,rr):
        c=J0+ax*(-.018+(tb+.018)*t)+ou*(.005*math.sin(PI*t));k=1+.05*np.cos(th)-.15*np.clip(-np.cos(th),0,1)*(1-t*.6);pl=.0070*(P.puff(th,t)[0]-1)*ka
        G.append(c+np.outer(np.cos(th)*(r*k+pl),ou)+np.outer(np.sin(th)*(r*k*.96+pl),fw)+ax[None]*(.010*np.clip(-np.cos(th),0,1)*(t<.3)*(1-t/.3))[:,None])
    G=np.array(G);ctr=G.mean(1,keepdims=True);nn=gnorm(G,True);nn=nn if (nn*(G-ctr)).sum()>0 else -nn;nn=unit(nn*.70+unit(G-ctr)*.30);add('puff',G,np.stack([reg(P.R['puff'],np.append(P.uf(pp,0),1.),v) for v in tv]),TRIM,nn,armw(0),True)
    rb_=.0352*ka;cb_=J0+ax*(tb+.002);t22=np.arange(20)/20*2*PI;nr=np.outer(np.cos(t22),ou)+np.outer(np.sin(t22),fw);band('sleeveband',cb_+nr*rb_,nr,np.tile(-ax,(20,1)),.0115,.0026,'rribbon',wf=armw(0))
    def fw_(v,t,p,nm=nm,s=s):
        k=.75*float(ss(.1,1,t));c=math.cos(p);a_=max(0,c)+.001;b_=max(0,-c)+.001;q=a_+b_;return norm({nm+'UpperArm':1-k,f'sleeve_{nm}_outer':k*a_/q,f'sleeve_{nm}_inner':k*b_/q})
    nr_=lambda p:np.outer(np.cos(p),ou)+np.outer(np.sin(p),fw)
    frill('frill','frill',lambda p:J0+ax*(tb+.004)+nr_(p)*(rb_-.001),ax,nr_,lambda p:.036+.008*np.clip(-np.cos(p),0,1),.0165,.0052,4,3,fw_,1)
    bd=unit(ou*.72+fw*.70);bow('sleevebow',cb_+bd*(rb_+.004),unit(np.cross(bd,ax))*1.,-ax,bd,.027,True,armw(0),nu=5,nv=4,spread=.34,tl=1.05,nt=3,pal=ROSE);SLV=(tb,rb_)
    # wrist ribbon and frill
    cw=J1+ax2*(L2-.020);fw2=fw;ou2=unit(ou-ax2*(ou@ax2));f2=unit(np.cross(ax2,ou2));f2=f2 if f2@fw>0 else -f2;th2=np.arange(14)/14*2*PI;rw=np.array([armr(cw,ax2,p) for p in th2]).mean()+.0035;n2=lambda p:np.outer(np.cos(p),ou2)+np.outer(np.sin(p),f2);lw={nm+'LowerArm':1.}
    band('wristband',cw+n2(th2)*rw,n2(th2),np.tile(-ax2,(14,1)),.0095,.0022,'rribbon',wf=lw)
    frill('wristfrill','wrist',lambda p:cw+ax2*.002+n2(p)*(rw-.001),ax2,n2,.0225,.0125,.0034,3,2,lambda v,t,p:lw,1)
    exec(SHOE)
SKR={z:[round(max(float(np.linalg.norm(osurf(np.array([q]),np.array([z]))[0][:2]-[0,CY])) for q in np.radians(np.arange(a_-12,a_+13,3))),3) for a_ in(40,60,80,95)] for z in map(float,Z(np.array([.85,.80,.75,.70,.65,.60])))}
print('SKIRTW',SKR)
ST['TOTAL']=sum(ST.values());exec(open(H+'/finish.py').read())
