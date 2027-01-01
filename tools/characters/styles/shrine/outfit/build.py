"""Shrine outfit: layered kosode collars, hanging sleeves, pleated hakama with front ties, split-toe socks, sandals and the bell. Builds outfit.blend on the body."""
import os,sys
H=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(H+'/kit.py').read(),'kit.py','exec'))
sys.path.insert(0,os.path.normpath(H+'/../body'));import poses;from worn import Worn
from scipy.interpolate import CubicSpline,PchipInterpolator as PCH
from scipy.ndimage import map_coordinates as MC,gaussian_filter as GF2
DL=poses.build(ARM,poses.POSES['idle']);RSC=poses.rest_scales();WN=Worn(ARM,DL,RSC)
def xadd(name,G,uv,mat,nrm,wl,**k):
    """grid given in the worn pose, with its normals and a list of weights per vertex: taken back to rest"""
    G=np.asarray(G,float);r,c=G.shape[:2];b=len(V);add(name,G,uv,mat,np.asarray(nrm),lambda v,i,j:wl[i*c+j],**k)           # which side is outside is decided as worn
    for i,(v,n) in enumerate(zip(WN.inv(G.reshape(-1,3),wl),WN.invn(np.asarray(nrm).reshape(-1,3),wl))):V[b+i],N[b+i]=v,n
swatch=lambda k,r,c:np.broadcast_to(np.array([(P.R[k][0]+P.R[k][2])/2,(P.R[k][1]+P.R[k][3])/2]),(r,c,2)).astype(float)
def outw(G,c,nn=None):n=gnorm(G) if nn is None else nn;return n if (n*(G-c)).sum()>0 else -n
def spl(Q,n):Q=np.asarray(Q,float);s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]);return CubicSpline(s,Q)(np.linspace(0,s[-1],n))
def rope(name,Cv,r,uv,mat,wf,worn=False,k=6,line=.4,taper=None):
    """round cord along the points Cv"""
    Cv=np.asarray(Cv,float);T=unit(np.gradient(Cv,axis=0));a=unit(np.cross(T,[.13,.31,.94]));b=np.cross(T,a);t=np.arange(k)/k*2*PI;rr=np.broadcast_to(r,len(Cv)) if taper is None else r*taper;nn=a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None];G=Cv[:,None]+nn*np.asarray(rr)[:,None,None]
    x0,y0,x1,y1=uv;L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Cv,axis=0),axis=1))]);L=L/max(L[-1],1e-9);U=np.stack(np.broadcast_arrays(x0+2+L[:,None]*(x1-x0-4),y0+2+np.abs(np.linspace(-1,1,k+1))[None]*(y1-y0-4)),-1)
    if worn:xadd(name,G,U,mat,nn,[wf(v) for v in G.reshape(-1,3)],wrapu=True,line=line)
    else:add(name,G,U,mat,nn,wf,True,line=line)
# ------------------------------------------------------------------ hakama: radius of the cloth, and the two panels
ZT,ZH=1.006,.083                                                          # upper edge under the belt, hem
def hem_r(p):return 1/np.sqrt((np.sin(p)/.240)**2+(np.cos(p)/np.where(np.cos(p)>0,.224,.214))**2)
_w0=lambda p:np.array([torso(p+o,ZT) for o in(-.2,-.1,0,.1,.2)]).max(0)+.013
def HR(p,z):
    p,z=np.broadcast_arrays(np.asarray(p,float),np.asarray(z,float));g=np.clip((ZT-z)/(ZT-ZH),0,1.02);q=g**.74;r=_w0(p)*(1-q)+hem_r(p)*q+(.009*np.sin(3*p+.8)+.006*np.sin(7*p+.4))*g**3+.015*ss(.62,1,g)**1.3;hip=np.max([torso(p+o,np.clip(z,.80,1.)) for o in(-.12,0,.12)],0)+.013;return np.maximum(r,hip*ss(.70,.80,z))
SKIRT_R=lambda p,z:float(HR(np.array([p]),np.array([z]))[0])
CHAIN_Z=(.955,.74,.50,.28);NCH=8
def skw():
    """hips at the belt, then eight hanging chains of three bones"""
    bw=bodyw(0)
    def f(v,i=0,j=0):
        z=v[2];u=(math.atan2(v[0],-(v[1]-CY))%(2*PI))/(2*PI)*NCH;a0=int(u)%NCH;g=u-int(u);g=g*g*(3-2*g);top=float(ss(1.005,.925,z));o={}
        if top<1:
            for n,x in bw(v).items():o[n]=o.get(n,0)+x*(1-top)
        l1=float(ss(.80,.66,z));l2=float(ss(.56,.42,z))
        for c,x in((a0,1-g),((a0+1)%NCH,g)):
            for k_,y in((1,1-l1),(2,l1*(1-l2)),(3,l1*l2)):o[f'skirt_{c}_{k_}']=o.get(f'skirt_{c}_{k_}',0)+top*x*y
        return norm(o)
    return f
SW_=skw();ZR=np.array([ZT+.004,.965,.915,.860,.790,.70,.60,.49,.38,.28,.20,.135,ZH]);TR_=(ZT-ZR)/(ZT-ZH)
half=lambda key,t:(1.30+.48*ss(.0,.17,t)) if key=='front' else (1.22+.36*ss(.0,.17,t))            # half width of a panel in radians; the gap above z .85 is the side opening
def panelrad(key,c,t,p,z):return HR(p,z)+(.003+.030*np.maximum(t,0)**.9+.027*ss(.55,1,t))*(P.panel(key,c,t)[0]-.45)-(.0045 if key=='back' else 0)
for key,E,mid in(('front',P.FRONT,0.),('back',P.BACK,PI)):
    e=[0]+[x for x,_ in E]+[1];d=[0]+[q for _,q in E]+[0]
    for k in range(len(e)-1):
        a_,b_=e[k],e[k+1];m=9 if b_-a_>.14 else 7;c=np.linspace(a_,b_,m);up0=d[k]<0;up1=d[k+1]>0            # which ends of this piece lie on top of their neighbour
        C_,T_=np.meshgrid(c,TR_);zz=np.broadcast_to(ZR[:,None],C_.shape);ov=.008+.055*np.maximum(T_,0);eps=2e-4;ci=C_.copy();ci[:,0]+=eps;ci[:,-1]-=eps
        pp=(C_*2-1)*half(key,T_);f_=np.linspace(0,1,m);pp=pp+ov*(ss(.55,1,f_)*up1)[None]-ov*(ss(.45,0,f_)*up0)[None]
        rr=panelrad(key,ci,T_,pp,zz);zz=zz-(.007*(P.panel(key,ci,T_)[0]-.5)+.004*np.sin(pp*4+1.))*(T_>.999);G=pol(pp+mid,zz,rr);n=outw(G,[0,CY,.5]);base=unit(pol(pp+mid,0*zz,1.)-[0,CY,0]+[0,0,.22]);n=unit(n*.75+base*.25)
        uvv=reg(P.M[key],np.clip(C_,0,1),T_.clip(0,1),2);ln=np.full(C_.shape,.25);ln[-1]=1;ln[:,0]=1 if up0 else .15;ln[:,-1]=1 if up1 else .15;add('hakama',G,uvv,MAIN,n,SW_,line=ln)
        for on,j,s_ in((up0,0,1),(up1,-1,-1)):                                # the cloth turns under at the fold
            if on:g0=G[:,j];p0=pp[:,j]+mid+s_*.10*(.2+TR_);g1=pol(p0,zz[:,j],rr[:,j]-(.004+.022*TR_));add('hakama',np.stack([g0,g1],1),np.full((len(ZR),2,2),(1920.,1400.)),MAIN,np.stack([unit(g0-g1)]*2,1),SW_,line=.2,lit=.45)
# plain inner cloth: no light falls through between the pleats, and the hakama has an inside
p_=np.arange(40)/40*2*PI;z_=np.array([.62,.45,.28,ZH+.004]);G=np.array([pol(p_,z,HR(p_,z)-.008-.028*(ZT-z)/(ZT-ZH)) for z in z_]);add('inside',G,np.full((4,41,2),(1920.,1440.)),MAIN,outw(G,[0,CY,.4],gnorm(G,True)),SW_,True,line=.2,lit=.35)
# white cloth in the side openings
for s in(1,-1):pp,zz=np.meshgrid(np.linspace(1.36,1.98,5),np.linspace(1.02,.868,5));G=pol(pp*s,zz,np.minimum(HR(pp,zz)-.0085,torso(pp,zz)+.011));add('slit',G,reg(P.R['slit'],(pp-1.12)/.94,(1.02-zz)/.22),TRIM,outw(G,[0,CY,.9]),SW_,line=0)
# ------------------------------------------------------------------ body of the kosode
ge2=np.linspace(-1.25,1.34,53);R2=shell(*np.meshgrid(gp,ge2))
for j in range(72):g=~np.isnan(R2[:,j]);R2[:,j]=np.interp(ge2,ge2[g],R2[g,j])
R2=blur(R2,7)
def K(p,e,o=0.):
    """point of the cloth surface seen from the chest centre at angle p, elevation e, o metres outside. Below the chest the cloth falls straight to the belt and blouses a little over it"""
    p,e=np.broadcast_arrays(np.mod(p,2*PI),np.asarray(e,float));r=MC(np.concatenate([R2,R2[:,:2]],1),[np.clip((e+1.25)/2.59*52,0,52),p/(2*PI)*72],order=1)+o;G=CC+np.stack([np.sin(p)*np.cos(e),-np.cos(p)*np.cos(e),np.sin(e)],-1)*r[...,None]
    z=G[...,2];h=np.hypot(G[...,0],G[...,1]-CY);ph=np.arctan2(G[...,0],-(G[...,1]-CY));lo=torso(ph,1.166)*.90+.002+o;k=ss(1.17,1.09,z);want=np.maximum(h,lo*k+h*(1-k))+.010*np.exp(-((z-1.045)/.028)**2);s=want/np.maximum(h,1e-6);G=G.copy();G[...,0]*=s;G[...,1]=CY+(G[...,1]-CY)*s;return G
# the collar line of the side that lies on top (her left): angle, elevation, from the back of the neck down to the belt on her right
CL_=np.array([(PI,1.215),(2.55,1.215),(2.0,1.215),(1.55,1.19),(1.15,1.09),(.80,.935),(.50,.765),(.22,.585),(-.04,.395),(-.28,.16),(-.48,-.16),(-.62,-.58),(-.70,-1.0),(-.72,-1.20)])
etop=lambda p:np.interp(wrapabs(p),CL_[8::-1,0],CL_[8::-1,1]+.01)
nb=84;pb=np.arange(nb)/nb*2*PI;tv=np.array([0,.06,.13,.21,.30,.39,.48,.57,.66,.75,.84,.92,1.]);ee=etop(pb)[None]*(1-tv[:,None])-1.17*tv[:,None];G=K(pb[None],ee,.0065);d_,r_=P.kosode(pb/(2*PI),tv[:,None]);nr=gnorm(G,True);nr=nr if (nr*(G-CC)).sum()>0 else -nr;G=G+nr*(.0050*r_-.0045*d_)[...,None];G[...,2]=np.maximum(G[...,2],.998)
add('kosode',G,np.stack([reg(P.R['body'],np.linspace(0,1,nb+1),t) for t in tv]),TRIM,nr,bodyw(.45),True,line=.35,lit=np.interp(tv,[0,.07,.16,.84,1],[.50,.72,1,1,.62])[:,None]*np.ones((1,nb)))
def collar(name,s,off,shift,w,th,key,n,e1=1.):
    """collar band beside the collar line; shift moves it towards the neck, e1: where it ends"""
    q=spl(CL_,160)[:int(160*e1)];e_=.02;Cv=K(q[:,0],q[:,1],off);nrm=unit(np.cross(K(q[:,0]+e_,q[:,1],off)-K(q[:,0]-e_,q[:,1],off),K(q[:,0],q[:,1]+e_,off)-K(q[:,0],q[:,1]-e_,off)));nrm=nrm*np.sign((nrm*(Cv-CC)).sum(1))[:,None];nrm=unit(GF2(nrm,(5,0),mode='nearest'));Cv=GF2(Cv,(3,0),mode='nearest')
    tg=unit(np.gradient(Cv,axis=0));up=unit(np.cross(tg,nrm));up=up*np.sign(up[:30,2].sum());back=ss(1.6,2.4,q[:,0]);Cv=Cv+up*shift;Cv[:,1]+=.006*back;ix=np.unique(np.linspace(0,np.nonzero(Cv[:,2]>1.0)[0][-1],n).astype(int));Cv,nrm,up=Cv[ix],nrm[ix],up[ix]
    if s<0:Cv,nrm,up=[x*[-1,1,1] for x in(Cv,nrm,up)]
    band(name,Cv,nrm,up,w,th,key,wf=bodyw(0),wrap=False,line=.7)
for s,o in((-1,0.),(1,.0042)):collar('collar_in',s,.0050+o,.0185,.0150,.0016,'under',26,.615 if s<0 else .80);collar('collar_red',s,.0066+o,.0125,.0100,.0016,'redline',36,.62 if s<0 else 1.);collar('collar',s,.0092+o,.0000,.0270,.0026,'collar',34,.64 if s<0 else 1.)
# ------------------------------------------------------------------ belt and ties of the hakama
fx,fz=np.array([1.,0,0]),np.array([0,0,1.])
for z,o,w in((1.016,.0045,.022),(.997,.0070,.026)):p=np.arange(40)/40*2*PI;Cv=pol(p,z,HR(p,min(z,ZT))+o);band('belt',Cv,unit((Cv-[0,CY,0])*[1,1,0]),np.tile([0,0,1.],(40,1)),w,.0028,'belt',mat=MAIN,wf=SW_,R_=P.M['belt'],line=.8)
def onfront(x,z,o):
    """point in front of the hakama at sideways x"""
    p=0.
    for _ in range(14):p=p+.8*(x-float((HR(p,z)+o)*math.sin(p)))/max(.06,float(HR(p,z))*math.cos(p))
    return pol(p,z,float(HR(p,z))+o)
def cross(c,X,Y,Zn,s):                                                     # white crossed stitch
    for a_ in(1,-1):d=unit(X*.72+Y*a_);e_=unit(np.cross(Zn,d))*.0011;G=np.array([[c-d*s-e_,c+d*s-e_],[c-d*s+e_,c+d*s+e_]])+Zn*(.0006+.0003*a_);add('stitch',G,swatch('ivory',2,2),TRIM,np.broadcast_to(Zn,(2,2,3)),SW_,line=0)
KN=onfront(0,.997,.016)
def ribbon(name,Cv,Wd,w,uv0=0.,uv1=1.,n0=None,line=.9):
    """flat ribbon along Cv, width direction Wd"""
    Cv=np.asarray(Cv,float);Wd=unit(np.asarray(Wd,float)+0*Cv);w=np.broadcast_to(w,len(Cv));T=unit(np.gradient(Cv,axis=0));nn=unit(np.cross(T,Wd));
    if n0 is not None and (nn*n0).sum()<0:nn=-nn
    G=np.stack([Cv+Wd*(w*k)[:,None]+nn*o for k,o in((-.5,0),(-.46,.0017),(0,.0021),(.46,.0017),(.5,0),(.46,-.0017),(-.46,-.0017))],1);N3=np.stack([unit(nn*a+Wd*b) for a,b in((.1,-1),(1,-.45),(1,0),(1,.45),(.1,1),(-1,.4),(-1,-.4))],1);r=P.M['ribbon'];v=np.linspace(uv0,uv1,len(Cv));add(name,G,np.stack([np.stack([r[0]+4+u*(r[2]-r[0]-8)+0*v,r[1]+4+v*(r[3]-r[1]-8)],-1) for u in(0,.04,.5,.96,1,.96,.04,0)],1),MAIN,N3,SW_,True,line=line)
for s in(1,-1):
    t=np.linspace(0,1,13);q=np.sin(PI*t);x=s*(.004+.078*q**.8);y=-.013*np.sin(t*2*PI)-.006-.014*q;z=.008-.030*q**1.5-.010*np.sin(t*2*PI);ribbon('tie',KN+np.stack([x,y,z],-1),np.stack([.10*s*q,0*t,1+0*t],-1),.020+.022*q**1.5,.02,.60)
    zt=np.linspace(0,1,10);zz=.990-.335*zt*(1 if s>0 else .90);xx=s*(.012+.046*zt**.8)+.003*np.sin(zt*7+s);Cv=np.array([onfront(x_,z_,.016+.008*q_) for x_,z_,q_ in zip(xx,zz,zt)]);Cv[0]=KN+[s*.004,-.004,-.006];ribbon('tie',Cv,fx+[0,0,s*.06],.028+.012*zt,.02,1.,np.array([0,-1.,0]))      # the hanging end
    for q_ in(.80,.90):i=int(q_*9);c=Cv[i]*(1-q_*9+i)+Cv[min(i+1,9)]*(q_*9-i);cross(c+[0,-.0032,0],fx,fz,np.array([0,-1.,0]),.010)
t=np.linspace(-1,1,5);G=np.array([[KN+[.0125*u*(1-.10*(1-abs(v))),-.0155*math.sqrt(max(0,1-abs(u)**2.6))*(1-.15*v*v)+.003,.0165*v] for u in t] for v in np.linspace(-1,1,4)]);add('tie',G,np.stack([reg(P.M['knot'],(t+1)/2,(1-v)/2) for v in np.linspace(-1,1,4)]),MAIN,outw(G,KN+[0,.01,0]),SW_)
# ------------------------------------------------------------------ hanging sleeves, modelled as worn. Loops run from the armhole to the open cuff; each goes round from the fold over the arm to the lower edge
SLEEVE_CHAINS={};NA=34;NS=25
def near(P_,a,b):t=np.clip(((P_-a)@(b-a))/((b-a)@(b-a)),0,1);return t,a+t[:,None]*(b-a)
for s,nm in((1,'left'),(-1,'right')):
    m_=np.array([s,1,1]);S0,E0,H0=[WN.pt(nm+x)*m_ for x in('UpperArm','LowerArm','Hand')];fd=unit(H0-E0);ud=unit(E0-S0);cu=H0-fd*.020                    # the cuff sits two centimetres before the wrist
    sv=np.linspace(0,1,NS);zb=cu[2]-.262
    Tk=np.array([S0+[-.006,0,.046],S0+[.030,-.018,.022],E0-ud*.085+[.020,-.048,.0],E0*.72+H0*.28+[.006,-.008,.048],cu*.55+E0*.45+[.004,-.004,.046],cu+[.002,.004,.040]])
    Bk=np.array([S0+[-.010,.012,-.082],S0*.55+E0*.45+[.000,.050,-.040],E0+[.016,.052,-.050],[E0[0]+.030,E0[1]+.060,zb+.045],[E0[0]*.72+cu[0]*.28+.026,E0[1]*.66+cu[1]*.34+.030,zb+.006],[cu[0]+.040,cu[1]+.055,zb-.004],[cu[0]+.022,cu[1]+.006,zb+.004]])
    TT,BB=PCH([0,.16,.42,.60,.80,1.],Tk)(sv),PCH([0,.20,.38,.54,.68,.86,1.],Bk)(sv);ang=np.radians(PCH([0,.25,.5,.75,1.],[88,62,18,-8,-24])(sv));Lat=np.stack([np.cos(ang),np.sin(ang),0*ang],-1)          # outward direction across the bag
    a=np.arange(NA)/NA;v=.5-.5*np.cos(2*PI*a);q=np.sin(2*PI*a);q[np.abs(q)<1e-9]=0;sd=np.sign(q)*np.abs(q)**.72;side=np.sign(sd);dip,rid=P.sleeve(a[None],sv[:,None]);G=np.zeros((NS,NA,3))
    for i in range(NS):w=.043*(1-ss(.18,.62,v))+(.030+.008*ss(.55,1,sv[i])+.010*(1-ss(0,.35,sv[i])))*ss(.18,.62,v);G[i]=TT[i]+(BB[i]-TT[i])*v[:,None]+Lat[i]*(sd*w)[:,None]
    low=ss(.15,.5,v)[None]*ss(.25,.6,sv)[:,None];G=G+Lat[:,None]*(side*(.008*rid-.012*dip)*(.35+.65*low))[...,None]
    cf=ss(.80,1,sv)[:,None]*ss(.25,.55,v)[None];G=G+Lat[:,None]*(.007*np.sin(v*9+np.where(sd>=0,0,2.2))[None]*cf)[...,None]                         # the open edge is not a flat card
    def clear(Q,gap=.0075):
        """outside the arm and outside the hakama"""
        q=Q.reshape(-1,3).copy()
        for a0,b0,r0,r1 in((S0+ud*.03,E0,.0335,.0270),(E0,cu+fd*.01,.0280,.0215)):t,c=near(q,a0,b0);dd=q-c;l=np.linalg.norm(dd,axis=1);k=np.maximum(l,r0+(r1-r0)*t+gap);q=c+dd/np.maximum(l,1e-6)[:,None]*k[:,None]
        ph=np.arctan2(q[:,0],-(q[:,1]-CY));h=np.hypot(q[:,0],q[:,1]-CY);m=ss(1.10,1.04,q[:,2]);hh=np.maximum(h,HR(ph,np.minimum(q[:,2],ZT))+.020)*m+h*(1-m);q[:,0]*=hh/h;q[:,1]=CY+(q[:,1]-CY)*hh/h;return q.reshape(Q.shape)
    for _ in range(3):G=clear(G);G[1:-1]=G[1:-1]*.6+.2*(G[2:]+G[:-2])
    G=clear(G);nn=gnorm(G,True);nn=nn if (nn*(G-G.mean(1,keepdims=True))).sum()>0 else -nn;nn=unit(nn*.6+.2*(np.roll(nn,1,1)+np.roll(nn,-1,1)))
    flank=(ss(0,.5,np.abs(sd))*side)[None,:,None];nn=unit(nn+flank**2*(.55*Lat[:,None]*flank+[0,0,.28])*ss(.2,.5,sv)[:,None,None])          # the broad sides are lit as one hanging sheet
    # weights: shoulder, upper arm, forearm; what hangs below the forearm goes to the plumb chain
    J_=[E0*.45+cu*.55+x for x in np.array([(.010,.010,-.020),(.014,.012,-.130),(.016,.014,-.250)])];name=f'sleeve_{nm}';SLEEVE_CHAINS[name]=(WN.chain(name,[x*m_ for x in J_],nm+'LowerArm',poses.HANG['sleeve_']),nm+'LowerArm')
    def wts(Q):
        q=Q.reshape(-1,3);t1=((q-S0)@ud)/np.linalg.norm(E0-S0);_,c1=near(q,S0,E0);_,c2=near(q,E0,cu);d1,d2=np.linalg.norm(q-c1,axis=1),np.linalg.norm(q-c2,axis=1);lo=np.maximum(ss(-.030,.030,d1-d2),ss(.045,.120,np.minimum(c2[:,2],E0[2]+.04)-q[:,2]));sh_=ss(.02,-.22,t1)*(1-lo);hg=lo*ss(.005,.120,c2[:,2]-q[:,2]);h2=ss(.11,.20,c2[:,2]-q[:,2])
        return [norm({nm+'Shoulder':sh_[i]*.6,'upperChest':sh_[i]*.25,nm+'UpperArm':(1-lo[i])-sh_[i]*.85,nm+'LowerArm':lo[i]-hg[i],name+'_1':hg[i]*(1-h2[i]),name+'_2':hg[i]*h2[i]}) for i in range(len(q))]
    def even(wl,sh,it=6):
        """weights evened out over the grid, so that the corner behind the elbow stays round when the arm moves"""
        ks=sorted({k for w in wl for k in w});W_=np.array([[w.get(k,0) for k in ks] for w in wl]).reshape(*sh,-1)
        for _ in range(it):r0=W_[0].copy();W_=.5*W_+.125*(np.roll(W_,1,1)+np.roll(W_,-1,1)+np.concatenate([W_[:1],W_[:-1]])+np.concatenate([W_[1:],W_[-1:]]));W_[0]=r0
        return [norm(dict(zip(ks,w))) for w in W_.reshape(-1,len(ks))]
    wg=even(wts(G),G.shape[:2]);row=lambda i:wg[(i%NS)*NA:(i%NS)*NA+NA]
    ln=np.full(G.shape[:2],.45);ln[-1]=1;ln[0]=.3;ua=np.linspace(0,1,NA+1);xadd('sleeve',G*m_,np.stack([reg(P.R['sleeve'],ua,t) for t in sv]),TRIM,nn*m_,wg,wrapu=True,line=ln)
    # thickness of the cuff and the lining seen through the opening
    IN=((-2,.0055),(-4,.0060),(-7,.0065),(-10,.0070));L_=np.array([G[-1],G[-1]-nn[-1]*.0042+fd*.0006]+[G[i]-nn[i]*x for i,x in IN]);ln_=-np.stack([-nn[-1]*.3-fd,nn[-1]]+[nn[i] for i,_ in IN]);uvl=np.stack([reg(P.R['lining'],ua,t) for t in(0,0,.25,.45,.75,1.)]);uvl[0]=swatch('ivory',1,NA+1)[0];one=np.ones((1,NA))
    xadd('lining',L_*m_,uvl,TRIM,unit(ln_)*m_,sum([row(i) for i in(-1,-1,-2,-4,-7,-10)],[]),wrapu=True,line=np.array([1,.6,0,0,0,0])[:,None]*one,lit=np.array([1,1,1,.97,.9,.8])[:,None]*one)
    # tassel of the cuff cord at the lower corner
    c0=G[-1][np.argmin(G[-1][:,2])]+[0,-.003,.006];wt=lambda v:{name+'_2':1.};rope('cuffcord',(c0+np.array([(0,0,0),(.001,-.003,-.012),(.001,-.003,-.026)]))*m_,.0017,P.R['cord'],TRIM,wt,True,5)
    zc=np.array([0,.0035,.009,.030,.041]);rope('cuffcord',(c0+np.stack([0*zc+.001,0*zc-.003,-.025-zc],-1))*m_,1.,P.R['tassel'],TRIM,wt,True,8,taper=np.array([.0024,.0046,.0040,.0060,.0068]))
# ------------------------------------------------------------------ the bell in the two hands. Its loop leans back, so the slot looks at the viewer above the fingers
BC=np.array(poses.BELL['idle'],float);BR=poses.BELL_R-.0012;WN.same('prop_left','leftHand');pw=lambda v:{'prop_left':1.};bh=np.radians(33);ax_=unit([-.10,math.sin(bh),math.cos(bh)]);fr_=np.array([0,-1.,0]);fr_=unit(fr_-ax_*(ax_@fr_));sx_=np.cross(ax_,fr_);sx_=sx_*np.sign(sx_[0])
la=np.radians([90,76,60,42,24,9,6,3,0,-3,-6,-14,-28,-44,-62,-80,-90]);bump=np.interp(np.degrees(la),[-9,-6,-3,0,3,6,9],[0,.0006,.0024,.0027,.0024,.0006,0]);nu=28;lo_=np.arange(nu)/nu*2*PI-PI
nn=np.cos(la)[:,None,None]*(np.sin(lo_)[None,:,None]*sx_+np.cos(lo_)[None,:,None]*fr_)+np.sin(la)[:,None,None]*ax_;G=BC+nn*(BR-.0012+bump)[:,None,None];uvb=np.stack([np.stack([np.arange(nu+1)/nu*2040+4,np.full(nu+1,1028+(.5-l/PI)*1016)],-1) for l in la]);xadd('bell',G,uvb,METAL,nn,[pw(0)]*(len(la)*nu),wrapu=True)
msw=lambda i:(i*256+70,20,i*256+186,1000)                                         # swatch columns of metal.png
t=np.linspace(0,2*PI,13);rope('bell',BC+ax_*(BR+.006)+np.outer(np.cos(t),sx_)*.0062+np.outer(np.sin(t),ax_)*.0070,.0017,msw(0),METAL,pw,True,6)
KB=BC+ax_*(BR+.012)+fr_*.004;ups=unit(ax_*.9+[0,-.25,.35])
for s in(1,-1):
    t=np.linspace(0,1,13);Cv=KB+np.outer(s*.027*np.sin(PI*t)**.8,fx)+np.outer(.0105*np.sin(2*PI*t)+.007*np.sin(PI*t),ups)+np.outer(.004*np.sin(PI*t),[0,-1.,0]);rope('bellcord',Cv,.0021,P.R['cord'],TRIM,pw,True,6)
    d=[unit(ax_+fx*s*.12),unit(ax_*.80+fx*s*.62+fr_*.18),unit(ax_*.45+fx*s*.92+fr_*.24),unit(ax_*.05+fx*s+fr_*.22)];rope('bellcord',spl([KB+[0,0,-.002]]+[BC+x*(BR+.0030) for x in d],10),.0018,P.R['cord'],TRIM,pw,True,6)       # two ends lie on the bell
G=np.array([[KB+np.array([math.sin(f)*math.cos(q),-math.sin(f)*math.sin(q),math.cos(f)])*[.0056,.0050,.0062] for q in np.arange(8)/8*2*PI] for f in np.linspace(.01,PI-.01,6)]);xadd('bellcord',G,swatch('red',6,9),TRIM,unit(G-KB),[pw(0)]*48,wrapu=True,line=.4)
exec(compile(open(H+'/feet.py').read(),'feet.py','exec'))                      # socks with a split toe, sandals
_c=[(JT[n+'UpperArm'],JT[n+'LowerArm'],JT[n+'LowerArm']*.45+JT[n+'Hand']*.55) for n in('left','right')]
COVER=dict(capsules=[dict(a=(a-unit(b-a)*.05).tolist(),b=b.tolist(),radius=.075) for a,b,c in _c]+[dict(a=b.tolist(),b=c.tolist(),radius=.06) for a,b,c in _c],boxes=[dict(min=[-.2,-.2,.17],max=[.2,.2,1.19]),dict(min=[.060,-.2,1.1],max=[.16,.2,1.285]),dict(min=[-.16,-.2,1.1],max=[-.060,.2,1.285]),dict(min=[-.1,.030,1.1],max=[.1,.2,1.285])])
COLOURS=dict(gown_main='#cc253c',gown_trim='#FFFFFF',metal='#F0BB55');SPRINGS={'sleeve':dict(maxAngleDeg=[5,7]),**{f'skirt_{i}':dict(maxAngleDeg=[.5,.6,.8]) for i in(3,4,5)},'skirt':dict(maxAngleDeg=[2,2.5,3])};EXTRA_JSON={'drop':['UnderSlip']}
SKR={z:[round(float(HR(np.radians(a_),z)),3) for a_ in(40,60,80,95)] for z in(.85,.80,.75,.70,.65,.60)}
ST['TOTAL']=sum(ST.values());exec(open(H+'/finish.py').read())
