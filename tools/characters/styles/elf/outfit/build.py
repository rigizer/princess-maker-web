"""River guardian's outfit: long ivory skirt, teal tunic with two leaf-shaped panels, fitted long sleeves, half cape over her right shoulder."""
import os;H=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(H+'/kit.py').read(),'kit.py','exec'))
from posed import skeleton,skin
from scipy.ndimage import map_coordinates,gaussian_filter1d as gf1
NCH=8;CHAIN_Z=(.955,.58,.19);SKIRT_STIFF=.45
COLOURS=dict(gown_main='#5FC3B6',gown_trim='#FFFFFF',metal='#F0BB55')
fx,fz=np.array([1.,0,0]),np.array([0,0,1.]);bw0=bodyw(0);p2=lambda n:np.arange(n)/n*2*PI
# ------------------------------------------------------------------ skirts
def prof(p,z):
    """long narrow A: rests on the hips, then falls straight to the ankle"""
    p=np.asarray(p,float);d=np.maximum(P.waistz(wrapabs(p))-z,0);r=torso(p,np.minimum(z,10)*0+WZ-.004)-cinch(p,WZ-.004)*np.exp(-(d/.05)**2)
    a=r+.004+.027*(1-np.exp(-d/.085))+.066*d+.014*ss(.45,.83,d)
    return np.maximum(a,torso(p,np.maximum(z,Z(.80)))+.0095*ss(.02,.10,d))
SKIRT_R=lambda p,z:float(prof(np.array([p]),np.array([z]))[0])
def skirtw():
    bw=bodyw(0)
    def f(p,i=0,j=0):
        z=p[2];ph=math.atan2(p[0],-(p[1]-CY))%(2*PI);u=ph/(2*PI)*NCH;a0=int(u)%NCH;g=u-int(u);g=g*g*(3-2*g);top=float(ss(Z(1.012),Z(.90),z));low=float(ss(Z(.70),Z(.44),z));o={}
        if top<1:
            for n,x in bw(p).items():o[n]=o.get(n,0)+x*(1-top)
        for c,x in((a0,1-g),((a0+1)%NCH,g)):o[f'skirt_{c}_1']=top*x*(1-low);o[f'skirt_{c}_2']=top*x*low
        return norm(o)
    return f
skw=skirtw()
def urad(p,z,flat=False):
    t=np.clip((Z(.72)-z)/(Z(.72)-P.HEM1),0,1);rel=.72 if flat else P.G['under'](p,t)[0];return prof(p,z)-.006+(.008+.022*ss(0,.9,t))*(rel-.72)+.010*t**3
def under(p,t,flat):
    z=Z(.72)*(1-t)+P.HEM1*t;rel=.72 if flat else P.G['under'](p,t)[0];return pol(p,z-(0 if flat else .010*(rel-.72)*t**3),urad(p,z,flat))
gathered('under','under',P.G['under'].cols(4),np.linspace(0,1,9)**.95,under,skw,.55,.5)
def trad(p,z,flat=False):
    """tunic over the skirt: calm on top, its own folds lower down; never inside the skirt"""
    d=np.maximum(P.waistz(wrapabs(p))-z,0);t=np.clip((P.ZT0-P.iZ(z))/(P.ZT0-P.ZT1),0,1);rel=.75 if flat else P.G['tunic'](p,t)[0];k=ss(P.hem(p),P.hem(p)+.16,z);r=prof(p,z)+.0035+.024*ss(.03,.40,d)*(rel-.75)*(.45+.55*k)+.010*(1-k)*ss(.15,.5,d)
    lo=np.max([urad(p+q,z) for q in(-.06,-.03,0,.03,.06)],0);return np.maximum(r,np.where(z<Z(.73),lo+.0045,0))
tun=lambda p,z,o=0.:pol(p,z,trad(p,z)+o)
def tunn(p,z,mix=.22):
    e=.01;n=lambda fl:unit(np.cross(pol(p+e,z,trad(p+e,z,fl))-pol(p-e,z,trad(p-e,z,fl)),pol(p,z+e,trad(p,z+e,fl))-pol(p,z-e,trad(p,z-e,fl))));return unit(n(False)*mix+n(True)*(1-mix))
tips=np.radians([0,3,8,15,24,34,44,54,64,73,80,86,90,94,101,109,118,128,138,148,157,165,172,177,180.]);tips=np.concatenate([tips[1:-1]*-1,tips]);cols=P.G['tunic'].cols(5)
pt=np.sort(np.concatenate([tips,[c for c in cols if abs(c-tips).min()>.03]]))
tt=np.array([0,.05,.11,.19,.29,.40,.52,.64,.76,.88,1.]);zt=P.waistz(wrapabs(pt))+.004;ZZ=zt*(1-tt[:,None])+P.hem(pt)*tt[:,None];u1=np.append(P.uf(pt,P.KU['tunic']),1.+P.uf(pt[0],P.KU['tunic']))
r_=P.M['tunic'];uv=np.stack([np.minimum(r_[0]+np.broadcast_to(u1,(len(tt),len(u1)))*(r_[2]-r_[0]),r_[2]+3),r_[1]+(P.ZT0-P.iZ(np.concatenate([ZZ,ZZ[:,:1]],1)))/(P.ZT0-P.ZT1)*(r_[3]-r_[1])],-1)
PT=np.broadcast_to(pt,ZZ.shape);_n=tunn(PT,ZZ,.12);_f=lambda a,b:pol(a,b,prof(a,b));_b=unit(np.cross(_f(PT+.14,ZZ)-_f(PT-.14,ZZ),_f(PT,ZZ+.02)-_f(PT,ZZ-.02)));_n=unit(.80*_b+.20*unit(gf1(_n,2.,axis=1,mode='wrap')));add('tunic',tun(PT,ZZ),uv,MAIN,_n,skw,True,line=np.where(tt[:,None]==1,.8,.5)+0*ZZ)
def strip(name,A,B,nA,nB,wf,key,tile,rows=(0.,.03,.5,.97,1.),h=(-.0008,.0030,.0036,.0030,-.0006),line=.9):
    """trim laid on a surface between two curves A (inner) and B (edge); tile: metres of one picture"""
    G=np.stack([A*(1-v)+B*v+unit(nA*(1-v)+nB*v)*o for v,o in zip(rows,h)]);nn=np.stack([unit(nA*(1-v)+nB*v) for v in rows]);mid=(A+B)/2;al=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]);uu=al/tile;x0,y0,x1,y1=P.R[key];bb=len(V);n_=len(A)
    tg=unit(np.gradient(mid,axis=0));sh_=((A-B)*tg).sum(1)/tile
    for i in range(len(rows)):
        for j in range(n_):V.append(G[i,j]);N.append(nn[i,j]);W.append(wf(G[i,j],i,j) if callable(wf) else wf[j]);C.append((line,1,1))
    for i in range(len(rows)-1):
        for j in range(n_-1):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];a_=[G[x,y] for x,y in q];fn=np.cross(a_[2]-a_[0],a_[3]-a_[1])
            if np.linalg.norm(fn)<1e-11:continue
            if fn@nn[i,j]<0:q=q[::-1]
            t=int(np.floor((uu[j]+uu[j+1])/2));F.append([bb+x*n_+y for x,y in q]);UV.append([(x0+(uu[y]-t+sh_[y]*(.5-rows[x]))*(x1-x0),y0+2+rows[x]*(y1-y0-4)) for x,y in q]);MT.append(TRIM)
    RNG.setdefault(name,[]).append((bb,len(V)));ST[name]=ST.get(name,0)+2*(len(rows)-1)*(n_-1)
def hemband(a0,a1,w,s):
    """band along one leaf edge, from angle a0 to a1 (radians), mitred at both ends"""
    a=np.linspace(a0,a1,400);z=P.hem(a);r=prof(a,z)+.014;x=np.concatenate([[0],np.cumsum(np.abs(np.diff(a))*(r[1:]+r[:-1])/2)]);e=np.stack([x,z],1);tg=unit(np.gradient(e,axis=0));tg=unit(np.stack([gf1(tg[:,0],6,mode='nearest'),gf1(tg[:,1],6,mode='nearest')],1));n=np.stack([-tg[:,1],tg[:,0]],1);n*=np.sign(n[:,1:2]+1e-9);q=e+n*w
    for bad,i,x_ in((q[:,0]<0,0,0.),(q[:,0]>x[-1],-1,x[-1])):               # where the inner line would cross the middle of a point, it stops on the middle
        if bad.any():q[bad]=[x_,q[np.nonzero(~bad)[0][i],1]]
    ai=np.interp(q[:,0],x,a);m=(e+q)/2;k=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(m,axis=0).T)+1e-6)]);u=np.linspace(0,k[-1],max(8,int(k[-1]/.014)));f=lambda y:np.interp(u,k,y);ae,ze,ai,zi=f(a)*s,f(z),f(ai)*s,f(q[:,1])
    strip('border',tun(ai,zi),tun(ae,ze),tunn(ai,zi),tunn(ae,ze),skw,'border',.034*2048/120,h=(-.0006,.0042,.0048,.0042,-.0008))
for s in(1,-1):hemband(0,PI/2,.034,s);hemband(PI/2,PI,.034,s)
# ------------------------------------------------------------------ upper part: one surface from the neck to the waist
ES=np.array([1.26,1.12,.98,.84,.70,.56,.42,.28,.14,.04]);ZS=Z(np.array([1.150,1.128,1.104,1.078,1.050,1.026]));gp_=np.linspace(-PI,PI,145);B_=[]
def bodr(p,z):d=np.maximum(P.waistz(wrapabs(p))+.014-z,0);return taut(p,z)+.0072+.15*d-cinch(p,z)*.9
for e in ES:B_.append(sh(gp_,e+0*gp_,.0062 if e<1.2 else .0035))
for z in list(ZS)+[None]:zz=P.waistz(wrapabs(gp_))-.004 if z is None else 0*gp_+z;B_.append(pol(gp_,zz,bodr(gp_,zz)))
B_=np.array(B_)
for _ in range(2):B_[8:12]=.5*B_[8:12]+.25*(B_[7:11]+B_[9:13])
BL=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(B_,axis=0),axis=2).mean(1))]);BL/=BL[-1]
def bod(p,v,o=0.):
    """point on the bodice: p angle, v 0 neck .. 1 waist, o metres above it"""
    p,v=np.broadcast_arrays(np.mod(np.asarray(p,float)+PI,2*PI)-PI,np.asarray(v,float));r=np.interp(v,BL,np.arange(len(BL)));c=(p+PI)/(2*PI)*144;q=np.stack([map_coordinates(B_[...,k],[np.clip(r,0,len(BL)-1),np.clip(c,0,144)],order=1,mode='nearest') for k in range(3)],-1)
    return q if np.ndim(o)==0 and o==0 else q+bodn(p,v)*np.asarray(o)[...,None]
def bodn(p,v):
    g=lambda a,b:bod(a,np.clip(b,0,1));return unit(np.cross(g(p+.05,v)-g(p-.05,v),g(p,v-.03)-g(p,v+.03)))
pb=np.arange(36)/36*2*PI-PI;vb=np.interp([0,1,2,3,4,5,6,7,8.2,9.6,11,12.2,13.4,14.6,16],np.arange(len(BL)),BL);PG,VG=np.meshgrid(pb,vb);r_=P.M['bodice'];add('bodice',bod(PG,VG),np.stack([r_[0]+np.broadcast_to(np.linspace(0,1,37),(len(vb),37))*(r_[2]-r_[0]),r_[1]+1+np.broadcast_to(vb[:,None],(len(vb),37))*(r_[3]-r_[1]-2)],-1),MAIN,bodn(PG,VG),bodyw(.55),True,line=.6)
# ivory panel in the neckline, a leaf standing on its point, with a gold edge
vp=np.linspace(.02,.80,15);hp=lambda v:.74*(1-((np.clip(v,.02,.80)-.02)/.78)**1.7)**.9;ux=np.linspace(-1,1,11);PP=hp(vp)[:,None]*ux[None];x0,y0,x1,y1=P.R['plastron'];uq=.5+PP/1.48;VP=vp[:,None]+0*PP
add('plastron',bod(PP,VP,.0022+0*PP),np.stack([x0+3+uq*(x1-x0-6),y0+3+(VP-.02)/.78*(y1-y0-6)],-1),TRIM,bodn(PP,VP),bodyw(.55),line=0.)
for s in(1,-1):
    v_=np.concatenate([np.linspace(.02,.70,14),np.linspace(.73,.80,6)]);a_=s*hp(v_);o_=s*.062;B=bod(a_+o_*ss(.80,.74,v_),np.minimum(v_+.016*ss(.5,.8,v_),1),.0014+0*v_);A=bod(a_,v_,.0024+0*v_)
    strip('neckline',A,B,bodn(a_,v_),bodn(a_,v_),bodyw(.55),'goldband',1.,rows=(0,.15,.6,1.),h=(.0002,.0020,.0022,-.0006),line=.6)
# collar: a low stand with upright leaves
ring2=lambda r,z,y:np.stack([r*np.sin(pc),y-(r+.0012)*np.cos(pc),np.full(nc,z)-.005*np.cos(pc)],-1)
G=np.array([ring2(a_+.0045,z_,y_) for z_,y_,a_ in((Z(1.334),.0105,.0362),(Z(1.322),.0110,max(.0350,nk(Z(1.322))-.001)),(Z(1.308),.0118,max(.036,nk(Z(1.3075)))),(Z(1.292),.012,nk(Z(1.297))+.0036))]);add('collar',G,np.stack([reg(P.R['collar'],np.linspace(0,1,nc+1),v) for v in(0,.33,.68,1)]),TRIM,None,bodyw(0),True)
G=np.stack([G[0],G[0]-[0,0,.001]-(G[0]-G[0].mean(0))*[.06,.06,0]]);add('collar',G,np.stack([reg(P.R['goldband'],np.linspace(0,1,nc+1),v) for v in(.2,.8)]),TRIM,np.tile([0,0,1.],(2,nc,1)),bodyw(0),True)
band('collarseam',ring2(nk(Z(1.2955))+.0072,Z(1.2925),.012),unit(np.stack([np.sin(pc),-np.cos(pc),0*pc],-1)),np.tile([0,0,1.],(nc,1)),.0062,.0022,'goldband',wf=bodyw(0))
# ------------------------------------------------------------------ gold leaves
def leaf3(c,L_,Zo,L,w,d,wf,name='leaves',bend=0.,n=5):
    """slender leaf: stalk at c, along L_, face towards Zo; two facets with a raised rib and a thin rim"""
    L_=unit(L_);X=unit(np.cross(unit(Zo),L_));Zo=unit(np.cross(L_,X));t=np.linspace(0,1,n+2);hw=w*.5*np.sin(PI*t**.85).clip(0)**.9;rise=d*np.sin(PI*t).clip(0)**.6;rib=c+np.outer(t*L,L_)+np.outer(bend*L*t*t,X)+np.outer(rise,Zo)
    for sg in(-1,1):
        e=rib+np.outer(sg*hw,X)-np.outer(rise,Zo);nn=unit(Zo*.75+X*sg*.65)
        for i in range(n+1):
            q=[rib[i],rib[i+1],e[i+1],e[i]]
            if i==0:q=[q[0],q[1],q[2]]
            if i==n:q=[q[0],q[1],q[3]]
            if np.cross(q[1]-q[0],q[2]-q[0])@Zo<0:q=q[::-1]
            rawadd(name,q,[tuple(range(len(q)))],[[(4,4)]*len(q)],METAL,wf,nrm=np.tile(nn,(len(q),1)))
def gem(c,X,Y,Zo,r,wf,ng=10):
    X,Y,Zo=map(unit,(X,Y,Zo));vs=[c+Zo*r*.62]+[c+(X*math.sin(i/ng*2*PI)+Y*1.25*math.cos(i/ng*2*PI))*r*.66+Zo*r*.45 for i in range(ng)]+[c+(X*math.sin(i/ng*2*PI)+Y*1.25*math.cos(i/ng*2*PI))*r-Zo*r*.1 for i in range(ng)];g=P.R['gem'];uvf=lambda v:((g[0]+g[2])/2+(v-c)@X/r*72,(g[1]+g[3])/2-(v-c)@Y/(1.25*r)*72);fs=[]
    for i in range(ng):j=(i+1)%ng;fs+=[(0,1+i,1+j),(1+i,11+i,11+j,1+j)]
    vs=np.array(vs);fs=[f if np.cross(vs[f[1]]-vs[f[0]],vs[f[2]]-vs[f[0]])@Zo>0 else f[::-1] for f in fs];rawadd('gem',vs,fs,[[uvf(vs[i]) for i in f] for f in fs],TRIM,wf,line=.4)
# belt with a leaf clasp; a small twig hangs from it on the front panel
nb=36;pw=p2(nb);zw=P.waistz(wrapabs(pw));rb=np.maximum(np.maximum(bodr(pw,zw+.010),bodr(pw,zw)),trad(pw,zw-.012))+.0016;rad=pol(pw,0*pw,1.)-[0,CY,0];band('belt',pol(pw,zw,rb),rad,np.tile([0,0,1.],(nb,1)),.026,.0030,'belt',wf=bw0)
cb=np.array([0,CY-rb[0]-.0042,zw[0]]);FR=np.array([0,-1.,.05])
for s in(1,-1):
    for a_,L,w in((.16,.046,.0125),(-.42,.036,.0105)):leaf3(cb+[s*.004,0,0],[s*math.cos(a_),.10,math.sin(a_)],FR,L,w,.0026,bw0)
gem(cb+[0,-.003,0],fx,fz,FR,.0088,bw0)
for dx,L,a_ in((-.007,.046,-.20),(.007,.040,.24),(0,.064,0)):
    p_=dx/.085;z_=float(zw[0]-.016);a=tun(np.array([p_]),np.array([z_]))[0]+[0,-.0042,0];b=tun(np.array([p_+a_*.35]),np.array([z_-L]))[0]+[0,-.0042,0];leaf3(a,b-a,[0,-1,.1],L,.0115,.0022,skw)
# ------------------------------------------------------------------ sleeves, cuffs, shoulder leaves, shoes
S_=open(H+'/shoe.py').read();SHOE=compile(S_[:S_.index('# instep strap')]+S_[S_.index('fbox='):],'shoe.py','exec')
for s,nm in((1,'left'),(-1,'right')):
    A_=arm_frame(nm);J0,J1,J2,ax,ax2,L1,L2,ou,fw,armr=A_.J0,A_.J1,A_.J2,A_.ax,A_.ax2,A_.L1,A_.L2,A_.ou,A_.fw,A_.armr
    def armw(v,i=0,j=0,nm=nm,J0=J0,J1=J1,ax=ax,ax2=ax2,L1=L1,L2=L2):
        t=(v-J0)@ax;u=float(ss(-.040,.034,t));am=unit(ax+ax2);l=float(ss(-.044,.044,(v-J1)@am));h=float(ss(L2-.012,L2+.014,(v-J1)@ax2))*.9;return norm({nm+'Shoulder':(1-u)*.7,'upperChest':(1-u)*.3,nm+'UpperArm':u*(1-l),nm+'LowerArm':u*l*(1-h),nm+'Hand':u*l*h})
    th=p2(16);sq=[];T=L1+L2-.030
    for d_,g_ in((-.022,.0125),(.006,.0125),(.035,.0105),(.075,.0078),(.13,.0066),(.19,.0060),(L1-.064,.0066),(L1-.046,.0072),(L1-.030,.0078),(L1-.014,.0084),(L1+.002,.0086),(L1+.018,.0084),(L1+.034,.0078),(L1+.050,.0072),(L1+.066,.0068),(L1+.09,.0070),(L1+.14,.0066),(T,.0058)):
        up=d_<L1;c=J0+ax*d_ if up else J1+ax2*(d_-L1);k=float(ss(L1-.066,L1+.066,d_));a=unit(ax*(1-k)+ax2*k);r=np.array([armr(c,a,p) for p in th]);r=(r+np.roll(r,1)+np.roll(r,-1))/3;o2=unit(ou-a*(ou@a));f2=unit(fw-a*(fw@a));r=np.maximum(r,.02)+g_+.0008*np.sin(3*th+d_*40);sq.append(c+np.outer(np.cos(th)*r,o2)+np.outer(np.sin(th)*r,f2))
    G=np.array(sq);vv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))]);vv/=vv[-1];ra=unit(G-G.mean(1,keepdims=True));nn=gnorm(G,True);nn=nn if (nn*ra).sum()>0 else -nn
    add('sleeve',G,np.stack([reg(P.R['sleeve'],np.linspace(0,1,17),v) for v in vv]),TRIM,unit(nn*.6+ra*.4),armw,True,line=.9)          # u 0 and 1: outer side; the painting is turned half round
    # cuff: teal, drawn out to a leaf point over the back of the hand
    o2,f2=A_.ou2,A_.f2;tc=p2(20);back=lambda p:np.exp(-(np.minimum(p%(2*PI),2*PI-p%(2*PI))/.62)**2);cw=J1+ax2*(L2-.052);rw=np.array([armr(cw,ax2,p) for p in tc]).mean()+.0102;ln=.050+.052*back(tc);G=[]
    for t in(0,.25,.5,.75,1.):w_=rw+.0016+.0010*t+.003*t*t;G.append(cw+np.outer(ln*t,ax2)+np.outer(np.cos(tc)*(w_*(1-.30*back(tc)*t*t)),o2)+np.outer(np.sin(tc)*w_*(1+.04*t),f2))
    G=np.array(G);nn=gnorm(G,True);ra=G-G.mean(1,keepdims=True);nn=nn if (nn*ra).sum()>0 else -nn;add('cuff',G,np.stack([reg(P.M['ribbon'],np.linspace(0,1,21),v) for v in(0,.25,.5,.75,1)]),MAIN,nn,armw,True,line=.9)
    cl=lambda X:np.concatenate([X,X[:1]]);strip('cuffedge',cl(G[-1]+unit(G[-2]-G[-1])*.0062),cl(G[-1]),cl(nn[-1]),cl(nn[-1]),armw,'goldband',1.,rows=(0,.2,.8,1.),h=(0,.0016,.0016,-.0004),line=.5)
    nr=np.outer(np.cos(tc),o2)+np.outer(np.sin(tc),f2);band('cufftop',cw+nr*rw,nr,np.tile(-ax2,(20,1)),.0075,.0024,'goldband',wf=armw)
    exec(SHOE)
    # a leaf-shaped tongue rises over the instep, with a small gold leaf on it
    tn=np.linspace(0,1,8);tu=np.linspace(-1,1,7);TG=np.zeros((8,7,3));hwt=.0205*np.sin(PI*(.22+.78*tn)).clip(0)**.75;yc=y0+(.33+.27*tn)*LN;zc=np.array([FB.ray_cast(Vector((float(xm(.36)),y,.3)),Vector((0,0,-1)))[0].z for y in y0+(.33+.20*tn)*LN])
    for i_ in range(8):
        for j_ in range(7):
            o_=np.array([float(xm(.45)),yc[i_]+.020,zc[i_]-.022]);d=unit(np.array([tu[j_]*hwt[i_]*1.25,-.0140,.0200]));h=FB.ray_cast(Vector(o_+d*.12),Vector(-d),.12);rr=.12-h[3] if h[0] else .026;TG[i_,j_]=o_+d*(rr+.0032+.0030*tn[i_]**2+.0012*(1-abs(tu[j_])))
    nT=gnorm(TG);nT[-1]=nT[-2];nT=nT if (nT@np.array([0,-.5,1.])).sum()>0 else -nT;wT=lambda v,i=0,j=0:{nm+'Foot':1.}
    add('tongue',TG,np.stack([reg(P.M['cap'],.5+.46*tu*hwt[i_]/hwt.max(),1-tn[i_]*.96) for i_ in range(8)]),MAIN,nT,wT,line=.9)
    for e in(0,6):strip('tongueedge',TG[:,e]*.80+TG[:,3]*.20,TG[:,e],nT[:,e],nT[:,e],[wT(0)]*8,'goldband',1.,rows=(0,.35,.75,1.),h=(.0003,.0015,.0014,-.0006),line=.5)
    for a_,L_ in((.55,.017),(-.55,.017),(0,.024)):
        uT=unit(TG[5,3]-TG[1,3]);leaf3(TG[1,3]+nT[1,3]*.0022,uT*math.cos(a_)+unit(np.cross(nT[1,3],uT))*math.sin(a_),nT[2,3],L_,.0070,.0016,wT,'shoeleaf',n=4)
# ------------------------------------------------------------------ half cape: hung on her as she stands, then taken back to the rest pose
PM=skeleton(ARM,'idle')
up_=lambda b:'hips' if b.startswith('skirt_') else 'upperChest' if b.startswith('cape_') else b
PV=skin(np.array(V),W,PM,parent=up_);PB=skin(BV,BW,PM);far_=lambda w:sum(x for n,x in w.items() if 'Hand' in n or 'LowerArm' in n or n.startswith('left') and isarm(n) or any(q in n for q in('Thumb','Index','Middle','Ring','Little')))
hv=np.array([far_(w) for w in W]);hb=np.array([far_(w) for w in BW]);nV=len(PV)
T_=BVHTree.FromPolygons([Vector(v) for v in PV]+[Vector(v) for v in PB],[list(map(int,f)) for f in F if max(hv[list(f)])<.6]+[[i+nV for i in f] for f in BF if max(BV[list(f)][:,2])<Z(1.33) and max(hb[list(f)])<.6])
CAPE=[]
def mark(f,*a):b0=len(V);f(*a);CAPE.append((b0,len(V)))
TS=BVHTree.FromPolygons([Vector(v) for v in PV],[list(map(int,f)) for f in F]);AJ=PM['leftUpperArm'];a0p=(AJ@np.append(JT['leftUpperArm'],1))[:3];a1p=(AJ@np.append(JT['leftLowerArm'],1))[:3];AX=unit(a1p-a0p);AU=unit(np.array([.55,0,.85])-AX*(np.array([.55,0,.85])@AX));AF=np.cross(AX,AU);AF=AF if AF[1]<0 else -AF
def onarm(d,a):
    """point on the clothes: d metres down the arm from the joint (negative: over the shoulder), a round it, 0 on top, + to the front"""
    o=a0p+AX*max(d,.012)-AU*.008;q=unit((AU*math.cos(a)+AF*math.sin(a))+AX*(min(0,d-.012)/.046));h=TS.ray_cast(Vector(o+q*.16),Vector(-q),.16);return o,q,(.16-h[3] if h[0] else .05)
def near_w(p):
    q,_,fi,_=TS.find_nearest(Vector(p));f_=list(F[fi]);d=np.array([1/(np.linalg.norm(PV[i]-p)+.004)**2 for i in f_]);o={}
    for i,x in zip(f_,d/d.sum()):
        for n_,w_ in W[i].items():o[n_]=o.get(n_,0)+w_*x
    return norm(o)
def shoulderleaf(a0_,d0,L,wl,lift):
    nu,nv=9,11;tv=np.linspace(0,1,nv);sn=np.array([math.sin(PI*(.20+.80*t))**.72 if t<1 else 0. for t in tv]);O3=np.zeros((nv,nu,3));D3=O3.copy();R3=np.zeros((nv,nu))
    for i,t in enumerate(tv):
        for j,u in enumerate(np.linspace(-1,1,nu)):O3[i,j],D3[i,j],R3[i,j]=onarm(d0+L*t,a0_*(.72+.28*t)+u*wl*.5*sn[i]/.050)
    R3=np.maximum(R3,gf1(gf1(R3,1.5,axis=0,mode='nearest'),1.2,axis=1,mode='nearest'));G_=O3+D3*(R3+lift+.0022*(1-np.abs(np.linspace(-1,1,nu)))[None]+.0016*tv[:,None]**2)[...,None]
    n_=gnorm(G_);n_[-1]=n_[-2];n_=n_ if (n_*D3).sum()>0 else -n_;WN=[[near_w(G_[i,j]) for j in range(nu)] for i in range(nv)]
    add('shoulderleaf',G_,np.stack([reg(P.M['cap'],.5+.5*np.linspace(-1,1,nu)*sn[i],t) for i,t in enumerate(tv)]),MAIN,n_,lambda v,i,j:WN[i][j],line=1.)
    for e in(0,nu-1):strip('leafedge',G_[:,e]*.84+G_[:,4]*.16,G_[:,e],n_[:,e],n_[:,e],[WN[i][e] for i in range(nv)],'goldband',1.,rows=(0,.3,.7,1.),h=(.0004,.0018,.0016,-.0005),line=.6)
for a_ in((-1.02,-.040,.118,.066,.0035),(1.02,-.040,.118,.066,.0035),(0,-.052,.160,.070,.0068)):mark(shoulderleaf,*a_)
CQ=skin([CC],[{'upperChest':1.}],PM)[0];NC,NS,NZ=57,16,60;pc_=np.radians(np.linspace(-38,-206,NC));cc=np.linspace(0,1,NC)
def far(o,d,R=.5):h=T_.ray_cast(Vector(o+d*R),Vector(-d),R);return R-h[3] if h[0] else np.nan
e_=np.linspace(1.10,.10,NS);R1=np.array([[far(CQ,np.array([math.sin(p)*math.cos(e),-math.cos(p)*math.cos(e),math.sin(e)])) for p in pc_] for e in e_])
for r in R1:g=~np.isnan(r);r[:]=np.interp(np.arange(len(r)),np.nonzero(g)[0],r[g]) if g.any() else .05
def capmax(R,s1,s0,n=3):
    """smooth, but never inside what it covers"""
    Q=R.copy()
    for _ in range(n):Q=np.maximum(R,gf1(gf1(Q,s1,axis=1,mode='nearest'),s0,axis=0,mode='nearest'))
    return Q
R1=capmax(R1,3.5,1.2)+.0180;z0=CQ[2]+R1[-1]*math.sin(e_[-1]);r0=R1[-1]*math.cos(e_[-1]);zz=np.linspace(0,.80,NZ);H_=np.zeros((NZ,NC))
for j,p in enumerate(pc_):
    for i,dz in enumerate(zz):v=far(np.array([CQ[0],CQ[1],z0[j]-dz]),np.array([math.sin(p),-math.cos(p),0]));H_[i,j]=0 if np.isnan(v) else v+.0170
Q=np.maximum.accumulate(np.maximum(H_,r0),axis=0);Q=np.maximum.accumulate(capmax(Q,4.0,1.5,5),axis=0)
chem=lambda c:np.interp(c,[0,.10,.25,.45,.62,.80,.92,1.],[.83,.775,.69,.585,.52,.60,.70,.76])
U_=[];TL=[]                                                               # dense sheet: shoulder part, then the fall
for j,p in enumerate(pc_):
    d=np.array([math.sin(p),-math.cos(p),0]);zq=np.linspace(z0[j],Z(chem(cc[j])),41)[1:];a=np.array([CQ+(d*math.cos(e)+np.array([0,0,math.sin(e)]))*R1[i,j] for i,e in enumerate(e_)]+[CQ*[1,1,0]+d*np.interp(z0[j]-z,zz,Q[:,j])+np.array([0,0,z]) for z in zq])
    l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]);TL.append(l[-1]);q=np.linspace(0,l[-1],64);U_.append(np.stack([np.interp(q,l,a[:,k]) for k in range(3)],-1))
U_=gf1(np.array(U_).transpose(1,0,2),1.2,axis=0,mode='nearest');TL=np.array(TL)        # (along, around)
CUT=.20
def cape(c,t,o=0.,flat=False):
    c,t=np.broadcast_arrays(np.asarray(c,float),np.asarray(t,float));s0=CUT*ss(.10,.36,t);g=[np.clip(t,0,1)*63,np.clip(s0+(1-s0)*c,0,1)*(NC-1)];q=np.stack([map_coordinates(U_[...,k],g,order=1,mode='nearest') for k in range(3)],-1);rel=.75 if flat else P.G['cape'](c,t)[0];d=unit((q-CQ)*[1,1,0]+1e-9);return q+d*((.040*ss(.16,.75,t)*(rel-.52)+.020*ss(.35,1,t)+o)[...,None])
def capen(c,t,mix=.38):
    e=.012;f=lambda fl:unit(np.cross(cape(np.minimum(c+e,1),t,0,fl)-cape(np.maximum(c-e,0),t,0,fl),cape(c,np.minimum(t+e,1),0,fl)-cape(c,np.maximum(t-e,0),0,fl)));n=unit(f(False)*mix+f(True)*(1-mix));return n if (n*((cape(c,t)-CQ)*[1,1,.6])).sum()>0 else -n
def capew(c,t):
    """over the shoulder it goes with the arm a little, lower down it swings on its own joints"""
    s0=CUT*float(ss(.10,.36,t));sec=math.exp(-((s0+(1-s0)*c-.33)/.27)**2);u=float(ss(.10,.34,t));l=float(ss(.45,.80,t));arm=.55*sec*u*(1-.55*l);sh_=.35*sec*(1-u);ch=(1-arm)*float(ss(.28,.55,t));k=c*2;i=min(int(k),1);f=k-i;w={'rightUpperArm':arm,'rightShoulder':sh_,'upperChest':max(0,1-arm-ch-sh_)}
    for n,x in((i,1-f),(i+1,f)):w[f'cape_{n}_1']=ch*x*(1-l);w[f'cape_{n}_2']=ch*x*l
    return norm(w)
def capesheet(name,c,t,region,mt,o,flip,line):
    C_,T=np.meshgrid(c,t);n=capen(C_,T);x0,y0,x1,y1=region;add(name,cape(C_,T)+n*o,np.stack([x0+2+C_*(x1-x0-4),y0+2+T*(y1-y0-4)],-1),mt,-n if flip else n,lambda v,i,j:capew(c[j],t[i]),line=line)
ccol=np.unique(np.concatenate([P.G['cape'].cols(4),[1.,.035,.07,.93,.965]]));tcol=np.array([0,.04,.08,.12,.165,.21,.27,.36,.46,.57,.69,.82,.92,1.])
mark(capesheet,'cape',ccol,tcol,P.M['cape'],MAIN,0.,False,1.);mark(capesheet,'capelining',ccol,tcol,P.R['lining'],TRIM,-.0055,True,0.)
def capestrip(c0,t0,c1,t1):strip('capeborder',cape(c0,t0),cape(c1,t1),capen(c0,t0),capen(c1,t1),[capew(a,b) for a,b in zip(c1,t1)],'capeborder',.040*2048/140,h=(-.0006,.0036,.0042,.0036,-.0008))
BWc=.040;tl=np.interp(ccol,cc,TL);ts=tcol;wd=np.array([np.linalg.norm(np.diff(cape(np.linspace(0,1,80),np.full(80,t),0,True),axis=0),axis=1).sum() for t in ts])
mark(capestrip,ccol,1-BWc/tl,ccol,0*ccol+1);mark(capestrip,0*ts+.07,ts,0*ts,ts)
mark(capestrip,0*ts+.93,ts,0*ts+1,ts)
c_=np.linspace(0,1,22);mark(strip,'capeneck',cape(c_,0*c_+.028),cape(c_,0*c_),capen(c_,0*c_+.03),capen(c_,0*c_+.02),[capew(a,0) for a in c_],'goldband',1.,(0,.2,.8,1.),(0,.003,.003,-.001),.6)
# clasp: a gem between leaves where the cape closes
def clasp():
    c=cape(np.array([.045]),np.array([.085]),.005)[0];n=capen(np.array([.05]),np.array([.08]))[0];w={'upperChest':.8,'rightShoulder':.2};u=unit(np.array([0,0,1.])-n*n[2]);r=unit(np.cross(u,n))
    for a_,L,b in((.35,.050,.015),(-.35,.050,.015),(1.15,.040,.013),(-1.15,.040,.013),(2.5,.034,.012),(-2.5,.034,.012)):leaf3(c,-u*math.cos(a_)+r*math.sin(a_),n,L,b,.0030,w)
    gem(c+n*.003,r,u,n,.0112,w)
mark(clasp);ALLP=np.concatenate([PV,np.array(V[nV:])]);nF=[list(map(int,f)) for f in F]
for a,b in CAPE:
    q=skin(np.array(V[a:b]),W[a:b],PM,True,up_);nq=[]
    for w,n in zip(W[a:b],N[a:b]):A=sum(PM[up_(k)]*x for k,x in w.items())/sum(w.values());nq.append(unit(np.linalg.inv(A[:3,:3])@n))
    V[a:b]=list(q);N[a:b]=nq
SLEEVE_CHAINS={}
for i,c in enumerate((0.,.5,1.)):SLEEVE_CHAINS[f'cape_{i}']=(list(skin(cape(np.array([c]*3),np.array([.30,.62,.98]),0,True),[capew(c,t) for t in(.30,.62,.98)],PM,True,up_)),'upperChest')
tri=np.array([(f[0],f[i],f[i+1]) for f in nF for i in range(1,len(f)-1)]);np.savez(H+'/work/posed.npz',V=ALLP,F=tri,cape=np.array([a for a,b in CAPE]),B=PB,BF=np.array([(f[0],f[i],f[i+1]) for f in BF for i in range(1,len(f)-1)]),**{'M_'+k:v for k,v in PM.items()})      # the braid is laid on this
COVER=dict(capsules=[dict(a=(JT[nm+'UpperArm']-unit(JT[nm+'LowerArm']-JT[nm+'UpperArm'])*.05).round(4).tolist(),b=(JT[nm+'UpperArm']+unit(JT[nm+'LowerArm']-JT[nm+'UpperArm'])*.30).round(4).tolist(),radius=.050) for nm in('left','right')]+[dict(a=JT[nm+'LowerArm'].round(4).tolist(),b=(JT[nm+'LowerArm']+(JT[nm+'Hand']-JT[nm+'LowerArm'])*.86).round(4).tolist(),radius=.045) for nm in('left','right')],
 boxes=[dict(min=[-.125,-.2,round(WZ+.006,4)],max=[.125,.2,round(float(Z(1.285)),4)]),dict(min=[-.2,-.2,.34],max=[.2,.2,1.0])])
SPRINGS=dict(cape=dict(maxAngleDeg=[1.5,3],limit=3,inward=.1,breeze=.012),skirt=dict(maxAngleDeg=[4,7]))
ST['TOTAL']=sum(ST.values());_s=open(H+'/finish.py').read();_a="exec(compile(open(H+'/occlude.py').read(),'occlude.py','exec'))";assert _a in _s
def even():
    """cloth right under a laid-on trim counts as covered and would pull a dark jagged patch into the sheet: keep it light there"""
    for k_ in('tunic','cape'):
        for a_,b_ in ([RNG[k_]] if np.ndim(RNG[k_][0])==0 else RNG[k_]):
            for i_ in range(a_,b_):C[i_]=(C[i_][0],max(C[i_][1],.88),C[i_][2])
exec(_s.replace(_a,_a+';even()'))
