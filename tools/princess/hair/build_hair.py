"""Hair, bow, tiara, earrings. Rerun: python build_hair.py [params.json]
Everything is generated from params.json; the only inputs are params.json and paint.py."""
import bpy, json, sys, os, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import paint
from paint import ss, S as TS
from scipy.interpolate import PchipInterpolator as PC
Pm=json.load(open(sys.argv[1] if len(sys.argv)>1 else HERE+'/params.json'))
V=Pm['volume']; CY,CZ,A,B,H=(V[k] for k in('cy','cz','a','b','h')); BK=Pm['back']; SD=Pm['side']; WV=Pm['wave']; FR=Pm['fringe']
rng=np.random.default_rng(Pm['seed']); D=np.deg2rad; CEN=np.array([0,CY,CZ]); RAD=np.array([A,B,H])
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def st(*a): return np.stack(np.broadcast_arrays(*a),-1)
# ---- envelope -------------------------------------------------------------
def nE(p):
    d=(p-CEN)/(RAD*RAD); d[...,2]=np.maximum(d[...,2],.05); return nrm(d)
def SQ(d,n=2.75):
    """unit direction -> fuller (super-ellipsoid) unit shape, only the upper half"""
    f=(np.abs(d)**n).sum(-1)**(-1/n); return d*(1+(f-1)*ss(-.02,.35,d[...,2]))[...,None]
def E(th,ph,off=0.):
    """ellipsoid envelope; th: 0 front, + to +X; ph: polar from crown (radians)"""
    p=CEN+SQ(st(np.sin(th)*np.sin(ph),-np.cos(th)*np.sin(ph),np.cos(ph)))*RAD; return p+nE(p)*np.asarray(off)[...,None]
def volume_normal(p):
    """one smooth normal field shared by every sheet, so overlaps do not show"""
    n=nE(p); r=nrm(st(p[...,0],(p[...,1]-CY+.02)*.9,0*p[...,0]+.02)); k=ss(CZ+.01,CZ-.12,p[...,2])[...,None]; return nrm(n*(1-k)+r*k)
# ---- mesh store -----------------------------------------------------------
class Store:
    def __init__(s): s.P=[];s.N=[];s.UV=[];s.W=[];s.C=[];s.F=[];s.n=0
    def add(s,P,N,UV,W,C,F):
        P=np.broadcast_to(P,(3,)+P.shape[-2:]); s.P.append(P);s.N.append(N);s.UV.append(UV);s.W.append(W);s.C.append(C);s.F.append(np.asarray(F)+s.n);s.n+=P.shape[1]
hair,bow,metal=Store(),Store(),Store()
def gridfaces(nu,nv,flip):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1)); a=(j*nu+i).ravel(); q=np.stack([a,a+1,a+nu+1,a+nu],1)
    return np.concatenate([q[:,[0,2,1]],q[:,[0,3,2]]]) if flip else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def uvbox(box,u,v,mirror=False,pad=3):
    x0,x1,_,_=box; u=1-u if mirror else u; return st((x0+pad+u*(x1-x0-2*pad))/TS,1-v)
def geo_normal(P): return nrm(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
LEN=('mid','short','long')
def sheet(fn,nu,nv,box,v0,v1,bones,mirror=False,form=.35,line=1.,lit=1.,gloss=1.,store=hair,uv=None,outward=True):
    """fn(u,v,which)->points (nv,nu,3) for the three lengths"""
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); P=np.stack([fn(u,v,w) for w in LEN]); g=geo_normal(P[0])
    if outward:
        N=volume_normal(P[0]); sg=np.sign((g*N).sum(-1).mean()) or 1; N=nrm(N*(1-form)+g*sg*form)
    else: sg=1; N=g
    full=lambda x: np.broadcast_to(x(u,v) if callable(x) else x,u.shape)
    T=uvbox(box,u,np.clip(v0+(v1-v0)*v,.002,.9975),mirror) if uv is None else uv(u,v); Ln=full(line); Ln=Ln if Ln.max()<=0 else np.maximum(Ln,.01)
    store.add(P.reshape(3,-1,3),N.reshape(-1,3),T.reshape(-1,2),bones(P[0],u,v),st(Ln,full(lit),full(gloss),1.).reshape(-1,4),gridfaces(nu,nv,sg<0))
# ---- bones ----------------------------------------------------------------
JN=['head'];JP={'head':(Pm['head_pivot'],None,None)}; NB=40
def chain(name,pts,parent='head'):
    for i in range(len(pts)-1):
        b=f'hair_{name}_{i+1}'; JN.append(b); JP[b]=(list(map(float,pts[i])),parent,list(map(float,pts[i+1]))); parent=b
def head_only(P,u=None,v=None):
    w=np.zeros((int(np.prod(P.shape[:-1])),NB)); w[:,0]=1; return w
def along(z,knots):
    k=len(knots); w=np.zeros(z.shape+(k,)); x=np.interp(-z,[-q for q in knots],np.arange(k)); i=np.minimum(x.astype(int),k-2); f=x-i; f=f*f*(3-2*f)
    np.put_along_axis(w,i[...,None],(1-f)[...,None],-1); np.put_along_axis(w,(i+1)[...,None],f[...,None],-1); return w
def chainW(name,knots,z):
    i0=JN.index(f'hair_{name}_1'); L=along(z,knots); W=np.zeros(z.shape+(NB,)); W[...,0]=L[...,0]; W[...,i0:i0+L.shape[-1]-1]=L[...,1:]; return W.reshape(-1,NB)
# ---- back curtain ---------------------------------------------------------
WMAX=D(104)
TIP={'mid':BK['tip_z'],'short':BK['short_tip_z'],'long':BK['long_tip_z']}; STIP={'mid':SD['tip_z'],'short':SD['short_tip_z'],'long':SD['long_tip_z']}
wd=PC([.80,1.03,1.18,1.30,1.38,1.45,1.52,1.7],[.80,.93,1.02,1.0,.92,.90,1,1])
def curtain(w,z,off=0.):
    """w in [-1,1] from ear round the back to ear; z height (<=CZ)"""
    th=np.pi+w*WMAX; x0=A*np.sin(th); y0=CY-B*np.cos(th); a=w*D(82)
    x1=-BK['half_width']*np.sin(a)*wd(z); y1=BK['y']-BK['depth']*(1-np.cos(a))/(1-np.cos(D(82)))-.010*ss(1.33,1.40,z)
    k=ss(CZ-.01,1.285,z); x=x0*(1-k)+x1*k; y=y0*(1-k)+y1*k
    return st(x,y,z)+nrm(st(x,y,0*z))*np.asarray(off)[...,None]
RM=(B+H)/2; PH0=D(50)
def drop(w,q,off,ph0=PH0):
    off=np.asarray(off)*ss(.05,.14,q)-.0035*ss(.05,0,q)
    qe=RM*(np.pi/2-ph0); ph=np.minimum(ph0+q/RM,np.pi/2); return np.where((q<qe)[...,None],E(np.pi+w*WMAX,ph,off),curtain(w,np.minimum(CZ,CZ-(q-qe)),off))
def wave(p,q,phase,amp=1.,cy=.02,on=(.10,.34)):
    a=WV['amp']*amp*ss(*on,q); t=2*np.pi*q/WV['length']+phase; r=nrm(st(p[...,0],p[...,1]-cy,0*q)); s=st(-r[...,1],r[...,0],0*q)
    return p+s*(a*np.sin(t))[...,None]+r*(a*.75*np.cos(t))[...,None]
def tipcurl(p,v,out,side,cy=0.):
    t=ss(.70,1.,v)**1.5; r=nrm(st(p[...,0]*1.2,p[...,1]-cy,0*v)); s=st(-r[...,1],r[...,0],0*v); return p+r*(out*t)[...,None]+s*(side*t)[...,None]+st(0*v,0*v,.30*abs(out)*t)
OC=Pm['outfit_clearance']; ocl=PC(OC['z'],OC['y'])
def clear(p):
    """shift every layer at one place by the same amount, so the innermost stays outside the outfit"""
    z=p[...,2]; zz=np.clip(z,OC['z'][0],OC['z'][-1]); a=np.arcsin(np.clip(p[...,0]/(BK['half_width']*wd(z)*1.02),-1,1)); yi=BK['y']-.022-BK['depth']*(1-np.cos(a))/(1-np.cos(D(82)))
    w_=.010; need=ocl(zz)-OC['side_drop']*ss(.065,.135,np.abs(p[...,0]))-yi; sh=w_*np.log1p(np.exp(np.clip(need/w_,-30,30)))*ss(1.30,1.08,z); return p+st(0*z,sh,0*z)
BX=[-.8,-.4,0,.4,.8]; BZ=[1.44,1.33,1.20,1.06]
for i,w in enumerate(BX): chain(f'back{i+1}',[curtain(np.array(w),np.array(z)) for z in BZ])
def backW(P,u=None,v=None):
    z=P[...,2]; W=np.zeros(z.shape+(NB,)); L=along(z,[1.47,1.385,1.265,1.13]); W[...,0]=L[...,0]; h=BK['half_width']
    kx=[-h*np.sin(D(82)*.8),-h*np.sin(D(82)*.4),0,h*np.sin(D(82)*.4),h*np.sin(D(82)*.8)]; a=np.interp(P[...,0],kx,[4,3,2,1,0]); i=np.minimum(a.astype(int),3);f=a-i
    for c in range(5):
        m=np.where(i==c,1-f,0)+np.where(i+1==c,f,0)
        for l in range(3): W[...,1+c*3+l]=m*L[...,l+1]
    return W.reshape(-1,NB)
QE=RM*(np.pi/2-PH0); LT=.085+QE+CZ-BK['tip_z']
def coher(w): return 1.1*w
def back_lock(w0,hw,off,q0,tz,box,ph=0.,taper=.72,curl=.02,side=0.,nu=4,nv=24,mirror=False,bulge=.008,v0=None,start=None,amp=1.,line=.25):
    def fn(u,v,k):
        Lq=QE+CZ-TIP[k]-tz*(CZ-TIP[k])/(CZ-TIP['mid']); q=q0+(Lq-q0)*v; c=u*2-1; w=w0+c*hw*(1-(1-taper)*ss(.35,1,v))
        p=drop(w,q,off+bulge*(1-c*c)*ss(0,.25,v)*(1-.3*v))
        if start is not None:
            m=ss(0,.17,q-q0)[...,None]; s=np.array(start)+st(c*.022,.008*(1-c*c),-(q-q0)*.25); p=s*(1-m)+p*m+st(0*q,.009*np.sin(np.pi*ss(0,.24,q-q0)),0*q)
        return clear(tipcurl(wave(p,q,coher(w0)+ph,amp),v,curl,side))
    sheet(fn,nu,nv,box,v0 if v0 is not None else (q0+.085)/LT,1.,backW,mirror,line=line,form=.5)
# inner curtain (deeper tone) closes every gap seen from the front
sheet(lambda u,v,k:(lambda q:clear(wave(drop((u*2-1)*.98,q,-.010),q,coher(u*2-1),.7)))(.02+v*(QE+CZ-TIP[k]-.06)),25,13,paint.INNER,.478,1.,backW,form=.1,line=0.,lit=lambda u,v:.80+.20*ss(.25,.6,v),gloss=.1,uv=lambda u,v:uvbox(paint.INNER,1-np.abs((u*3)%2-1),.478+.5195*v))
# lower shell: one continuous sheet under the swept half-up hair
sheet(lambda u,v,k:(lambda q:clear(wave(drop(u*2-1,q,0.),q,coher(u*2-1),1-.6*(u*2-1)**2)))(v*(QE+CZ-TIP[k]-.03)),37,27,paint.SHEET,.14,1.,backW,form=.45,line=.6)
n=15
for i in range(n):
    w0=-.93+1.86*i/(n-1)+rng.normal(0,.012); far=abs(w0)
    back_lock(w0,.105+rng.uniform(-.012,.02),.004+.0035*(i%2)+rng.uniform(0,.002),rng.uniform(0,.01),rng.uniform(-.004,.006)+.030*far**2,paint.LOCKS[(i*3)%4],rng.normal(0,.20),amp=1-.6*far**2,curl=rng.uniform(.004,.010),side=rng.uniform(-.008,.008),mirror=i%2==1)
for i in range(5):
    back_lock(-.6+.3*i,.034,.011,.10+rng.uniform(0,.08),rng.uniform(.01,.04),paint.WISPS[i%3],rng.normal(0,.4),nu=3,nv=18,bulge=.004,curl=.008,side=rng.uniform(-.01,.01),line=0.)
# ---- half-up sweep --------------------------------------------------------
T=Pm['tiara']; BP=np.array(Pm['bow']['pos'])
def band(al,lift=0.,fwd=0.):
    d=(T['forward']+fwd)*np.cos(np.clip(al,-np.pi/2,np.pi/2)).clip(0)**.8; s=np.sqrt(1-(d/B)**2); p=CEN+SQ(st(s*np.sin(al),0*al-d/B,s*np.cos(al)))*RAD; return p+nE(p)*np.asarray(lift)[...,None]
def sweep(u,v,k):
    al=(u*2-1)*D(97); a=nrm((band(al,0,.006)-CEN)/RAD); b=nrm((BP-CEN)/RAD)+st(np.sin(al)*.16,0*al,np.cos(al)*.10); b=nrm(b)
    e=ss(.50,1.,np.abs(u*2-1)); sgn=np.sign(u*2-1); b2=nrm(st(.74*sgn,.52+0*al,-.50+0*al)); b=nrm(b*(1-e[...,None])+b2*e[...,None])
    om=np.arccos(np.clip((a*b).sum(-1),-1,1))[...,None]; t=v[...,None]; d=(np.sin((1-t)*om)*a+np.sin(t*om)*b)/np.sin(om); p=CEN+SQ(nrm(d))*RAD
    puff=.0015+.0065*np.sin(np.pi*np.clip(v*.95+.05,0,1))**.55+.0008*np.sin(al*9)*np.sin(np.pi*v); return p+nE(p)*(puff-.006*ss(.86,1,v)-.0075*ss(.90,1.,np.abs(u*2-1))-.006*e*ss(.55,1,v))[...,None]
sheet(sweep,45,11,paint.SHEET,.0,.40,head_only,form=.45,line=lambda u,v:.6*ss(0,.2,v)*ss(1,.8,v))
for i,w0 in enumerate([-.30,.30,-.2,.2,-.1,.1,0]):
    back_lock(w0,.085 if i<6 else .10,.017+.0035*(i%3),.02,[.055,.065,.035,.045,.012,.006,-.008][i],paint.LOCKS[(i+1)%4],.5+rng.normal(0,.3),start=BP+[w0*.03,-.006,-.006],nv=22,mirror=i%2==0,curl=.012+.012*(i%2),side=rng.uniform(-.02,.02),bulge=.012,v0=.22,line=0.)
# ---- fringe ---------------------------------------------------------------
fh=D(FR['half_deg']); pol=lambda z:np.arccos(np.clip((z-CZ)/H,-1,1))
def fringe(u,v,k):
    th=(u*2-1)*fh; pe=pol(FR['end_z']-FR['side_drop']*np.abs(u*2-1)**2.2-.010); p0=D(FR['start_deg']); ph=p0+(pe-p0)*v
    return E(th,ph,.0007*np.cos(th*9+.6)*ss(.35,.9,v)+.0055*ss(0,.75,v))
sheet(fringe,45,15,paint.FRINGE,.035,.468,head_only,form=.35,line=lambda u,v:.7*ss(.45,.8,v))
# ---- side locks -----------------------------------------------------------
for s,nm in((1,'sideL'),(-1,'sideR')):
    chain(nm,[(s*.104,-.042,1.45),(s*.106,-.048,1.36),(s*.108,-.058,1.28),(s*.110,-.066,1.20)])
IC=Pm['side']['inner_curve']; ICV=PC(IC['z'],IC['x'])
def side_lock(s,th0,hw,off,tz,box,ph,curl,side,lean=0.,mirror=False,cheek=0.,amp=1.,nu=5,ph0=22,taper=.5,push=0.,nv=19):
    nm='sideL' if s>0 else 'sideR'; phase=ph
    def fn(u,v,k):
        p0=D(ph0); qe=RM*(np.pi/2-p0); Lq=qe+CZ-STIP[k]-tz*(CZ-STIP[k])/(CZ-STIP['mid']); q=Lq*v; c=u*2-1
        d=np.maximum(0,q-qe); bo=.0050-.45*off; o=(off+bo)*ss(.008,.055,d)-bo+.007*(1-c*c)*ss(.02,.09,d); ph=np.minimum(p0+q/RM,np.pi/2)
        th=s*(th0+c*hw*(1-(1-taper)*ss(.45,1,v))-D(lean)*ss(-.085,-.005,q-qe)*ss(.125,.035,d))
        z=np.minimum(CZ,CZ-(q-qe)); top=E(th,ph,o); e=E(th,np.full_like(ph,np.pi/2),o)
        k1=ss(.02,.17,d); k2=ss(.15,.30,d); x=e[...,0]*(1-.045*k1+.05*k2)+s*push*k1; y=e[...,1]-.012*k2; kc=cheek*ICV(np.clip(z,IC['z'][0],IC['z'][-1])); x=x+s*kc; y=y-.9*np.maximum(-kc,0)
        p=np.where((q<qe)[...,None],top,st(x,y,z)); return tipcurl(wave(p,q-qe+.10,phase,amp*.8,cy=.01,on=(.14,.34)),v,curl,side*s,cy=.01)
    sheet(fn,nu,nv,box,(D(ph0)*RM)/(.25+CZ-SD['tip_z']),1.,lambda P,u,v:chainW(nm,[1.475,1.405,1.32,1.24],P[...,2]),mirror,line=0.,form=.35)
for s in(1,-1):
    side_lock(s,D(86),D(16),.0005,-.01,paint.LOCKS[1],.9,.022,.004,0.,mirror=s>0)
    side_lock(s,D(78),D(13),.0025,.0,paint.LOCKS[0],.3,.022,.006,1.,mirror=s<0)
    side_lock(s,D(67.5),D(10.5),.0045,.045,paint.LOCKS[2],0.,.012,-.004,6.,mirror=s>0,taper=.4,cheek=1.,nv=32)
# ---- bow ------------------------------------------------------------------
k=Pm['bow']['scale']
for i,x in enumerate((1,-1)): chain('ribbon'+'LR'[i],[BP+[x*.008,.012,-.01],BP+[x*.030,.030,-.085],BP+[x*.040,.026,-.17]])
BT=Pm['bow']['texture']; BS=Pm['bow']['texture_px']
def RB(name,turn=False):
    x0,y0,x1,y1=Pm['bow']['rects'][name]; x0,y0,x1,y1=x0+6,y0+6,x1-6,y1-6
    return (lambda u,v:st((x0+v*(x1-x0))/BS,1-(y0+(1-u)*(y1-y0))/BS)) if turn else (lambda u,v:st((x0+u*(x1-x0))/BS,1-(y0+v*(y1-y0))/BS))
def loop(s,back):
    def fn(u,v,_):
        c=u*2-1; w=(.011+.027*ss(0,.60,v))*np.sqrt(np.clip(1-.80*np.clip((v-.66)/.34,0,1)**2.4,0,1))*k; x=.088*k*(1-(1-v)**1.25); puff=.036*k*np.sin(np.pi*v**.8)**.8
        fold=.0035*np.sin(u*9+1)*np.exp(-v*3)*k
        y=.014+(puff*(1-.35*c*c)+fold if not back else -.016*np.sin(np.pi*v)*(1-.5*c*c))-.034*v*v*k
        y=y-.009*v**6*(0 if back else 0); return BP+st(s*x,y,c*w+.020*v*k+.010*np.sin(np.pi*v)*k)
    return fn
def capW(P,u,v): return head_only(P)
for s in(1,-1):
    for back in(False,True):
        # front and back skins meet at the outer fold, so the loop reads as a closed, puffy ribbon
        sheet(loop(s,back),7,9,None,0,1,capW,uv=RB('loop',True),store=bow,outward=False,line=lambda u,v:.8*ss(0,.2,v))
    def tail(u,v,_,s=s):
        c=u*2-1; w=(.008+.016*v**.8)*k; z=-.010-.200*v*k+.022*(1-np.abs(c))*ss(.72,1,v); x=s*(.006+.040*v+.004*np.sin(v*6)*v)*k+c*w
        return BP+st(x,.016+.052*np.sin(np.pi*v**.8*.72)+.006*np.sin(v*7+c)*v+.011*(1-c*c)*ss(0,.25,v),z)
    i0=JN.index('hair_ribbon'+('L' if s>0 else 'R')+'_1')
    def tw(P,u,v,i0=i0):
        W=np.zeros(u.shape+(NB,)); L=along(-v,[0,-.25,-.8]); W[...,0]=L[...,0]; W[...,i0]=L[...,1]; W[...,i0+1]=L[...,2]; return W.reshape(-1,NB)
    sheet(tail,5,13,None,0,1,tw,uv=RB('tail'),store=bow,outward=False,line=lambda u,v:.6*ss(0,.2,v))
def ball(store,c,r,uv,lat=6,lon=8,W=head_only,bones=None):
    u,v=np.meshgrid(np.arange(lon+1)/lon*2*np.pi,np.linspace(0,np.pi,lat)); n=st(np.cos(u)*np.sin(v),np.sin(u)*np.sin(v),np.cos(v)); P=np.array(c)+n*np.asarray(r)
    f=gridfaces(lon+1,lat,True); f=f[[len(set(map(tuple,np.round(P.reshape(-1,3)[t],7))))==3 for t in f]]
    store.add(P.reshape(-1,3),nrm(n/np.asarray(r)).reshape(-1,3),st(np.full(u.shape,uv[0]),1-(.02+.96*v/np.pi) if uv[1] is None else np.full(u.shape,uv[1])).reshape(-1,2),W(P),np.ones((u.size,4))*[.7,1,1,1],f)
ball(bow,BP+[0,.022,0],(.0125*k,.012*k,.0155*k),(0,None),7,10)
bow.UV[-1]=RB("knot")(np.full(len(bow.UV[-1]),.5),.05+.9*(1-bow.UV[-1][:,1]))
# ---- tiara ----------------------------------------------------------------
GU,PU,MU=320/512,416/512,480/512; lift=T['lift']; ts=T['scale']
def frame(al,lf=0.):
    p=band(np.array(al),lf); e=1e-3; t=nrm(band(np.array(al+e),lf)-band(np.array(al-e),lf)); n=nE(p); return p,t,nrm(np.cross(t,n)),n
al=np.linspace(-D(86),D(86),37); ring=6; Ps=[];Ns=[];Us=[]
for a in al:
    p,t,b,nn=frame(a,lift+.0005); q=np.linspace(0,2*np.pi,ring+1); n_=np.cos(q)[:,None]*b+np.sin(q)[:,None]*nn; thin=.55+.45*np.cos(a)
    Ps.append(p+np.cos(q)[:,None]*b*.0025*ts*thin+np.sin(q)[:,None]*nn*.0022*ts); Ns.append(n_); Us.append(st(np.full(ring+1,GU),.98-.96*(1-np.sin(q))/2))
Ps=np.array(Ps); nr=ring+1; f=gridfaces(nr,len(al),True); chk=np.array(Ns).reshape(-1,3); a_,b_,c_=(Ps.reshape(-1,3)[f[:,i]] for i in range(3))
if (np.cross(b_-a_,c_-a_)*chk[f[:,0]]).sum()<0: f=f[:,::-1]
metal.add(Ps.reshape(-1,3),chk,np.array(Us).reshape(-1,2),head_only(Ps),np.ones((len(chk),4)),f)
def plate(outline,centre_pts,X,Y,Z,org,th,store=metal,bones=head_only,u=GU,w=None):
    """bevelled plate: outline (n,2) closed, ridge points per outline vertex; X,Y in plane, Z facing"""
    o=np.asarray(outline); r=np.asarray(centre_pts); m=len(o); to=lambda p,h:org+p[:,:1]*X+p[:,1:2]*Y+h*Z
    lo,hi=o[:,1].min(),o[:,1].max(); tv=lambda p:.06+.88*(p[:,1]-lo)/(hi-lo)
    for sd in(1,-1):
        A_=to(o,0.);R_=to(r,sd*th); j=np.roll(np.arange(m),-1); tri=[];nn=[];uu=[]
        for i in range(m):
            for t in((A_[i],A_[j[i]],R_[j[i]]),(A_[i],R_[j[i]],R_[i])):
                c=np.cross(t[1]-t[0],t[2]-t[0]); 
                if np.linalg.norm(c)<1e-10: continue
                c=nrm(c); flip=(c*Z).sum()*sd<0; t=t[::-1] if flip else t; c=-c if flip else c; tri+=list(t); nn+=[nrm(c*.8+Z*sd*.5)]*3
                shade=.78-.5*float((c*nrm(-X*.5+Y*.8)).sum()); uu+=[(u,np.clip(.45+.55*(1-shade),.05,.95))]*3
        tri=np.array(tri); store.add(tri,np.array(nn),np.array(uu),bones(tri),np.ones((len(tri),4)),np.arange(len(tri)).reshape(-1,3))
def star(r,ri=.45,n=5,rot=0):
    a=np.pi/2+rot+np.arange(2*n)*np.pi/n; R=np.where(np.arange(2*n)%2==0,r,r*ri); o=st(np.cos(a)*R,np.sin(a)*R); return o,o*0
def moon(r,open_=40,wd_=.42,n=15):
    a=np.linspace(D(90+open_),D(450-open_),n); t=np.sin(np.linspace(0,np.pi,n))**.75*r*wd_; mid=st(np.cos(a),np.sin(a)); o=np.concatenate([mid*r,(mid*(r-t)[:,None])[::-1]]); c=mid*(r-t*.5)[:,None]; return o,np.concatenate([c,c[::-1]])
p,t,b,nn=frame(0.,lift); up=nrm(np.array([0,-.10,1.])); X=np.array([1.,0,0]); Z=nrm(np.cross(X,up)); Z=Z if Z[1]<0 else -Z
base=p+np.array([0,-.002,.0])
o,c=moon(.0150*ts); plate(o,c,X,up,Z,base+up*.0165*ts,.0024*ts)
o,c=star(.0095*ts); plate(o,c,X,up,Z,base+up*.0205*ts+Z*.001,.0036*ts)
ball(metal,base+up*.0035*ts+Z*.002,.0028*ts,(MU,None),5,8)
for s in(1,-1):
    for a,r,kind in((11,.0050,'s'),(19,.0024,'p'),(27,.0038,'s'),(35,.0020,'p'),(43,.0028,'s')):
        p,t,b,nn=frame(s*D(a),lift); u_=nrm(nn*.9+np.array([0,0,.35])); x_=nrm(t-u_*(t*u_).sum()); z_=np.cross(x_,u_); z_=z_ if z_[1]<0 else -z_
        if kind=='s': o,c=star(r*ts*1.15); plate(o,c,x_,u_,z_,p+u_*r*ts*1.25,r*.35)
        else: ball(metal,p+nn*.0035*ts,r*ts,(PU,None),4,6)
# ---- earrings: pearl stud, tiny star, moonstone drop ----------------------
for s in(1,-1):
    L0=np.array(Pm['ear']['lobe'])*[s,1,1]; hg=Pm['ear']['hang']; ball(metal,L0-[0,0,hg/2],(.0008,.0008,hg/2+.001),(GU,None),4,5); L=L0-[0,0,hg]; z_=nrm(np.array([s*.5,-.85,0])); x_=nrm(np.cross(np.array([0,0,1.]),z_)); ball(metal,L+z_*.002,.0027,(PU,None),5,7)
    o,c=star(.0052); plate(o,c,x_,np.array([0,0,1.]),z_,L+[0,0,-.0085]+z_*.002,.0016); ball(metal,L+[0,0,-.0185]+z_*.002,(.0021,.0021,.0042),(MU,None),5,7)
# ---- write blend / glb ----------------------------------------------------
TEX=HERE+'/tex'; os.makedirs(TEX,exist_ok=True)
if '--notex' not in sys.argv: paint.paint(TEX,Pm['seed'])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
ad=bpy.data.armatures.new('hair_rig'); ao=bpy.data.objects.new('hair_rig',ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
for b in JN:
    h,pa,tl=JP[b]; e=ad.edit_bones.new(b); e.head=h; e.tail=tl if tl else (h[0],h[1],h[2]+.1)
    if pa: e.parent=ad.edit_bones[pa]; e.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT')
def material(name,img,alpha,props,tint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); nt.links.new(t.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.55; bs.inputs['Metallic'].default_value=0
    if tint:
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1
        ci=[x for x in mx.inputs if x.type=='RGBA']; co=[x for x in mx.outputs if x.type=='RGBA'][0]; h=[int(tint[i:i+2],16)/255 for i in(1,3,5)]
        nt.links.new(t.outputs[0],ci[0]); ci[1].default_value=(*[c_/12.92 if c_<=.04045 else ((c_+.055)/1.055)**2.4 for c_ in h],1); nt.links.new(co,bs.inputs['Base Color'])
    if alpha:
        r=nt.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.5; nt.links.new(t.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],bs.inputs['Alpha'])
    m.use_backface_culling=name=='metal'
    for k_,v_ in props.items(): m[k_]=v_
    return m
def mesh(name,S_,mat,morphs):
    P=np.concatenate(S_.P,1); N=np.concatenate(S_.N); U=np.concatenate(S_.UV); W=np.concatenate(S_.W); C=np.concatenate(S_.C); F=np.concatenate(S_.F)
    me=bpy.data.meshes.new(name); me.from_pydata(P[0].tolist(),[],F.tolist()); me.update(); uvl=me.uv_layers.new(name='UVMap'); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uvl.data.foreach_set('uv',U[li].ravel().astype(np.float32))
    ca=me.color_attributes.new('shade','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',C.ravel().astype(np.float32)); me.color_attributes.active_color=ca; me.color_attributes.render_color_index=0
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat); me.normals_split_custom_set_from_vertices(nrm(N).tolist())
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); ob.parent=ao; ob.modifiers.new('rig','ARMATURE').object=ao
    W=W/W.sum(1,keepdims=True)
    for bi,b in enumerate(JN):
        vg=ob.vertex_groups.new(name=b); idx=np.nonzero(W[:,bi]>.004)[0]
        for i in idx: vg.add([int(i)],float(W[i,bi]),'REPLACE')
    if morphs:
        ob.shape_key_add(name='Basis')
        ear=(np.abs(P[0][:,0])>.08)&(P[0][:,2]<Pm['ear']['lobe'][2]+.008) if name=='hair_metal' else None; keys=[('age_young',age_warp(P[0],'young',ear)),('age_mature',age_warp(P[0],'mature',ear)),('jaw_min',age_warp(P[0],'jaw_min',ear)),('jaw_max',age_warp(P[0],'jaw_max',ear))]
        if name=='hair': keys=[('hair_short',P[1]),('hair_long',P[2])]+keys
        for nm,co in keys: ks=ob.shape_key_add(name=nm); ks.data.foreach_set('co',np.asarray(co).ravel().astype(np.float32)); ks.value=0
    return len(F)
def age_warp(P,key,ear=None):
    a={**Pm['age'],**Pm['jaw']}[key]; x,y,z=P[:,0],P[:,1],P[:,2]; d=np.zeros_like(P); front=ss(.06,-.01,y)
    d[:,0]=np.sign(x)*a['cheek_dx']*np.exp(-((z-a['cheek_z'])/.045)**2)*front*ss(.02,.07,np.abs(x))
    d[:,2]=a['fringe_dz']*ss(CZ+.075,FR['end_z'],z)*ss(-.02,-.06,y)*ss(FR['end_z']-.05,FR['end_z']-.02,z)
    if ear is not None:
        m=ear[:,None]; d=d*(1-m)+m*st(np.sign(x)*a['lobe'][0],0*x+a['lobe'][1],0*x+a['lobe'][2])
    return P+d
c={}
c['hair']=mesh('hair',hair,material('hair',TEX+'/hair_map.png',True,{'soft_width':.0005,'soft_rim':.06,'soft_shade':'#f5dcd8'},Pm['base_colour_default']),True)
c['bow']=mesh('hair_bow',bow,material('gown_main',os.path.normpath(HERE+'/'+BT),False,{}),False)
c['tiara_earrings']=mesh('hair_metal',metal,material('metal',TEX+'/accessory_map.png',False,{}),True)
print('tris',c,sum(c.values()),'bones',len(JN))
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/hair.blend',compress=True)
bpy.ops.export_scene.gltf(filepath=HERE+'/hair.glb',export_format='GLB',export_yup=True,export_skins=True,export_def_bones=False,export_morph=True,export_morph_normal=False,export_animations=False,export_vertex_color='ACTIVE',export_extras=True,export_rest_position_armature=True)
# ---- springs --------------------------------------------------------------
yup=lambda p:[round(p[0],4),round(p[2],4),round(-p[1],4)]
ch=[]
for nm,cfg in[(f'back{i+1}',dict(stiffness=.55,drag=.45,gravity=.12,radius=.022)) for i in range(5)]+[(n_,dict(stiffness=.75,drag=.45,gravity=.10,radius=.014)) for n_ in('sideL','sideR')]+[(n_,dict(stiffness=.45,drag=.35,gravity=.10,radius=.010)) for n_ in('ribbonL','ribbonR')]:
    bs=[b for b in JN if b.startswith('hair_'+nm+'_')]; ch.append(dict(name=nm,parent='head',bones=bs,tail_end=yup(JP[bs[-1]][2]),colliders=['head','neck','upperChest'],**cfg))
json.dump({'axes':'glTF Y up, metres, rest pose','note':'Weights are in the mesh (JOINTS_0/WEIGHTS_0). stiffness, drag and gravity are starting values; tune in the app.','triangles':c,'default_hair_colour':Pm['base_colour_default'],'chains':ch,
 'colliders':[{'name':'head','bone':'head','type':'sphere','centre':yup([0,.010,1.490]),'radius':.090},{'name':'neck','bone':'neck','type':'capsule','from':yup([0,.01,1.38]),'to':yup([0,.01,1.30]),'radius':.038},{'name':'upperChest','bone':'upperChest','type':'capsule','from':yup([-.09,.01,1.25]),'to':yup([.09,.01,1.25]),'radius':.062}]},open(HERE+'/springs.json','w'),indent=1)
