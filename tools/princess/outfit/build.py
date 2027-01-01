"""Builds outfit.blend on the body: python build.py [body.blend] [out.blend]"""
import bpy,sys,os,json,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import pattern as P
a=[x for x in sys.argv[1:] if x.endswith('.blend')];SRC=os.path.abspath(a[0] if a else H+'/../body/body.blend');OUT=os.path.abspath(a[1] if len(a)>1 else H+'/outfit.blend')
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
TORSO=BVHTree.FromPolygons(vec,[f for f in BF if max(aw[list(f)])<.5 and BV[list(f)][:,2].min()>.62 and BV[list(f)][:,2].max()<1.34]);KD=KDTree(len(BV))
for i,v in enumerate(vec):KD.insert(v,i)
KD.balance()
_zs=np.linspace(.80,1.30,51);_ph=np.arange(72)/72*2*PI;CY=.008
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
def skirtw(z0=.945):                                                       # hips at the waist, then eight hanging chains
    bw=bodyw(0)
    def f(p,i=0,j=0):
        z=p[2];ph=math.atan2(p[0],-(p[1]-CY))%(2*PI);u=ph/(2*PI)*NCH;a0=int(u)%NCH;g=u-int(u);g=g*g*(3-2*g);top=float(ss(1.003,.915,z));low=float(ss(.80,.64,z));o={}
        if top<1:
            for n,x in bw(p).items():o[n]=o.get(n,0)+x*(1-top)
        for c,x in((a0,1-g),((a0+1)%NCH,g)):
            o[f'skirt_{c}_1']=o.get(f'skirt_{c}_1',0)+top*x*(1-low);o[f'skirt_{c}_2']=top*x*low
        return norm(o)
    return f
# ------------------------------------------------------------------ skirts
cinch=lambda p,z:(.0025+.0070*np.sin(p)**2)*np.exp(-((z-1.022)/.058)**2)      # the waist is drawn in a little
def prof(p,z):                                                             # common bell
    p=np.asarray(p,float);zb=P.waistz(np.where(np.mod(p,2*PI)>PI,2*PI-np.mod(p,2*PI),np.mod(p,2*PI)));d=np.maximum(zb-z,0);r0=torso(p,np.minimum(z,zb)*0+1.003)
    r0=r0-cinch(p,1.003)*np.exp(-(d/.05)**2)
    return (r0+.003+(.158*(1-np.exp(-d/.16))+.098*d)*(1-.10*np.cos(p)**2))
def wrapabs(p):p=np.mod(p,2*PI);return np.where(p>PI,2*PI-p,p)
def tier(name,key,z0,z1,per,rows,off,amp,lip,pw=1.3,hide=None):
    n=P.WV[key];T=P.TILES[key];cols=n*T*per;tv=np.linspace(0,1,rows)**.9;u_t=[]
    # columns sit on valleys and crowns of the painted gathers
    for t in range(T):
        for i in range(n):
            a,b=P.unwarp(i/n,n),P.unwarp((i+1)/n,n)
            for q in range(per):u_t.append(t+a+(b-a)*q/per)
    u_t=np.array(u_t);p=u_t/T*2*PI;wave=-np.cos(2*PI*np.tile(np.arange(per*n)/per,T));G=[]
    wv2=np.sign(wave)*np.abs(wave)**.8
    for t in tv:
        zz=z0(p)*(1-t)+z1(p)*t;r=prof(p,zz)+off+amp*t**pw*wv2+lip*t**3;G.append(pol(p,zz-.005*t*wv2*(t>.9),r))
    G=np.array(G);base=np.array([pol(p,z0(p)*(1-t)+z1(p)*t,prof(p,z0(p)*(1-t)+z1(p)*t)+off+lip*t**3) for t in tv]);nn=unit(gnorm(G,True)*.45+gnorm(base,True)*.55)
    uu=np.append(u_t,u_t[0]+T);uv=reg(P.R[key],0,np.repeat(tv[:,None],len(uu),1),2);tx=P.R[key];w=tx[2]-tx[0]
    # each wave belongs to one tile copy
    cu=np.empty((rows,cols),object)
    b=len(V);wf=skirtw();cnt=0
    for i in range(rows):
        for j in range(cols):V.append(G[i,j]);N.append(nn[i,j]);W.append(wf(G[i,j]));C.append((1. if i==rows-1 else .25,float(.72+.28*ss(0,.5,tv[i])),1))
    for i in range(rows-1):
        for j in range(cols):
            if hide is not None and hide(p[j],G[i+1,j,2]):continue
            k=(j+1)%cols;t=j//(n*per);q=[(i,j,u_t[j]-t),(i+1,j,u_t[j]-t),(i+1,k,uu[j+1]-t),(i,k,uu[j+1]-t)];A=[G[x,y] for x,y,_ in q];fn=np.cross(A[2]-A[0],A[3]-A[1])
            if fn@nn[i,j]<0:q=q[::-1]
            F.append([b+x*cols+y for x,y,_ in q]);UV.append([(tx[0]+min(max(u,0.0005),.9995)*w,uv[x,0][1]) for x,_,u in q]);MT.append(TRIM);cnt+=2
    RNG.setdefault(name,[]).append((b,len(V)));ST[name]=cnt
back=lambda p:.5-.5*np.cos(wrapabs(p))
tier('tier2','tier2',lambda p:.60-0*p,lambda p:.478-.012*back(p),6,4,-.010,.0140,.022)
tier('tier1','tier1',lambda p:P.waistz(wrapabs(p))-.004,lambda p:.552-.006*back(p),6,7,-.004,.0095,.008,hide=lambda p,z:z>float(np.interp(abs(wrapabs(p)),P.edge()[:,0],P.edge()[:,1]))+.075)
# overskirt: fan of columns from the waist to the curved edge, one half at a time
E=P.edge(1400);rE=prof(E[:,0],E[:,1])+.034;ds=np.hypot(np.diff(E[:,0])*(rE[1:]+rE[:-1])/2,np.diff(E[:,1]));S=np.concatenate([[0],np.cumsum(ds)]);nh=46
tg=np.stack([np.gradient(E[:,0])*rE,np.gradient(E[:,1])],1);tg=unit(tg);nin=np.stack([-tg[:,1],tg[:,0]],1);BW_=.037
sj=np.linspace(0,1,nh+1)**1.0*S[-1];ej=np.stack([np.interp(sj,S,E[:,0]),np.interp(sj,S,E[:,1])],1);nj=unit(np.stack([np.interp(sj,S,nin[:,0]),np.interp(sj,S,nin[:,1])],1));rj=np.interp(sj,S,rE)
in_=ej+np.stack([nj[:,0]*BW_/rj,nj[:,1]*BW_],1);in_[-1,0]=PI;in_[0]=ej[0]+[BW_*.9/rj[0],.012]
ptop=ej[0,0]+(ej[:,0]-ej[0,0])*(.72+.28*ej[:,0]/PI);ptop=np.maximum(ptop,np.linspace(0,in_[0,0]+.001,nh+1)*0+in_[0,0]*np.linspace(1,1,nh+1)+np.linspace(0,.02,nh+1))
ptop[-1]=PI;top=np.stack([ptop,P.waistz(ptop)+.004],1);tr=np.array([0,.10,.24,.42,.62,.82,1.])
def osurf(p,z,s=1):
    d=np.maximum(P.waistz(p)-z,0);r=prof(p,z)+.003+.017*ss(0,.07,d)+.0135*ss(.05,.33,d)*P.foldwave(p)+.014*ss(.2,.40,d);return pol(p*s,z,r)
def onorm(p,z,s):
    e=.02;f=lambda p,z:pol(p*s,z,prof(p,z)+.003+.017*ss(0,.07,P.waistz(p)-z)+.0135*.5*ss(.05,.33,P.waistz(p)-z)*P.foldwave(p)+.014*ss(.2,.40,P.waistz(p)-z));return unit(np.cross(f(p+e,z)-f(p-e,z),f(p,z+.01)-f(p,z-.01))*s)
MO=P.M['over'];uvo=lambda p,z:np.stack([MO[0]+2+p/PI*(MO[2]-MO[0]-4),MO[1]+np.clip((P.ZT-z)/(P.ZT-P.ZB),0,1)*(MO[3]-MO[1])],-1)
for s in(1,-1):
    Q=np.array([top*(1-t)+in_*t for t in tr]);p,z=Q[...,0],Q[...,1];Gs=np.concatenate([osurf(p,z,s),(osurf(ej[:,0],ej[:,1],s)-onorm(ej[:,0],ej[:,1],s)*.0012)[None]]);p,z=np.vstack([p,ej[:,0]]),np.vstack([z,ej[:,1]]);add('overskirt',Gs,uvo(p,z),MAIN,onorm(p,z,s),skirtw(),line=.9)
    b0=osurf(in_[:,0],in_[:,1],s);b1=osurf(ej[:,0],ej[:,1],s);nb=onorm(ej[:,0],ej[:,1],s);b0=b0+nb*.0012;b1=b1+nb*.0012;mid=(b0+b1)/2+nb*.0022;G=np.stack([b0-nb*.002,b0+nb*.0006,mid,b1+nb*.0008,b1-nb*.0006]);bx=P.R['border'];uu=sj/S[-1]*max(.5,round(S[-1]/(BW_*2048/100)*2)/2)    # whole moon cycles
    # tile copies split at whole repeats: columns at the seam are shared, faces pick their own copy
    bb=len(V);wf=skirtw()
    vr=[0.0,.02,.5,.98,1.]
    for i in range(5):
        for j in range(nh+1):V.append(G[i,j]);N.append(nb[j]);W.append(wf(G[i,j]));C.append((1,1,1))
    for i in range(4):
        for j in range(nh):
            t=int((uu[j]+uu[j+1])/2);q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];A=[G[x,y] for x,y in q];fn=np.cross(A[2]-A[0],A[3]-A[1])
            if fn@nb[j]<0:q=q[::-1]
            F.append([bb+x*(nh+1)+y for x,y in q]);UV.append([(np.clip(uu[y]-t,0,1)*2048,bx[1]+2+vr[x]*(bx[3]-bx[1]-4)) for x,y in q]);MT.append(TRIM)
    RNG.setdefault('border',[]).append((bb,len(V)));ST['border']=ST.get('border',0)+4*nh*2
# ------------------------------------------------------------------ bodice and blouse
nb=40;pb=np.arange(nb)/nb*2*PI;ap=wrapabs(pb);rb=8;tv=np.linspace(0,1,rb);zt=P.bodtop(ap);zw=P.waistz(ap)-.007
def taut(p,z):r=np.array([torso(p+o,z) for o in(-.16,-.08,0,.08,.16)]);return np.maximum(r[2],r.mean(0))
def bodr(p,z):
    return bodr0(p,z)-cinch(p,z)
def bodr0(p,z):
    r=taut(p,z);d=np.maximum(P.waistz(wrapabs(p))+.014-z,0);return r+.0085+8.*d*d+.17*d
ZZ=zt*(1-tv[:,None])+zw*tv[:,None];G=pol(pb[None],ZZ,bodr(pb[None],ZZ));MB=P.M['bodice']
def uvb(p,z):
    q=np.where(np.arange(len(p))<=nb//2,p,2*PI-p);return np.stack([MB[0]+2+np.broadcast_to(q,z.shape)/PI*(MB[2]-MB[0]-4),MB[1]+np.clip((P.ZBT-z)/(P.ZBT-P.ZBB),0,1)*(MB[3]-MB[1])],-1)
p1=np.append(pb,2*PI);add('bodice',G,uvb(p1,np.concatenate([ZZ,ZZ[:,:1]],1)),MAIN,None,bodyw(0),True)
def band(name,C_,nr,up,w,t,key,uvrep=1.,mat=TRIM,wf=None,wrap=True,line=.6,R_=None):        # raised ribbon along a closed curve
    G=np.stack([C_+up*(w*.5)-nr*.001,C_+up*(w*.45)+nr*t,C_-up*(w*.45)+nr*t,C_-up*(w*.5)-nr*.001]);n=len(C_);r=R_ or P.R[key];u=np.linspace(0,1,n+1 if wrap else n);uv=np.stack([reg(r,u,v) for v in(.02,.12,.88,.98)]);nn=np.stack([unit(nr+up*.5),unit(nr+up*.25),unit(nr-up*.25),unit(nr-up*.5)]);add(name,G,uv,mat,nn,wf,wrap,line=line)
zup=np.tile([0,0,1.],(nb,1));rad=pol(pb,0*pb,1.)-[0,CY,0]
band('bodytrim',pol(pb,zt,bodr(pb,zt))+rad*.0005,rad,zup,.0058,.0022,'goldband',wf=bodyw(0));band('bodytrim',pol(pb,zw+.001,bodr(pb,zw)),rad,zup,.0066,.0024,'goldband',wf=bodyw(0))
# blouse and the ruffled yoke follow the chest from above: angles phi around, e = elevation seen from the chest centre
CC=np.array([0,.008,1.165])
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
    n=P.WV[key];T=P.TILES[key];u_=np.array([t+P.unwarp(i/n,n)+(P.unwarp((i+1)/n,n)-P.unwarp(i/n,n))*q/per for t in range(T) for i in range(n) for q in range(per)]);p=u_/T*2*PI;wv=-np.cos(2*PI*np.tile(np.arange(per*n)/per,T));tt=np.linspace(0,1,rows);G=[];B=[]
    for t in tt:
        e=e0(p)*(1-t)+e1(p)*t;G.append(sh(p,e-.035*t*wv*(t>.9),off+amp*t**1.1*(.9+wv)+lift*t**2));B.append(sh(p,e,off+amp*t+lift*t*t))
    G,B=np.array(G),np.array(B)
    if key=='yokeA':                                     # gathered into the collar seam
        rs=nk(1.299)+.0008
        for g_ in(G,B):
            d0=np.stack([rs*np.sin(p),.012-(rs+.001)*np.cos(p),np.full(len(p),1.3010)],-1)-g_[0]
            for i,t in enumerate(tt):g_[i]+=d0*(1-t)**2.2
    nn=unit(gnorm(G,True)*.45+gnorm(B,True)*.55);cols=len(p);uu=np.append(u_,T);b=len(V);wf=bodyw(.35);x0,y0,x1,y1=P.R[key]
    for i in range(rows):
        for j in range(cols):V.append(G[i,j]);N.append(nn[i,j]);W.append(wf(G[i,j]));C.append((1. if i==rows-1 else .3,1.,1))
    for i in range(rows-1):
        for j in range(cols):
            k=(j+1)%cols;t=j//(n*per);q=[(i,j,uu[j]-t),(i+1,j,uu[j]-t),(i+1,k,uu[j+1]-t),(i,k,uu[j+1]-t)];A=[G[x,y] for x,y,_ in q]
            if np.cross(A[2]-A[0],A[3]-A[1])@nn[i,j]<0:q=q[::-1]
            F.append([b+x*cols+y for x,y,_ in q]);UV.append([(x0+1+np.clip(u,0,1)*(x1-x0-2),y0+2+tt[x]*(y1-y0-4)) for x,_,u in q]);MT.append(TRIM)
    ST[key]=(rows-1)*cols*2;RNG.setdefault(key,[]).append((b,len(V)))
fr=lambda p:np.exp(-(wrapabs(p)/.75)**2);sd_=lambda p:np.exp(-((wrapabs(p)-PI/2)/.50)**2);bk=lambda p:np.exp(-((wrapabs(p)-PI)/.8)**2)
yoke('yokeB',lambda p:.80+0*p,lambda p:.10+.27*sd_(p)-.02*fr(p)+.16*bk(p),.0065,.0052,6,3,.007)
yoke('yokeA',lambda p:1.06+0*p,lambda p:.48+.10*sd_(p)-.06*fr(p)+.05*bk(p),.0120,.0050,6,4,.009)
# collar
nc=24;pc=np.arange(nc)/nc*2*PI;ring=lambda r,d,z,y:np.stack([r*np.sin(pc),y-d*np.cos(pc),np.full(nc,z)-.004*np.cos(pc)],-1)
G=np.array([*[ring(a_:=nr_0+.004,a_+.0012,z_,y_) for z_,y_,nr_0 in((1.3385,.0105,.0352),(1.327,.0110,max(.0350,nk(1.327)-.001)),(1.313,.0118,max(.036,nk(1.3115))),(1.2975,.012,nk(1.299)+.0026))]]);p1c=np.linspace(0,1,nc+1);add('collar',G,np.stack([reg(P.R['collar'],p1c,v) for v in(0,.3,.7,1)]),TRIM,None,bodyw(0),True)
Cn=ring(max(.0362,nk(1.3155))+.0032,max(.0372,nk(1.3155))+.0042,1.3155,.0115);nr=unit((Cn-[0,.012,0])*[1,1,0]);band('necktie',Cn,nr,np.tile([0,0,1.],(nc,1)),.0125,.0022,'ribbon',mat=MAIN,wf=bodyw(0),R_=P.M['ribbon'])
def frill(name,key,C0,ax,nr_,L,fl,amp,per,rows,wf,tiles,line=.35,rr=None,curl=0):
    """gathered strip around a closed curve function C0(u)->pos, outward nr_(u), falling along ax."""
    n=P.WV[key];u_=np.array([t+P.unwarp(i/n,n)+(P.unwarp((i+1)/n,n)-P.unwarp(i/n,n))*q/per for t in range(tiles) for i in range(n) for q in range(per)]);uu=np.append(u_,tiles);p=u_/tiles*2*PI;wv=-np.cos(2*PI*np.tile(np.arange(per*n)/per,tiles));c0=C0(p);nr=nr_(p);tt=np.linspace(0,1,rows);ln=L(p) if callable(L) else np.full(len(p),L)
    G=np.array([c0+ax*(ln*t)[:,None]+nr*(fl*t**1.0+amp*t*wv)[:,None] for t in tt]);B=np.array([c0+ax*(ln*t)[:,None]+nr*(fl*t) for t in tt]);nn=unit(gnorm(G,True)*.45+gnorm(B,True)*.55)
    if (nn*nr[None]).sum()<0:nn=-nn
    x0,y0,x1,y1=P.R[key];cols=len(p);b=len(V)
    for i in range(rows):
        for j in range(cols):V.append(G[i,j]);N.append(nn[i,j]);W.append(wf(G[i,j],tt[i],p[j]));C.append((1. if i==rows-1 else line,1,1))
    for i in range(rows-1):
        for j in range(cols):
            k=(j+1)%cols;t=j//(n*per);q=[(i,j,uu[j]-t),(i+1,j,uu[j]-t),(i+1,k,uu[j+1]-t),(i,k,uu[j+1]-t)];A=[G[x,y] for x,y,_ in q]
            if np.cross(A[2]-A[0],A[3]-A[1])@nn[i,j]<0:q=q[::-1]
            F.append([b+x*cols+y for x,y,_ in q]);UV.append([(x0+1+np.clip(u,0,1)*(x1-x0-2),y0+2+tt[x]*(y1-y0-4)) for x,_,u in q]);MT.append(TRIM)
    ST[name]=ST.get(name,0)+(rows-1)*cols*2;RNG.setdefault(name,[]).append((b,len(V)))
frill('neckfrill','neckfrill',lambda p:np.stack([.0388*np.sin(p),.0105-.0400*np.cos(p),1.336-.004*np.cos(p)],-1),np.array([0,0,1.]),lambda p:np.stack([np.sin(p),-np.cos(p),0*p],-1),lambda p:.0125-.002*np.cos(p),.0085,.0026,3,2,lambda v,t,p:{'neck':1.},2)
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
fx,fz=np.array([1.,0,0]),np.array([0,0,1.]);FR=np.array([0,-1.,0])
def chestpt(z,o):r=float(bodr(np.array([0.]),np.array([z]))[0]);return np.array([0,CY-r-o,z])
bw0=bodyw(0)
for z in(1.118,1.078,1.038):star3(chestpt(z,.0012),fx,fz,unit([0,-1,.06]),.0092,.0046,bw0)
pc_=sh(np.array([0.]),np.array([.66]),.034)[0];zn=unit([0,-1,.35]);yy=unit(np.cross(zn,fx));yy=yy if yy[2]>0 else -yy
bow('chestbow',pc_,fx,yy,zn,.056,True,bw0,nu=6,nv=4,knot=False,spread=.26,tl=.95,nt=4)
star3(pc_+zn*.0125,fx,yy,zn,.0185,.005,bw0,k=.66)
g=[];cg=pc_+zn*.0150;ng=10;vs=[cg+zn*.0058]+[cg+(fx*math.sin(i/ng*2*PI)+yy*math.cos(i/ng*2*PI))*.0062+zn*.0042 for i in range(ng)]+[cg+(fx*math.sin(i/ng*2*PI)+yy*math.cos(i/ng*2*PI))*.0092-zn*.001 for i in range(ng)]
gr=P.R['gem'];guv=lambda v:((gr[0]+gr[2])/2+(v-cg)@fx/.0094*88,(gr[1]+gr[3])/2-(v-cg)@yy/.0094*88);fs=[];
for i in range(ng):j=(i+1)%ng;fs+=[(0,1+i,1+j),(1+i,11+i,11+j,1+j)]
vs=np.array(vs);fs=[f if np.cross(vs[f[1]]-vs[f[0]],vs[f[2]]-vs[f[0]])@zn>0 else f[::-1] for f in fs];rawadd('gem',vs,fs,[[guv(vs[i]) for i in f] for f in fs],TRIM,bw0,line=.5)
# back bow, its tails ride on the skirt chains
zc=1.004;rb_=float(bodr(np.array([PI]),np.array([zc]))[0]);cb=np.array([0,CY+rb_+.012,zc-.004])
_ts=skirtw()
def tailw(v,i=0,j=0):                                                      # the tails lie on the overskirt and move with it
    return _ts(np.array([v[0],max(v[1],CY+.05),v[2]]))
def drape(G):
    for i in range(len(G)):
        for j in range(3):
            v=G[i,j];p=math.atan2(v[0],-(v[1]-CY));y_=osurf(np.array([min(abs(p),PI-.0)]),np.array([min(v[2],.993)]))[0];r=np.hypot(y_[0],y_[1]-CY)+.010+.006*(j==1);q=v[0]/max(r,abs(v[0])+1e-4);v[1]=max(CY+r*math.sqrt(max(0,1-q*q)),CY+rb_+.012)
    return G
bow('backbow',cb,-fx,unit([0,.10,1]),unit([0,1,-.05]),.135,True,bw0,nu=8,nv=6,tw=tailw,spread=.36,tl=2.25,nt=7,droop=.10,drape=drape,pal=P.R)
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
    tb=.150;nu=36;th=np.arange(nu)/nu*2*PI;tv=np.array([0,.06,.15,.29,.46,.63,.78,.91,1.]);rr=__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator([0,.07,.18,.34,.52,.70,.85,.95,1.],[.041,.0535,.0625,.0695,.0720,.0690,.0585,.0450,.0395])(tv);G=[]
    for t,r in zip(tv,rr):
        c=J0+ax*(-.022+(tb+.022)*t)+ou*(.007*math.sin(PI*t))*1.;k=1+.05*np.cos(th)-.17*np.clip(-np.cos(th),0,1)*(1-t*.6);pl=.0017*np.cos(th*6+.9*math.sin(3*t))*(abs(t-.5)*2)**1.6
        G.append(c+np.outer(np.cos(th)*(r*k+pl),ou)+np.outer(np.sin(th)*(r*k*.96+pl),fw)+ax[None]*(.012*np.clip(-np.cos(th),0,1)*(t<.3)*(1-t/.3))[:,None])
    G=np.array(G);ctr=G.mean(1,keepdims=True);nn=gnorm(G,True);nn=nn if (nn*(G-ctr)).sum()>0 else -nn;nn=unit(nn*.75+unit(G-ctr)*.25);add('puff',G,np.stack([reg(P.R['puff'],np.linspace(0,1,nu+1),v) for v in np.interp(tv,[0,1],[0,1])]),TRIM,nn,armw(0),True)
    cb_=J0+ax*(tb+.003);t22=np.arange(22)/22*2*PI;nr=np.outer(np.cos(t22),ou)+np.outer(np.sin(t22),fw);band('sleeveband',cb_+nr*.0385,nr,np.tile(-ax,(22,1)),.0155,.0030,'ribbon',mat=MAIN,wf=armw(0),R_=P.M['ribbon'])
    for o_ in(-.0088,.0088):pass
    def fw_(v,t,p,nm=nm,s=s):
        k=.75*float(ss(.1,1,t));c=math.cos(p);a_=max(0,c)+.001;b_=max(0,-c)+.001;q=a_+b_;return norm({nm+'UpperArm':1-k,f'sleeve_{nm}_outer':k*a_/q,f'sleeve_{nm}_inner':k*b_/q})
    nr_=lambda p:np.outer(np.cos(p),ou)+np.outer(np.sin(p),fw)
    frill('frill','frill',lambda p:J0+ax*(tb+.006)+nr_(p)*.0375,ax,nr_,lambda p:.050+.012*np.clip(-np.cos(p),0,1),.0215,.0054,6,3,fw_,1)
    bow('sleevebow',cb_+ou*.0455*.80+fw*.0455*.62,unit(np.cross(unit(ou*.8+fw*.62),ax))*1.,-ax,unit(ou*.8+fw*.62),.026,True,armw(0),nu=4,nv=3,spread=.34,tl=.95,nt=3)
    # wrist ribbon and frill
    cw=J1+ax2*(L2-.020);fw2=fw;ou2=unit(ou-ax2*(ou@ax2));f2=unit(np.cross(ax2,ou2));f2=f2 if f2@fw>0 else -f2;th2=np.arange(14)/14*2*PI;rw=np.array([armr(cw,ax2,p) for p in th2]).mean()+.0035;n2=lambda p:np.outer(np.cos(p),ou2)+np.outer(np.sin(p),f2);lw={nm+'LowerArm':1.}
    band('wristband',cw+n2(th2)*rw,n2(th2),np.tile(-ax2,(14,1)),.0095,.0022,'ribbon',mat=MAIN,wf=lw,R_=P.M['ribbon'])
    frill('wristfrill','wrist',lambda p:cw+ax2*.002+n2(p)*(rw-.001),ax2,n2,.0225,.0125,.0034,3,2,lambda v,t,p:lw,1)
    exec(SHOE)
print('SKIRTW',{z:[round(max(float(np.linalg.norm(osurf(np.array([q]),np.array([z]))[0][:2]-[0,CY])) for q in np.radians(np.arange(a_-12,a_+13,3))),3) for a_ in(40,60,80,95)] for z in(.85,.80,.75,.70,.65,.60)})
ST['TOTAL']=sum(ST.values());exec(open(H+'/finish.py').read())
