"""Navigation coat-dress, boots, cap and compass. Runs on the shared kit: python build.py"""
import os
H=os.path.dirname(os.path.abspath(__file__));exec(compile(open(H+'/kit.py').read(),'kit.py','exec'))
import coat as P
RR,MM_=P.R,P.M;CY=.008;cubic=lambda X,Y:__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(X,Y);SB=globals().get('SB',{})
# ------------------------------------------------------------------ small tools
def put(name,G,uv,mat,w,out,wrapu=False,smooth=None,line=1.,lit=1.,both=False):
    """grid whose normals point along out (array or vector)"""
    G=np.asarray(G,float);n=gnorm(G,wrapu);n=-n if (n*out).sum()<0 else n
    if smooth is not None:n=unit(n*(1-smooth)+unit(np.broadcast_to(out,G.shape))*smooth)
    add(name,G,uv,mat,n,w,wrapu,line=line,lit=lit)
    if both:add(name,G-n*.0012,uv,mat,-n,w,wrapu,line=0.,lit=.55)
def rect(r,us,vs):return np.stack([reg(r,np.asarray(us,float),v) for v in vs])
def spot(r,shape,a=.5,b=.5):return np.broadcast_to(np.array([r[0]+(r[2]-r[0])*a,r[1]+(r[3]-r[1])*b]),(*shape,2))
radial=lambda G:np.asarray(G)*[1,1,0]-[0,CY,0]
W0=bodyw(0)
# metal picture: eight vertical swatches
def gold(name,G,w,out,sw=0,wrapu=False,v0=.05,v1=.85,line=0.):
    r,c=np.asarray(G).shape[:2];u=(sw*32+16)/256*P.TX;put(name,G,np.stack([np.tile([u,(v0+(v1-v0)*i/max(r-1,1))*P.TX],(c+wrapu,1)) for i in range(r)]),METAL,w,out,wrapu,line=line)
def button(c,n,r,w,up=np.array([0,0,1.]),name='buttons',seg=10):
    n=unit(n);x=unit(np.cross(up,n));y=np.cross(n,x);a=np.arange(seg)/seg*2*PI;ring=lambda q,h:c+n*h+np.outer(np.cos(a),x)*q+np.outer(np.sin(a),y)*q
    G=np.stack([ring(r,0.),ring(r,r*.30),ring(r*.80,r*.46),ring(r*.66,r*.28),ring(r*.02,r*.44)]);L=np.stack([np.tile(x*0+n*.2,(seg,1))+unit(g-c)*.8 for g in G])
    u=np.array([.3,.1,.1,.7,.2]);tone=np.stack([np.stack([np.full(seg+1,16/256*P.TX),(u[i]+.25*(1-np.append(np.sin(a+.8),math.sin(.8))))*.9*P.TX/1.],-1) for i in range(5)]);put(name,G,tone,METAL,w,L,True,line=0.)
def tube(name,path,r,w,sides=6,sw=0,closed=False):
    p=np.asarray(path,float);T=unit(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else unit(np.gradient(p,axis=0));ref=np.array([0,0,1.]) if abs(T[:,2]).mean()<.7 else np.array([0,1.,0]);b=unit(np.cross(T,ref));m=np.cross(b,T);a=np.arange(sides)/sides*2*PI
    N_=np.cos(a)[:,None,None]*b[None]+np.sin(a)[:,None,None]*m[None];G=p[None]+N_*(np.asarray(r).reshape(-1,1) if np.ndim(r) else r)
    G=np.concatenate([G,G[:1]]);N_=np.concatenate([N_,N_[:1]]);u=(sw*32+16)/256*P.TX;c=len(p);put(name,G,np.stack([np.tile([u,(.1+.7*(.5-.5*math.sin(2*PI*i/sides)))*P.TX],(c+closed,1)) for i in range(sides+1)]),METAL,w,N_,closed,line=0.)
# ------------------------------------------------------------------ the coat surface: a cylinder below the chest centre, a shell above it, one continuous sheet
CC2=float(CC[2]);SLP=.1
def cinch2(p,z):return (.0020+.0070*np.sin(p)**2)*np.exp(-((z-P.WAIST-.012)/.055)**2)
def taut2(p,z):r=np.array([torso(p+o,z) for o in(-.24,-.16,-.08,0,.08,.16,.24)]);return np.maximum(r[3],r.mean(0))
def crad(p,z):return taut2(p,z)+.0075-cinch2(p,z)
def surf(p,h,o=0.):
    """p: angle from the front (+ = her left). h below 0: z = chest centre + h/10; above 0: elevation in radians"""
    p,h,o=np.broadcast_arrays(np.asarray(p,float),np.asarray(h,float),np.asarray(o,float))
    if p.ndim==0:return surf(p[None],h[None],o[None])[0]
    z=CC2+np.minimum(h,0)*SLP;a=pol(p,z,crad(p,z)+o);k=crad(p,np.full(p.shape,CC2))-np.linalg.norm(sh(p,0*h,0.)-CC,axis=-1);b=sh(p,np.maximum(h,0),o+k*np.exp(-(np.maximum(h,0)/.3)**2)+.0075*(1-np.exp(-(np.maximum(h,0)/.3)**2)));return np.where((h<0)[...,None],a,b)
_gp,_gh=np.meshgrid(np.linspace(-PI,PI,241),np.linspace(-1.9,1.25,211));_GS=surf(_gp,_gh)
def at(x,z,back=False):
    """(p,h) of the coat point seen at x,z from the front or the back"""
    d=np.hypot(_GS[...,0]-x,_GS[...,2]-z)+((_GS[...,1]<CY) if back else (_GS[...,1]>CY))*9;i=np.unravel_index(d.argmin(),d.shape);q=np.array([_gp[i],_gh[i]]);e=.01;best,bd=q,d[i]
    for _ in range(5):                                                     # finer than the search grid
        S_=surf(np.array([q[0],q[0]+e,q[0]]),np.array([q[1],q[1],q[1]+e]))[:,[0,2]];r=np.array([x,z])-S_[0];n_=np.hypot(*r)
        if n_<=bd:best,bd=q,n_
        q=q+np.clip(np.linalg.lstsq(np.stack([S_[1]-S_[0],S_[2]-S_[0]],1)/e,r,rcond=.05)[0],-.03,.03)
    return np.array([PI if back and abs(x)<1e-3 else best[0],best[1]])
def curve(pts,n,sharp=False):
    q=np.array([at(*t) for t in pts]);s=np.sign(pts[-1][0] if abs(pts[-1][0])>1e-3 else pts[1][0]) or 1;q[:,0]=np.where((np.abs(np.abs(q[:,0])-PI)<.02),PI*s,q[:,0]);d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(surf(q[:,0],q[:,1]),axis=0),axis=1))]);d/=d[-1]
    u=np.linspace(0,1,n)
    if sharp:
        for x in d[1:-1]:u[1+np.abs(u[1:-1]-x).argmin()]=x
        return np.stack([np.interp(u,d,q[:,k]) for k in(0,1)],-1)
    return np.stack([cubic(d,q[:,k])(u) for k in(0,1)],-1)
# ------------------------------------------------------------------ bodice
nb=56;pb=np.arange(nb)/nb*2*PI-PI;hs=np.array([(P.WAIST-.004-CC2)/SLP,-1.45,-1.1,-.75,-.4,-.1,.15,.42,.72,1.0]);Pm_,Hm=np.meshgrid(pb,hs);G=surf(Pm_,Hm)
vv=(hs[-1]-hs)/(hs[-1]-hs[0]);put('bodice',G,rect(MM_['bodice'],np.arange(nb+1)/nb,vv),MAIN,bodyw(.25),radial(G)+np.maximum(0,G-CC)*[0,0,1],True,line=.6)
# ivory blouse front under the lapels, stand collar
z_=np.linspace(0,1,8);G=[]
for t in z_:
    zz=1.116+(1.296-1.116)*t;wd=.004+.060*ss(0,.7,t)-.012*ss(.75,1,t);q=np.array([at(x,zz) for x in np.linspace(-wd,wd,7)]);G.append(surf(q[:,0],q[:,1],.0022))
put('blouse',np.array(G),rect(RR['blouse'],np.linspace(0,1,7),1-z_),TRIM,bodyw(.1),radial(np.array(G))+[0,0,.03],line=0.)
nc=26;pc=np.arange(nc)/nc*2*PI;nkr=[float(np.max(_ring(z))) for z in(1.327,1.3115,1.299)];ring=lambda r,z,y:np.stack([r*np.sin(pc),y-(r+.0014)*np.cos(pc),z-.006*np.cos(pc)],-1)
G=np.stack([ring(.0392,1.3395,.0105),ring(.0408,1.3385,.0107),ring(max(.0400,nkr[0]+.004),1.322,.0112),ring(max(.0425,nkr[1]+.005),1.307,.012),ring(nkr[1]+.0062,1.2965,.0125)]);put('stand',G,rect(RR['stand'],np.arange(nc+1)/nc,(0,.08,.4,.75,1)),TRIM,W0,radial(G)+[0,.008-.012,0],True,line=.6)
# ------------------------------------------------------------------ wide collar and peaked lapels: drawn as pattern pieces on the coat surface
def piece(name,inner,outer,n,off,lift,s,rg,mt,rows=(0,.18,.5,.8,.93,1.),edge=True,sharp=False,push=None):
    a,b=curve([(x*s,z,*r) for x,z,*r in inner],n),curve([(x*s,z,*r) for x,z,*r in outer],n,sharp);G=[]
    for v in rows:q=a*(1-v)+b*v;G.append(surf(q[:,0],q[:,1],off+lift*v**1.5+.0022*math.sin(PI*v)))
    G=np.array(G);o=radial(G)+np.maximum(0,G-CC)*[0,0,1];w=bodyw(.38)
    for _ in range(0 if sharp else 5):D_=.25*(G[:,2:]+G[:,:-2])-.5*G[:,1:-1];G[:,1:-1]+=D_;G[1:-1]+=.5*(.25*(G[2:]+G[:-2])-.5*G[1:-1])
    if push:
        for _ in range(6):
            G=push(G);D_=.25*(G[:,2:]+G[:,:-2])-.5*G[:,1:-1];G[:,1:-1]+=D_;G[1:-1]+=.5*(.25*(G[2:]+G[:-2])-.5*G[1:-1])
        G=push(G)
    put(name,G,rect(rg,np.linspace(0,1,n),rows),mt,w,o,smooth=.25,line=np.array(rows)[:,None]*np.ones(n)*.9)
    # underside and a rolled rim so that the edge has thickness
    E1=G[-1];E0=E1-unit(o[-1])*.0045+(G[-2]-G[-1])*.3;put(name,np.stack([E1,E0]),spot(rg,(2,n),.5,.03),mt,w,np.stack([o[-1]]*2),line=.4,lit=.7)
    if sharp:                                                              # gold piping round the lapel
        nn=unit(o[-1]);I_=unit(G[-2]-G[-1]);put('piping',np.stack([E1-I_*.0010-nn*.0006,E1+I_*.0006+nn*.0022,E1+I_*.0032+nn*.0007]),rect(RR['goldband'],np.linspace(0,1,n),(0,.5,1)),TRIM,w,np.stack([nn-I_*.8,nn,nn+I_*.4]),line=.4)
    return a,b
for s in(1,-1):
    k=-.016 if s>0 else .016                                                # her left front lies over the right one
    piece('lapel',[(.0370,1.262),(.0285,1.205),(.0140,1.150),(k,1.0935)],[(.050,1.243),(.0760,1.2130),(.1000,1.2060),(.0800,1.160),(.0420,1.120),(k,1.0925)],19,.0050+(.0016 if s>0 else 0),.0055,s,MM_['lapel'],MAIN,sharp=True)
# cravat: a soft knot and two broad overlapping leaves with a compass pin
cv=lambda x,z,o:surf(*at(x,z),o)
def leaf(x0,z0,x1,z1,w0,w1,off,tip,bend):
    G=[]
    for t in np.linspace(0,1,7):
        c=np.array([x0+(x1-x0)*t+bend*math.sin(PI*t),z0+(z1-z0)*t]);wd=(w0+(w1-w0)*ss(0,.7,t));row=[]
        for u in np.linspace(-1,1,7):row.append(cv(c[0]+u*wd,c[1]-tip*(1-abs(u))*ss(.6,1,t),0.)+np.array([0,-1,.15])*(off+.0065*math.sin(PI*min(1,.15+t))*(1-abs(u)**2.5)+.0016*math.cos(u*7.5)*(1-.4*t)))
        G.append(row)
    G=np.array(G);put('cravat',G,rect(RR['cravat'],np.linspace(0,1,7),np.linspace(.25,1,7)),TRIM,bodyw(.1),np.array([0,-1,.1]),line=.8)
leaf(.004,1.268,.016,1.196,.012,.0250,.0085,.014,.002);leaf(-.003,1.268,-.008,1.182,.012,.0265,.0125,.016,-.002)
G=[];kc=cv(0,1.2725,.0135)
for v in np.linspace(-1,1,6):
    for_=[];wz=.0145
    for u in np.linspace(-1,1,7):for_.append(kc+np.array([u*(.0185-.0025*v)*(1-.12*v*v),.006-.0125*math.sqrt(max(0,1-abs(u)**2.4))*math.sqrt(max(.03,1-abs(v)**2.6)),v*wz]))
    G.append(for_)
put('cravat',np.array(G[::-1]),rect(RR['cravat'],np.linspace(0,1,7),np.linspace(0,.22,6)),TRIM,bodyw(.05),np.array([0,-1,0]),line=.8)
star3(kc+np.array([0,-.0085,-.001]),np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1,.1]),.0098,.0040,bodyw(.05),k=.40)
# ------------------------------------------------------------------ coat skirt: separate tailored panels that open over a pleated underskirt
def prof(p,z):
    p=np.asarray(p,float);z=np.asarray(z,float);d=np.maximum(P.WAIST-z,0);r0=crad(p,np.full(np.broadcast(p,z).shape,P.WAIST))+.001;return r0+(.040*(1-np.exp(-d/.085))+.150*d+.060*ss(.24,.57,d)**1.2)*(1-.10*np.cos(p)**2)
def skirtprof(p,z):return prof(p,z)
def pol2(p,z,r):return pol(p,z,r)
zr=np.array([P.WAIST,.962,.930,.885,.830,.796,.757,.705,.625,.550,.490,.445,P.HEM]);sw=skirtw() if 'skirtw' in globals() else None
def panel(rg,pl,pr,nu,s,il,ir,name='panel',flare=.016,wave=()):
    """pl, pr: functions of z giving the two edges"""
    us=np.array([0,.03,*np.linspace(.10,.90,nu),.97,1.]);rows=[];hem=[]
    for z in zr:
        a,b=float(pl(z)),float(pr(z));p=(a+(b-a)*us);t=float(ss(.80,P.HEM,z));e=np.abs(2*us-1);r=prof(p,z)+.002+flare*t*e**5-.006*t*np.cos(PI*e)*0+sum(A*t*np.cos(k*PI*us+f) for A,k,f in wave);r=np.where((us==0)|(us==1),r-.0035,r);rows.append(pol(p*s,np.full(len(p),z)-.004*t*(1-e**4),r))
    G=np.array(rows);put(name,G,rect(rg,us if s>0 else us,(P.WAIST-zr)/(P.WAIST-P.HEM)),MAIN,SKW,radial(G),smooth=.15,line=.9,lit=1.)
    # hem band, same folds, a little in front; then a rolled lip
    i=-3;n=gnorm(G);n=-n if (n*radial(G)).sum()<0 else n;L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]);f=lambda t:G[-1]*(1-t)+G[-2]*t;nh=n[-1]
    B=np.stack([f(1.05)+nh*.0004,f(.98)+nh*.0026,f(.5)+nh*.0030,f(.04)+nh*.0026,f(-.02)+nh*.0004]);x0,y0,x1,y1=RR['hemband'];uu=L/.027*64;uu=uu-uu.mean()+1024 if 0 else uu+8;put('hemband',B,np.stack([np.stack([uu,np.full(len(uu),y0+2+v*(y1-y0-4))],-1) for v in(0,.06,.5,.94,1)]),TRIM,SKW,np.stack([radial(f(.5))]*5),line=.7)
    for c,d,i in((1,2,il),(-2,-3,ir)):                                       # gold piping down both edges of a slit
        r0=int(np.argmax(zr<P.SLITS[i][1]+.004));E_=G[r0:,c].copy();I_=unit(G[r0:,d]-E_);nn=n[r0:,d];E_[-1]+=[0,0,.022]
        put('piping',np.stack([E_-I_*.0012,E_+I_*.0012+nn*.0028,E_+I_*.0042+nn*.0008]),rect(RR['goldband'],np.linspace(0,1,len(E_)),(0,.5,1)),TRIM,SKW,np.stack([nn-I_*.8,nn,nn+I_*.5]),line=.3)
    put(name,np.stack([G[-1],G[-1]-unit(radial(G[-1]))*.010+[0,0,.004]]),spot(rg,(2,len(us)),.5,.98),MAIN,SKW,np.stack([-radial(G[-1])*.2+[0,0,-.05]]*2),line=0.,lit=.45)
    return G
SKW=skirtw()
ed=lambda i,sg:(lambda z:P.slit(i,z)[0]+sg*P.slit(i,z)[1])
FRONT=panel(MM_['front'],lambda z:-ed(0,-1)(z),ed(0,-1),13,1,0,0,wave=((.0105,6,0.),))
for s in(1,-1):panel(MM_['side'],ed(0,1),ed(1,-1),9,s,0,1,wave=((.0150,4,0.),));panel(MM_['side'],ed(1,1),ed(2,-1),9,s,1,2,wave=((.0150,4,0.),))
panel(MM_['back'],ed(2,1),lambda z:2*PI-ed(2,1)(z),13,1,2,2,wave=((.0150,6,0.),))
# a gold button where every slit opens
for s in(1,-1):
    for i in range(3):z0=P.SLITS[i][1]-.002;r=float(prof(np.array([P.SLITS[i][0]]),np.array([z0]))[0])+.0035;c=pol(P.SLITS[i][0]*s,z0,r);button(c,radial(c),.0066,SKW)
# ivory underskirt: deep knife pleats
npl=44;cols=[];rel=[]
for i in range(npl):
    for f,q in((0,1.),(.62,.86),(.80,.10),(.90,.0)):cols.append((i+f)/npl*2*PI-PI);rel.append(q)
cols,rel=np.array(cols),np.array(rel);zu=np.array([.815,.72,.62,.53,.45,P.UHEM]);G=[]
for z in zu:
    t=float(ss(.84,P.UHEM,z));fl=prof(cols,max(z,P.HEM))+(.006 if z<P.HEM else 0);G.append(pol(cols,np.full(len(cols),z),fl-.0205-.014*t+t*.022*(rel-.62)))
G=np.array(G);put('under',G,rect(RR['under'],np.arange(len(cols)+1)/len(cols),(zu[0]-zu)/(zu[0]-zu[-1])),TRIM,SKW,radial(G),True,smooth=.35,line=np.array([0,0,.2,.3,.4,1.])[:,None]*np.ones(len(cols)))
# belt with a round buckle, half belt at the back
pz=np.arange(48)/48*2*PI;zb=np.full(48,P.WAIST+.003);C_=pol(pz,zb,crad(pz,zb)+.0042);rad=unit(radial(C_));up=np.tile([0,0,1.],(48,1))
def strap(name,C_,rad,up,w,t,rg,mat,wrap,wf,line=.7,rep=1.):
    n=len(C_);u=np.linspace(0,1,n+wrap);G=np.stack([C_+up*w*.5,C_+up*w*.46+rad*t,C_-up*w*.46+rad*t,C_-up*w*.5]);put(name,G,rect(rg,u,(.02,.10,.90,.98)),mat,wf,np.stack([rad+up*.7,rad+up*.1,rad-up*.1,rad-up*.7]),bool(wrap),line=line)
strap('belt',C_,rad,up,.0240,.0042,MM_['belt'],MAIN,1,W0)
for q in(1,-1):strap('belt',C_+up*q*.0118+rad*.0026,rad,up,.0036,.0024,RR['goldband'],TRIM,1,W0,line=.2)
bc=C_[0]+rad[0]*.0048;a=np.linspace(0,2*PI,19)[:-1];tube('buckle',bc+np.stack([.0165*np.sin(a),0*a-.0015,.0165*np.cos(a)],-1),.0026,W0,5,0,True);star3(bc,np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1.,0]),.0140,.0042,W0,k=.34)
cb=pol(PI,P.WAIST+.004,float(crad(np.array([PI]),np.array([P.WAIST]))[0])+.009)
for q in(1,-1):button(cb+np.array([q*.030,-.003,0]),np.array([q*.3,1,0]),.0078,W0)
# front edge of the overlap: a raised strip from the lapel to the hem, then two rows of buttons
def frontpt(x,z,o=0.):
    if z>P.WAIST:
        q=at(x,z);return surf(q[0],q[1],o)
    p=x/.07
    for _ in range(30):r=float(prof(np.array([p]),np.array([z]))[0])+.0025;p=math.asin(max(-.95,min(.95,x/r)))
    return pol(p,z,r+o)
bx=cubic([.42,.70,.90,.985,1.05,1.10],[.060,.050,.042,.037,.041,.040])
def strip(zz):
    C_=np.array([frontpt(-float(bx(z))-.0135 if z<1.075 else -.0165-(1.0935-z)*.0 if z>1.0935 else np.interp(z,[1.075,1.0935],[-float(bx(1.075))-.0135,-.0165]),z,.0006) for z in zz]);n=unit(radial(C_));tx=np.tile([1.,0,0],(len(zz),1));wf=(lambda v,i=0,j=0:SKW(v) if v[2]<P.WAIST else W0(v))
    put('placket',np.stack([C_-tx*.0016,C_-tx*.0006+n*.0032,C_+tx*.0052+n*.0034,C_+tx*.012+n*.0002]),rect(MM_['ribbon'],np.linspace(0,1,len(zz)),(0,.3,.6,1)),MAIN,wf,np.stack([n-tx*.8,n-tx*.3,n,n]),line=.7)
    put('placket',np.stack([C_-tx*.0030+n*.0004,C_-tx*.0012+n*.0040,C_+tx*.0012+n*.0034]),rect(RR['goldband'],np.linspace(0,1,len(zz)),(0,.5,1)),TRIM,wf,np.stack([n-tx,n,n+tx*.4]),line=.3)
strip(np.array([1.0935,1.085,1.075,1.050,1.020,.998]));strip(np.array([.970,.93,.88,.82,.75,.68,.60,.52,P.HEM+.03]))
for z in(1.070,1.028,.938,.872,.806,.740):
    for q in(1,-1):
        c=frontpt(q*float(bx(z)),z,.0008);button(c,radial(c)+[0,0,.0],.0088 if z>.9 else .0084,W0 if z>P.WAIST else SKW)
# twisted cord from under the collar at her right shoulder to the front edge: two hanging loops
for dz,dr,nl in((.030,.0125,.0013),(.052,.0140,.0013)):
    Q=[]
    for t in np.linspace(0,1,15):x=-.086+(.086-.047)*t;z=1.216+(1.074-1.216)*t-dz*math.sin(PI*t)**1.3*(1-.25*t);q=at(x-.012*math.sin(PI*t),z);Q.append(surf(q[0],q[1],dr*math.sin(PI*min(.97,t*.9+.08))**.6+.002))
    tube('cord',np.array(Q),.0019*(1+.18*np.cos(np.arange(15)*PI)),W0,6,1)
# welt pockets on the side panels
for s in(1,-1):
    G=[]
    for v in(0,.08,.9,1.):
        row=[]
        for u in np.linspace(0,1,7):
            p=.86+.50*u;z=.868+.016*u-.030*v;r=float(prof(np.array([p]),np.array([z]))[0])+.0024+(.0035 if .01<v<.95 else .0002);row.append(pol(p*s,z,r))
        G.append(row)
    G=np.array(G);put('flap',G,rect(MM_['flap'],np.linspace(0,1,7),(0,.08,.9,1)),MAIN,SKW,radial(G),line=.9);c=(G[1,3]+G[2,3])/2;button(c,radial(c),.0056,SKW)
# ------------------------------------------------------------------ sleeves with deep turned-back cuffs
ABV=BVHTree.FromPolygons(vec,[f for f in BF if min(aw[list(f)])>.5]);ROSE=None;SLV=[]
for s,nm in((1,'left'),(-1,'right')):
    J0,J1,J2=[JT[nm+x] for x in('UpperArm','LowerArm','Hand')];ax=unit(J1-J0);ax2=unit(J2-J1);L1,L2=np.linalg.norm(J1-J0),np.linalg.norm(J2-J1);ou=unit(np.array([s*1.,0,0])-ax*(ax[0]*s));fw=np.cross(ax,ou);fw=fw if fw[1]<0 else -fw
    def frame(q):                                                          # q metres from the shoulder along the arm
        k=float(ss(L1-.045,L1+.045,q));c=(J0+ax*q) if q<L1 else J1+ax2*(q-L1);b=np.exp(-((q-L1)/.03)**2);a_=unit(ax*(1-k)+ax2*k);o_=unit(ou-a_*(ou@a_));return c,a_,o_,unit(np.cross(a_,o_))*(1 if np.cross(a_,o_)@fw>0 else -1)
    na=18;th=np.arange(na)/na*2*PI;LT=L1+L2;qs=np.array([-.030,-.012,.010,.040,.080,.130,.180,.220,L1-.045,L1-.024,L1-.008,L1+.008,L1+.024,L1+.045,L1+.085,L1+.130,LT-.052])
    rf=cubic([-.030,-.012,.015,.055,.11,.20,L1,L1+.06,LT-.052],[.0290,.0410,.0480,.0490,.0445,.0385,.0362,.0345,.0285]);G=[];O_=[];SLV.append((J0,ax,rf))
    for q in qs:
        c,a_,o_,f_=frame(q);r=float(rf(q));under=np.clip(-np.cos(th),0,1);pl=.0016*np.cos(th*9)*float(ss(.10,.0,q))*(np.cos(th)>-.3)+.0016*np.cos(th*2+1)*math.exp(-((q-L1)/.035)**2)*np.sin(q*300);rr=r*(1-.16*under*float(ss(.14,.02,q)))+pl
        d=np.outer(np.cos(th),o_)+np.outer(np.sin(th),f_);G.append(c+o_*(.004*math.exp(-((q-.02)/.05)**2))+d*rr[:,None]+a_[None]*(.018*under*float(ss(.05,-.02,q)))[:,None]);O_.append(d)
    G,O_=np.array(G),np.array(O_);put('sleeve',G,rect(MM_['sleeve'],np.arange(na+1)/na,(qs-qs[0])/(qs[-1]-qs[0])),MAIN,bodyw(1.),O_,True,smooth=.25,line=.9)
    # cuff: two walls, wider towards the elbow, slit on the outer side
    c0,a_,o_,f_=frame(LT-.014);c1=frame(LT-.082)[0];nn=20;t2=np.arange(nn)/nn*2*PI;d=np.outer(np.cos(t2),o_)+np.outer(np.sin(t2),f_);wf={nm+'LowerArm':1.}
    rw=np.array([.12-(lambda h:h[3] if h[0] else .09)(ABV.ray_cast(Vector(c0+x*.12),Vector(-x),.12)) for x in d]).max()
    prs=[(0,rw+.0016),(0,rw+.0070),(.10,rw+.0095),(.5,rw+.0145),(.93,rw+.0205),(1.,rw+.0195),(.98,rw+.0155),(.72,rw+.0060)];pt=lambda v,r:c0*(1-v)+c1*v+d*r
    put('cuff',np.stack([pt(v,r) for v,r in prs]),rect(RR['cuff'],np.arange(nn+1)/nn,(.99,.985,.90,.5,.07,.03,.01,0)),TRIM,wf,np.stack([d*.3+a_,d+a_*.4,d,d,d-a_*.2,d*.3-a_,-d*0-a_,d*.2-a_]),True,line=np.array([0,.8,.5,.5,.8,1,.3,0])[:,None]*np.ones(nn))
    bd=unit(o_*.55+f_*.83)
    for v in(.34,.66):b=c0*(1-v)+c1*v+bd*(rw+.0098+(v-.1)*.0125+.0006);button(b,bd,.0066,wf,a_)
# the wide collar lies over the sleeve heads
def over(G):
    for j0,a_,r_ in SLV:
        q=(G-j0)@a_;c=j0+a_*q[...,None];d=G-c;l=np.linalg.norm(d,axis=-1);need=(r_(np.clip(q,-.005,.09))+.0060)*ss(-.085,-.040,q);need=np.where((q<.10)&(G[...,2]>j0[2]-.02),need,0);G=np.where((l<need)[...,None],c+d*(need/np.maximum(l,1e-6))[...,None],G)
    return G
for s in(1,-1):
    piece('collar',[(0,1.2950,True),(.030,1.2990,True),(.0450,1.3000),(.0420,1.281),(.0360,1.259)],[(0,1.196,True),(.050,1.204,True),(.084,1.226,True),(.1000,1.2480),(.0960,1.234),(.0830,1.2215)],25,.0098,.0060,s,RR['collar'],TRIM,push=over)
# ------------------------------------------------------------------ deck boots: leather foot, shaft and a folded ivory cuff
LBV=BVHTree.FromPolygons(vec,[f for f in BF if BV[list(f)][:,2].max()<.45]);ALLFEET=[]
_fb=dict(R=dict(goldband=RR['ivory']),M=dict(shoe=MM_['shoe'],sole=MM_['sole'],ribbon=MM_['ribbon']))
SHOESRC=open(H+'/shoe.py').read().split('# instep strap and its bow')[0].replace("P.R['goldband']","RR['ivory']").replace('np.array([1561.,1547.])',"np.array([1752.,1532.])");SHOE=compile(SHOESRC,'shoe.py','exec')
for s,nm in((1,'left'),(-1,'right')):
    exec(SHOE);fbox=lambda a,b,z:dict(min=[-.2,round(float(y0+a*LN),4),-.01],max=[.2,round(float(y0+b*LN),4),z]);ALLFEET+=[fbox(-.3,.33,.07),fbox(-.3,1.1,.038),fbox(.84,1.1,.060)];LBS=BVHTree.FromPolygons(vec,[f for f in BF if BV[list(f)][:,2].max()<.45 and (BV[list(f)][:,0]*s).min()>0]);z0b=.046;zs=np.array([.052,.066,.088,.112,.145,.185,.215,.240]);n_=20;t3=np.arange(n_)/n_*2*PI;G=[];cs=[]
    for z in zs:
        q=BV[(np.abs(BV[:,2]-z)<.014)&(BV[:,0]*s>0)];e=ss(.085,.05,z);yy=q[:,1] if z>.1 else q[q[:,1]>y0+.44*LN][:,1];c=np.array([(q[:,0].min()+q[:,0].max())/2,(yy.min()+yy.max())/2,z]);row=[]
        for t in t3:
            dd=np.array([math.sin(t),-math.cos(t),0]);h=LBS.ray_cast(Vector(c+dd*.10),Vector(-dd),.10);r=(.10-h[3]) if h[0] else .03;r=min(r,.046)-.0016+.0054*ss(.052,.092,z)+.0035*ss(.12,.24,z)+.0012*math.sin(z*210+t*1.0)*ss(.06,.09,z)*ss(.20,.14,z);row.append(c+dd*r)
        G.append(row);cs.append(c)
    G=np.array(G);G=np.concatenate([G[:1],.5*G[1:-1]+.25*(G[2:]+G[:-2]),G[-1:]]);C3=np.array(cs)[:,None];wf=lambda v,i=0,j=0,nm=nm:(lambda t:norm({nm+'LowerLeg':t,nm+'Foot':1-t}))(float(ss(.075,.125,v[2])))
    put('boot',G,rect(MM_['boot'],np.arange(n_+1)/n_,1-(zs-zs[0])/(zs[-1]-zs[0])),MAIN,wf,G-C3,True,line=.9)
    e=unit(G[-1]-C3[-1]);T_=G[-1];prs=[(.000,-.0035),(.0035,.0005),(.0015,.0045),(-.012,.0062),(-.025,.0066),(-.0265,.0042),(-.024,.0008)]
    put('bootcuff',np.stack([T_+e*r+[0,0,h] for h,r in prs]),rect(RR['bootcuff'],np.arange(n_+1)/n_,(0,.03,.08,.5,.94,.98,1)),TRIM,wf,np.stack([e*.2+[0,0,1],e*.6+[0,0,1],e,e,e,e*.2-[0,0,1],-e*.1-[0,0,1]]),True,line=.8)
    
    for k in(3,4,5):b=G[k][int(n_*(.28 if s>0 else .72))];o=unit((b-C3[k][0])*[1,1,0]);button(b+o*.0006,o,.0056,wf)
LIDDIR=np.array([0,1.,0])
exec(compile(open(H+'/cap.py').read(),'cap.py','exec'));exec(compile(open(H+'/compass.py').read(),'compass.py','exec'))
# ------------------------------------------------------------------ hand-off
SKR={z:[round(max(float(prof(np.array([math.radians(q)]),np.array([z]))[0])+.006 for q in range(a_-12,a_+13,4)),3) for a_ in(40,60,80,95)] for z in(.60,.65,.70,.75,.80,.85,.90,.95)}
print('SKIRTW',SKR)
SKIRT_R=lambda p,z:prof(np.array([p]),np.array([z]))[0];CHAIN_Z=(.945,.70,.43);COLOURS=dict(gown_main='#50609a',gown_trim='#FFFFFF',metal='#F0BB55')
caps=[dict(a=(JT[nm+'UpperArm']-unit(JT[nm+'LowerArm']-JT[nm+'UpperArm'])*.05).tolist(),b=JT[nm+'LowerArm'].tolist(),radius=.060) for nm in('left','right')]+[dict(a=JT[nm+'LowerArm'].tolist(),b=(JT[nm+'LowerArm']+(JT[nm+'Hand']-JT[nm+'LowerArm'])*.82).tolist(),radius=.045) for nm in('left','right')]
COVER=dict(capsules=caps,boxes=[dict(min=[-.125,-.2,.70],max=[.125,.2,1.285]),dict(min=[-.2,-.2,.02],max=[.2,.2,.215]),*ALLFEET])
ST['TOTAL']=sum(ST.values());print(ST)
exec(compile(open(H+'/finish.py').read(),'finish.py','exec'))
