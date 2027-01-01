"""Outfit of the letter writer: fitted burgundy dress with a cream envelope cape sealed in wax, dark cincher, three-tier bell
skirt to mid-calf, ankle boots, small tilted hat with a quill, and a rose with a wax seal in the right hand."""
import os
H=os.path.dirname(os.path.abspath(__file__));exec(compile(open(H+'/kit.py').read(),'kit.py','exec'))
COLOURS=dict(gown_main='#a8405c',gown_trim='#FFFFFF',metal='#E2B25A');FLAT_METAL='#E2B25A';CHAIN_Z=(.955,.66,.28);NCH=8
bw0=bodyw(0);fx,fz=np.array([1.,0,0]),np.array([0,0,1.]);M_=P.M;R_=P.R;back=lambda p:.5-.5*np.cos(p)
def recolour(n0,mat):                                                      # kit functions write trim; these faces belong to the dress colour
    for i in range(n0,len(MT)):MT[i]=mat
# ------------------------------------------------------------------ skirt
WZ=float(Z(1.014));cinch=lambda p,z:(.0035+.0105*np.sin(p)**2)*np.exp(-((z-WZ-.012)/.055)**2)
def skirtw():
    cz=[float(Z(z)) for z in CHAIN_Z];t0,t1=float(Z(1.012)),float(Z(.905));m0,m1=cz[1]+.10,cz[1]-.10
    def f(p,i=0,j=0):
        z=p[2];ph=math.atan2(p[0],-(p[1]-CY))%(2*PI);u=ph/(2*PI)*NCH;a0=int(u)%NCH;g=u-int(u);g=g*g*(3-2*g);top=float(ss(t0,t1,z));low=float(ss(m0,m1,z));o={}
        if top<1:
            for n,x in bw0(p).items():o[n]=o.get(n,0)+x*(1-top)
        for c,x in((a0,1-g),((a0+1)%NCH,g)):o[f'skirt_{c}_1']=o.get(f'skirt_{c}_1',0)+top*x*(1-low);o[f'skirt_{c}_2']=o.get(f'skirt_{c}_2',0)+top*x*low
        return norm(o)
    return f
SW=skirtw()
def prof(p,z):
    """tall bell: rounds out under the waist, falls long and nearly straight, opens a little again at the hem"""
    p=np.asarray(p,float);zb=P.waistz(P.wa(p));d=np.maximum(zb-z,0);r0=torso(p,np.minimum(z,zb)*0+WZ-.004)-cinch(p,WZ-.004)*np.exp(-(d/.05)**2)
    sway=(.005*np.sin(2*p+.9)+.004*np.sin(3*p-1.7))*ss(.15,.50,d)
    return r0+.003+(.108*(1-np.exp(-(d+.30*d*d/.1)/.150))+.115*d+.020*ss(.52,.78,d))*(1-.10*np.cos(p)**2)+sway
TR={}
def cols(key,per,extra=()):
    p=P.G[key].cols(per);p=p[np.all(np.abs(p[:,None]-np.array(extra)[None])>.022,1)] if len(extra) else p;return np.sort(np.concatenate([p,np.array(extra)])) if len(extra) else p
def sheetgrid(name,key,p,tt,at,wf,mat,box,mix=.55,line=.3,uv=None,hem=1.):
    """closed gathered sheet p x tt; at(p,t,flat) -> points"""
    Gg=np.array([at(p,t,False) for t in tt]);B_=np.array([at(p,t,True) for t in tt]);nn=unit(gnorm(Gg,True)*mix+gnorm(B_,True)*(1-mix));rad=Gg-Gg.mean(1,keepdims=True);nn=nn if (nn*rad).sum()>0 else -nn
    u=np.append(P.uf(p,P.KU.get(key,0.)),1.);UVg=np.stack([reg(box,u,t) for t in tt]) if uv is None else uv
    ln=np.full(Gg.shape[:2],line);ln[-1]=hem;add(name,Gg,UVg,mat,nn,wf,True,line=ln)
def tier(name,key,z0,z1,per,rows,off,amp,lip,mat,box,below=None,extra=(),pw=.9):
    def rad(p,z,flat=False):
        t=np.clip((z0(p)-z)/(z0(p)-z1(p)),0,1);rel=.72 if flat else P.G[key](np.mod(p+PI,2*PI)-PI,t)[0];r=prof(p,z)+off+amp*ss(-.1,.75,t)*(rel-.72)+lip*t**3
        return np.maximum(r,np.max([TR[below](p+q,z) for q in(-.07,-.035,0,.035,.07)],0)+.006) if below else r
    TR[name]=rad
    def at(p,t,flat):z=z0(p)*(1-t)+z1(p)*t;return pol(p,z,rad(p,z,flat))
    sheetgrid(name,key,cols(key,per,extra),np.linspace(0,1,rows)**pw,at,SW,mat,box)
def hemlace(name,tr,z1,key,box,L,per=4,tiles=2,flare=.010,inn=-.0035,scal=.35):
    """lace under a hem: follows its folds a little inside, every gather ends in a small scallop"""
    g=P.G[key];one=g.cols(per);p=np.concatenate([-PI+(one+PI+2*PI*k)/tiles for k in range(tiles)]);u=np.concatenate([(k+(one+PI)/(2*PI)) for k in range(tiles)]+[[tiles]])
    q=np.mod((p+PI)*tiles,2*PI)-PI;rel,dip=g(q,1.);o=[]
    for t in(-.07,.45,1.):
        z=z1(p)-L*t*(1-(scal*np.clip(dip*1.4,0,1) if t==1 else 0));r=tr(p,np.maximum(z,z1(p)))+inn+(flare*max(t,0)+.006*max(t,0)*(rel-.75));o.append(pol(p,z,r))
    Gg=np.array(o);nn=gnorm(Gg,True);rad=Gg-[0,CY,0];nn=nn if (nn*rad).sum()>0 else -nn;nn=unit(nn*.5+unit(rad*[1,1,0])*.5)
    n0=len(F);uvs=np.stack([reg(box,u/tiles,v) for v in(.05,.45,1.)]);uvs[...,0]=box[0]+(u[None]%1)*(box[2]-box[0]);add(name,Gg,uvs,TRIM,nn,SW,True,line=.4)
    for i in range(n0,len(F)):                                             # a quad never runs back across the picture
        x=[a[0] for a in UV[i]]
        if max(x)-min(x)>(box[2]-box[0])*.5:UV[i]=[(a+(box[2]-box[0]) if a<(box[0]+box[2])/2 else a,b) for a,b in UV[i]]
tier('tier3','tier3',lambda p:0*p+Z(.500),P.hem3,4,5,-.020,.034,.018,MAIN,M_['tier3'])
hemlace('hemlace',TR['tier3'],P.hem3,'lace',R_['lace'],.032)
tier('tier2','tier2',lambda p:0*p+Z(.690),P.hem2,4,6,-.008,.034,.014,TRIM,R_['tier2'],below='tier3')
hemlace('hemlace',TR['tier2'],P.hem2,'lace',R_['lace'],.026)
pts=P.PTS
tier('tier1','tier1',lambda p:P.waistz(P.wa(p))-.004,P.hem1,4,9,.006,.032,.012,MAIN,M_['tier1'],below='tier2',extra=pts)
hemlace('hemlace',TR['tier1'],P.hem1,'laces',R_['laces'],.020,tiles=5,flare=.004,inn=-.0030)
def border():
    """dark band with gold cords along the envelope points"""
    p=cols('tier1',4,pts);w=.030;f=TR['tier1'];z1=P.hem1(p);rows=[]
    for z,o in((z1+w,-.0008),(z1+w-.0006,.0018),(z1+w*.5,.0026),(z1+.0004,.0020),(z1-.0016,-.0004)):rows.append(pol(p,z,f(p,np.maximum(z,z1))+o))
    Gg=np.array(rows);n=gnorm(np.array([pol(p,z1+w*(1-t),f(p,z1+w*(1-t))) for t in(0,.5,1)]),True);n=n if (n*(Gg[:3]-[0,CY,0])).sum()>0 else -n;n=np.stack([n[0],n[0],n[1],n[2],n[2]])
    k=(np.append(p,PI)+PI)/(2*PI)*P.NP*2;u=k/5;b=R_['border'];n0=len(F);uvs=np.stack([np.stack([b[0]+u*2048,0*u+b[1]+2+v*(b[3]-b[1]-4)],-1) for v in(0,.03,.5,.97,1)]);add('border',Gg,uvs,TRIM,n,SW,True,line=.7)
    for i in range(n0,len(F)):
        s=math.floor((min(a[0] for a in UV[i])+1)/2048)*2048;UV[i]=[(a-s,c) for a,c in UV[i]]
border()
# ------------------------------------------------------------------ bodice, cincher
nb=40;pb=np.arange(nb)/nb*2*PI;ap=P.wa(pb);p1=np.append(pb,2*PI)
def taut(p,z):r=np.array([torso(p+o,z) for o in(-.16,-.08,0,.08,.16)]);return np.maximum(r[2],r.mean(0))
def bodr0(p,z):d=np.maximum(P.waistz(P.wa(p))+.014-z,0);return taut(p,z)+.0085+8.*d*d+.17*d
def bodr(p,z):return bodr0(p,z)-cinch(p,z)
def wrapgrid(name,zt,zb,rows,off,mat,box,uvf,line=1.,wf=bw0):
    tv=np.linspace(0,1,rows)[:,None];ZZ=zt*(1-tv)+zb*tv;G_=pol(pb[None],ZZ,bodr(pb[None],ZZ)+off);ZC=np.concatenate([ZZ,ZZ[:,:1]],1);add(name,G_,uvf(p1,ZC,tv),mat,None,wf,True,line=line);return G_
MB=M_['bodice'];half=lambda p:np.where(np.arange(len(p))<=nb//2,p,2*PI-p)/PI
wrapgrid('bodice',P.bodtop(pb),P.waistz(ap)-.004,7,0,MAIN,MB,lambda p,z,t:np.stack([MB[0]+2+np.broadcast_to(half(p),z.shape)*(MB[2]-MB[0]-4),MB[1]+np.clip((P.ZBT-P.iZ(z))/(P.ZBT-P.ZBB),0,1)*(MB[3]-MB[1])],-1),line=.25)
ct,cb_=P.corset(pb);wrapgrid('corset',ct,cb_,7,.0048,TRIM,R_['corset'],lambda p,z,t:np.stack([reg(R_['corset'],half(p),x) for x in t[:,0]]))
zup=np.tile([0,0,1.],(nb,1));rad=pol(pb,0*pb,1.)-[0,CY,0]
for z in(ct,cb_+.001):band('corsettrim',pol(pb,z,bodr(pb,z)+.0030)+rad*.0004,rad,zup,.0062,.0024,'goldband',wf=bw0)
# ------------------------------------------------------------------ cape: an envelope flap of cream cloth
def smoothsh(p,e,o):return np.mean([sh(p+q,e,o) for q in(-.06,0,.06)],0)
def cape():
    tips=[0.,PI];p=cols('cape',5,tips);tt=np.array([0,.14,.32,.52,.72,.88,1.]);rs=float(np.max(_ring(Z(1.299))))+.0050;e1=P.capehem
    def at(p,t,flat):
        rel=.8 if flat else P.G['cape'](np.mod(p+PI,2*PI)-PI,t)[0];e=1.06*(1-t)+e1(p)*t;side=np.sin(p)**2;g=smoothsh(p,e,.0085+.0085*t+.006*side*t+.0050*t*(rel-.8))
        return g+(np.stack([rs*np.sin(p),.012-(rs+.001)*np.cos(p),0*p+Z(1.3010)],-1)-smoothsh(p,1.06+0*p,.0085))*((1-t)**2.4)[...,None] if np.ndim(t) else g+(np.stack([rs*np.sin(p),.012-(rs+.001)*np.cos(p),0*p+Z(1.3010)],-1)-smoothsh(p,1.06+0*p,.0085))*(1-t)**2.4
    wf=bodyw(.45);sheetgrid('cape','cape',p,tt,at,wf,TRIM,R_['cape'],mix=.5,line=.4)
    E0,E1=at(p,1.,False),at(p,.94,False);dn=unit(E0-E1);n=gnorm(np.stack([at(p,t,True) for t in(.8,.9,1.)]),True)[1];n=n if (n*(E0-CC)).sum()>0 else -n;q=np.append(p,PI)
    w=.0066;u=np.linspace(0,1,len(p)+1);add('capetrim',np.stack([E0-dn*w-n*.0004,E0-dn*w*.8+n*.0022,E0-dn*w*.15+n*.0022,E0+dn*.0008-n*.0006]),np.stack([reg(R_['goldband'],u,v) for v in(.02,.15,.85,.98)]),TRIM,np.stack([unit(n-dn*.4),n,n,unit(n+dn*.4)]),wf,True,line=.6)
    one=P.G['laces'].cols(4);T_=4;s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([E0,E0[:1]]),axis=0),axis=1))]);s/=s[-1];uu=np.concatenate([(k+(one+PI)/(2*PI))/T_ for k in range(T_)]);it=lambda A:np.stack([np.interp(uu,s,np.append(A[:,i],A[0,i])) for i in range(3)],-1)
    e,d,nn=it(E0),unit(it(dn)),unit(it(n));rel,dip=P.G['laces'](np.mod(uu*T_,1)*2*PI-PI,1.);L=.0185*(1-.35*np.clip(dip*1.4,0,1))
    Gg=np.stack([e-d*.006-nn*.0026,e+d*(L*.5)[:,None]-nn*.0012+nn*(.002*(rel-.75))[:,None],e+d*L[:,None]+nn*(.002+.005*(rel-.75))[:,None]]);b=R_['laces'];n0=len(F);ul=np.append(uu*T_,T_)
    add('capelace',Gg,np.stack([np.stack([b[0]+(ul%1)*2048,0*ul+b[1]+1+v*(b[3]-b[1]-2)],-1) for v in(0,.5,1)]),TRIM,np.stack([nn]*3),wf,True,line=.4)
    for i in range(n0,len(F)):
        x=[a[0] for a in UV[i]]
        if max(x)-min(x)>1024:UV[i]=[(a+2048 if a<1024 else a,c) for a,c in UV[i]]
    i=int(np.argmin(np.abs(p)));return E0[i],n[i],dn[i]
def disc(name,c,X,Y,Zo,r,th,wf,wob=.07,seed=1,ng=16):
    """drop of sealing wax: irregular rim, sunk middle that carries the stamped picture"""
    g=np.random.default_rng(seed);ph=g.uniform(0,6,3);a=np.arange(ng)/ng*2*PI;k=1+wob*(np.sin(2*a+ph[0])+.8*np.sin(3*a+ph[1])+.5*np.sin(5*a+ph[2]));b=R_['seal'];bc=np.array([(b[0]+b[2])/2,(b[1]+b[3])/2]);S=(b[2]-b[0])*.47
    d=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y;rows=[c+d*(r*k*f)[:,None]+Zo*h for f,h in((1.,-.0006),(1.02,th*.55),(.90,th),(.74,th*.98),(.68,th*.62))]+[np.tile(c+Zo*th*.66,(ng,1))]
    N_=[unit(d),unit(d+Zo*.5),unit(d*.5+Zo),unit(Zo-d*.5),unit(Zo-d*.25),np.tile(Zo,(ng,1))];a1=np.append(a,2*PI);uv=np.stack([bc+np.stack([np.cos(a1),-np.sin(a1)],-1)*S*f for f in(1.,.985,.86,.74,.66,0)]);add(name,np.array(rows),uv,TRIM,np.array(N_),wf,True,line=.8)
tip,tn,td=cape();tn=unit(tn*[0,1,1]);ty=unit(np.cross(tn,fx));ty=ty if ty[2]>0 else -ty
def rbow(name,c,X,Y,Zo,s,wf,pal=None,**k):bow(name,c,X,Y,Zo,s,True,wf,pal=pal or P.R,**k)
rbow('sealbow',tip-td*.016+tn*.0040,fx,ty,tn,.046,bw0,nu=6,nv=4,knot=False,spread=.42,tl=1.25,nt=4)
disc('seal',tip-td*.016+tn*.0120,fx,ty,tn,.0185,.0060,bw0)
# ------------------------------------------------------------------ high collar
_e=np.array([.02,.25,.5,.8,1.1]);_P,_E=np.meshgrid(pb,_e);_G=sh(_P,_E,.0042);_n=gnorm(_G,True);_n=_n if (_n*(_G-CC)).sum()>0 else -_n       # the dress goes on under the cape
add('yoke',_G,np.stack([reg((MB[0]+290,MB[1]+14,MB[0]+310,MB[1]+24),p1/(2*PI),v) for v in(1,.8,.5,.2,0)]),MAIN,_n,bw0,True,line=.2)
nc=28;pc=np.arange(nc)/nc*2*PI;ring=lambda r,d,z,y:np.stack([r*np.sin(pc),y-d*np.cos(pc),z-.005*np.cos(pc)+0*pc],-1);nk=lambda z:float(np.max(_ring(z)))
cz=[(1.3450,.0100,.0385),(1.3385,.0104,.0368),(1.325,.0110,max(.0355,nk(Z(1.327))-.001)),(1.311,.0118,max(.0368,nk(Z(1.3115)))),(1.2975,.012,nk(Z(1.299))+.0030)];G_=np.array([ring(r+.004,r+.0052,Z(z),y) for z,y,r in cz]);p1c=np.linspace(0,1,nc+1)
add('collar',G_,np.stack([reg(R_['collar'],p1c,v) for v in(0,.15,.42,.7,1)]),TRIM,None,bw0,True);nr=unit((G_[0]-[0,.010,0])*[1,1,0])
band('collarrim',G_[0]-[0,0,.001],nr,np.tile([0,0,1.],(nc,1)),.0050,.0020,'goldband',wf=bw0);band('collarrim',G_[3]-[0,0,.002],nr,np.tile([0,0,1.],(nc,1)),.0052,.0024,'goldband',wf=bw0)
def frillat(name,key,box,C0,ax,nr_,L,fl,amp,per,ts,wf,tiles=1,line=.4,inner=None):
    one=P.G[key].cols(per);p=np.concatenate([-PI+(one+PI+2*PI*k)/tiles for k in range(tiles)]);q=np.mod((p+PI)*tiles,2*PI)-PI;rel,dip=P.G[key](q,1.);u=np.append((p+PI)/(2*PI)*tiles,tiles);ln=L(p) if callable(L) else L+0*p;ln=ln*(1-.28*np.clip(dip*1.4,0,1));c,n=C0(p),nr_(p)
    Gg=np.array([c+ax*(ln*t)[:,None]+n*((fl*t**1.25)+amp*2*t*(rel-.75))[:,None] for t in ts]);nn=gnorm(Gg,True);rad_=Gg-Gg.mean(1,keepdims=True);nn=nn if (nn*rad_).sum()>0 else -nn;nn=unit(nn*.6+n[None]*.4)
    n0=len(F);w_=box[2]-box[0];add(name,Gg,np.stack([np.stack([box[0]+1+(u%1)*(w_-2),0*u+box[1]+1+t*(box[3]-box[1]-2)],-1) for t in ts]),TRIM,nn,wf,True,line=line)
    for i in range(n0,len(F)):
        x=[a[0] for a in UV[i]]
        if max(x)-min(x)>w_*.5:UV[i]=[(a+w_ if a<box[0]+w_*.5 else a,b) for a,b in UV[i]]
    for i in range(n0,len(F)):UV[i]=[(min(a,box[2]-1) if box[2]<2000 else a,b) for a,b in UV[i]]
frillat('neckfrill','neckfrill',R_['neckfrill'],lambda p:np.stack([.0405*np.sin(p),.0102-.0417*np.cos(p),Z(1.343)-.005*np.cos(p)],-1),fz,lambda p:np.stack([np.sin(p),-np.cos(p),0*p],-1),lambda p:.0125-.0035*np.cos(p),.0070,.0026,3,(0,.5,1.),bw0)
cy_=G_[3][0]+np.array([0,-.0065,-.001]);rbow('neckbow',cy_,fx,unit([0,-.25,1]),unit([0,-1,-.1]),.040,bw0,pal=None,nu=6,nv=4,spread=.30,tl=.95,nt=4)
# ------------------------------------------------------------------ small domes: gold buttons
def dome(c,Zo,r,wf,h=.55,ng=7,name='buttons'):
    Zo=unit(Zo);X=unit(np.cross(Zo,[.3,.2,1.]));Y=np.cross(Zo,X);a=np.arange(ng)/ng*2*PI;d=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y;vs=np.concatenate([[c+Zo*r*h],c+d*r*.62+Zo*r*h*.72,c+d*r-Zo*r*.1]);fs=[];nn=np.concatenate([[Zo],unit(d*.6+Zo),unit(d+Zo*.1)])
    for i in range(ng):j=(i+1)%ng;fs+=[(0,1+i,1+j),(1+i,1+ng+i,1+ng+j,1+j)]
    fs=[f if np.cross(vs[f[1]]-vs[f[0]],vs[f[2]]-vs[f[0]])@nn[f[1]]>0 else f[::-1] for f in fs];rawadd(name,vs,fs,[[(4,4)]*len(f) for f in fs],METAL,wf,nrm=nn,line=.5)
def front(z,o):z=float(z);return np.array([0,CY-float(bodr(np.array([0.]),np.array([z]))[0])-o,z])
for k in range(4):
    z=Z(1.066-.022*k)
    for s in(1,-1):
        q=.16-.012*k;r=float(bodr(np.array([q]),np.array([z]))[0])+.0042;dome(np.array([s*r*math.sin(q),CY-r*math.cos(q),z]),[s*math.sin(q),-math.cos(q),.05],.0043,bw0)
# back bow: dark ribbon, its tails lie on the skirt
zc=float(Z(.985));rb_=float(bodr(np.array([PI]),np.array([zc]))[0]);cb=np.array([0,CY+rb_+.014,zc-.002])
def tailw(v,i=0,j=0):return SW(np.array([v[0],max(v[1],CY+.05),v[2]]))
def drape(G):
    for i in range(len(G)):
        for j in range(G.shape[1]):
            v=G[i,j];p=math.atan2(v[0],-(v[1]-CY));z=min(v[2],float(Z(.99)));r=max(float(TR['tier1'](np.array([p+q]),np.array([z]))[0]) for q in(-.06,0,.06))+.007+.004*(j==1);q=v[0]/max(r,abs(v[0])+1e-4);v[1]=max(CY+r*math.sqrt(max(0,1-q*q)),CY+rb_+.014)
    return G
bow('backbow',cb,-fx,unit([0,.16,1]),unit([0,1,-.10]),.078,True,bw0,nu=7,nv=5,tw=tailw,spread=.42,tl=3.3,nt=8,droop=.42,drape=drape,pal=P.R)
dome(cb+np.array([0,.020,0]),[0,1,0],.0105,bw0,ng=10)
# ------------------------------------------------------------------ sleeves, cuffs, boots
BOOT=open(H+'/boot.py').read();ABV=BVHTree.FromPolygons(vec,[f for f in BF if min(aw[list(f)])>.5]);CAPS=[]
for s,nm in((1,'left'),(-1,'right')):
    J0,J1,J2=[JT[nm+x] for x in('UpperArm','LowerArm','Hand')];ax=unit(J1-J0);L1=np.linalg.norm(J1-J0);ax2=unit(J2-J1);L2=np.linalg.norm(J2-J1);ou=unit(np.array([s*1.,0,0])-ax*(ax[0]*s));fw=unit(np.cross(ax,ou));fw=-fw if fw[1]>0 else fw
    def armr(c,axx,d):
        d=unit(d-axx*(d@axx));h=ABV.ray_cast(Vector(c+d*.12),Vector(-d),.12);return .12-h[3] if h[0] else .03
    ns=16;th=np.arange(ns)/ns*2*PI;dirs=np.outer(np.cos(th),ou)+np.outer(np.sin(th),fw);end=L1+L2-.034;sv=np.array([-.020,-.004,.016,.040,.070,.110,.155,.200,.235,L1-.045,L1-.020,L1,L1+.020,L1+.045,L1+.080,L1+.130,end])
    def centre(x):
        k=float(ss(L1-.03,L1+.03,x));return (J0+ax*x)*(1-k)+(J1+ax2*(x-L1))*k,unit(ax*(1-k)+ax2*k)
    G_=[];ref=np.array([[armr(*(lambda c,a:(c,a))(*centre(min(max(x,.045),end-.01))),d) for d in dirs] for x in sv]);ref=(ref+np.roll(ref,1,1)+np.roll(ref,-1,1))/3
    for i,x in enumerate(sv):
        c,a=centre(x);r=ref[i]+.0052;cap_=np.exp(-((x-.022)/.030)**2);r=r+.0080*cap_*(.35+.65*np.clip(np.cos(th)*.8+.35,0,1));r=r*(1-.16*np.clip(-np.cos(th),0,1)*ss(.03,-.02,x));r=r+.0016*np.sin(3*th+x*60)*np.exp(-((x-L1)/.05)**2)
        G_.append(c+np.outer(0*th+1,0*a)+dirs*r[:,None]+ax[None]*(.012*np.clip(-np.cos(th),0,1)*ss(.03,-.02,x))[:,None])
    G_=np.array(G_);nn=gnorm(G_,True);ctr=G_.mean(1,keepdims=True);nn=nn if (nn*(G_-ctr)).sum()>0 else -nn
    def sw(v,i=0,j=0,sv=sv):
        x=sv[i] if i<len(sv) else 9;u=float(ss(-.045,.045,x));l=float(ss(L1-.075,L1+.075,x));return norm({nm+'Shoulder':(1-u)*.7,'upperChest':(1-u)*.3,nm+'UpperArm':u*(1-l),nm+'LowerArm':u*l})
    v_=(sv-sv[0])/(sv[-1]-sv[0]);add('sleeve',G_,np.stack([reg(M_['sleeve'],np.append(th/(2*PI),1.),v) for v in v_]),MAIN,unit(nn*.75+unit(G_-ctr)*.25),sw,True)
    lw={nm+'LowerArm':1.};cw=J1+ax2*(L2-.040);ou2=unit(ou-ax2*(ou@ax2));f2=unit(np.cross(ax2,ou2));f2=f2 if f2@fw>0 else -f2;n2=lambda p:np.outer(np.cos(p),ou2)+np.outer(np.sin(p),f2);rw=max(armr(cw,ax2,d) for d in n2(np.arange(12)/12*2*PI))+.0062
    t18=np.arange(18)/18*2*PI
    low=lambda p:.5+.5*np.cos(p-PI)                                        # 1 on the side that looks to the body
    frillat('cuff','laces',R_['lace'],lambda p:cw+n2(p)*(rw-.002),ax2,n2,lambda p:.060-.018*low(p),.0300,.0046,4,(0,.28,.62,1.),lw)
    frillat('cuff','laces',R_['laces'],lambda p:cw-ax2*.004+n2(p)*(rw+.0008),ax2,n2,lambda p:.034-.008*low(p),.0270,.0040,4,(0,.45,1.),lw)
    band('cuffband',cw-ax2*.008+n2(t18)*rw,n2(t18),np.tile(-ax2,(18,1)),.0150,.0028,'sleeveband',wf=lw)
    for k in range(4):
        x=L1+L2-.070-.021*k;c,a=centre(x);d=unit(ou2*.90-f2*.44);r=armr(c,a,d)+.0052;dome(c+d*(r+.0006),d,.0042,lw)
    SLV=(.10,.05);ka=1.;CAPS+=[dict(a=(J0-ax*.05).tolist(),b=(J0+ax*(L1+.01)).tolist(),radius=.046),dict(a=(J1-ax2*.01).tolist(),b=(J1+ax2*(L2-.030)).tolist(),radius=.040)]
    exec(compile(BOOT,'boot.py','exec'))
COVER=dict(capsules=CAPS,boxes=[dict(min=[-.13,-.2,float(WZ)-.05],max=[.13,.2,float(Z(1.296))]),*FEET])
exec(compile(open(H+'/hat.py').read(),'hat.py','exec'));exec(compile(open(H+'/rose.py').read(),'rose.py','exec'))
SKR={z:[round(max(float(TR['tier1' if z>.60 else 'tier2'](np.array([q]),np.array([z]))[0]) for q in np.radians(np.arange(a_-12,a_+13,3))),3) for a_ in(40,60,80,95)] for z in map(float,Z(np.array([.95,.90,.85,.80,.75,.70,.65,.60])))};print('SKIRTW',SKR)
EXTRA_JSON=dict(hem=.235);SKIRT_R=lambda p,z:prof(np.array([p]),np.array([z]))[0];CHAIN_Z=[float(Z(z)) for z in CHAIN_Z];ST['TOTAL']=sum(ST.values());exec(compile(open(H+'/finish.py').read(),'finish.py','exec'))
