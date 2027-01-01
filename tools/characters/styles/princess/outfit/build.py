"""Builds outfit.blend on the body: python build.py [body.blend] [out.blend]"""
import os
H=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(H+'/kit.py').read(),'kit.py','exec'))
exec(compile(open(H+'/skirt.py').read(),'skirt.py','exec'))
# ------------------------------------------------------------------ bodice and blouse
nb=40;pb=np.arange(nb)/nb*2*PI;ap=wrapabs(pb);rb=8;tv=np.linspace(0,1,rb);zt=P.bodtop(ap);zw=P.waistz(ap)-.007
ZZ=zt*(1-tv[:,None])+zw*tv[:,None];G=pol(pb[None],ZZ,bodr(pb[None],ZZ));MB=P.M['bodice']
def uvb(p,z):
    q=np.where(np.arange(len(p))<=nb//2,p,2*PI-p);return np.stack([MB[0]+2+np.broadcast_to(q,z.shape)/PI*(MB[2]-MB[0]-4),MB[1]+np.clip((P.ZBT-P.iZ(z))/(P.ZBT-P.ZBB),0,1)*(MB[3]-MB[1])],-1)
p1=np.append(pb,2*PI);add('bodice',G,uvb(p1,np.concatenate([ZZ,ZZ[:,:1]],1)),MAIN,None,bodyw(0),True)
zup=np.tile([0,0,1.],(nb,1));rad=pol(pb,0*pb,1.)-[0,CY,0]
band('bodytrim',pol(pb,zt,bodr(pb,zt))+rad*.0005,rad,zup,.0058,.0022,'goldband',wf=bodyw(0));band('bodytrim',pol(pb,zw+.001,bodr(pb,zw)),rad,zup,.0066,.0024,'goldband',wf=bodyw(0))
# blouse and the ruffled yoke follow the chest from above: angles phi around, e = elevation seen from the chest centre
p1=np.append(pb,2*PI);blouse(P.R['blouse'])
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
collar(P.R['collar'])
Cn=ring(max(.0362,nk(Z(1.3155)))+.0032,max(.0372,nk(Z(1.3155)))+.0042,Z(1.3155),.0115);nr=unit((Cn-[0,.012,0])*[1,1,0]);band('necktie',Cn,nr,np.tile([0,0,1.],(nc,1)),.0125,.0022,'ribbon',mat=MAIN,wf=bodyw(0),R_=P.M['ribbon'])
frill('neckfrill','neckfrill',lambda p:np.stack([.0388*np.sin(p),.0105-.0400*np.cos(p),Z(1.336)-.004*np.cos(p)],-1),np.array([0,0,1.]),lambda p:np.stack([np.sin(p),-np.cos(p),0*p],-1),lambda p:.0125-.002*np.cos(p),.0085,.0026,3,2,lambda v,t,p:{'neck':1.},2)
# ------------------------------------------------------------------ bows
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
