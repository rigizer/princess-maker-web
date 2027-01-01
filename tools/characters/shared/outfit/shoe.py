# ---------------------------------------------------------------- shoes (run once per foot by build.py, inside its sleeve loop)
# columns run from the sole outline to the throat curve, so the throat is one clean oval and the toe one rounded cap
fm=lambda f:min(sum(x for n,x in BW[i].items() if n in(nm+'Foot',nm+'Toes',nm+'LowerLeg')) for i in f)>.5
FB=BVHTree.FromPolygons(vec,[f for f in BF if fm(f) and BV[list(f)][:,2].max()<.17])
fv=np.array([v for v,w in zip(BV,BW) if sum(x for n,x in w.items() if n in(nm+'Foot',nm+'Toes'))>.5 and v[2]<.105]);y0,y1=fv[:,1].min()+.001,fv[:,1].max()+.0045;LN=y1-y0
wft=lambda v,i=0,j=0:(lambda t:{nm+'Foot':1-t,nm+'Toes':t} if 0<t<1 else {nm+('Toes' if t>=1 else 'Foot'):1.})(float(ss(JT[nm+'Toes'][1]+.02,JT[nm+'Toes'][1]-.02,v[1])))
lift=lambda y:np.interp(y,[y0,y0+.03,JT[nm+'Toes'][1],y1-.060,y1],[.0125,.0115,.0110,.0235,.0255])
us=np.linspace(.13,.95,15);sec=[]
for u in us:
    b_=fv[(np.abs(fv[:,1]-(y0+u*LN))<.012)&(fv[:,2]<.06)];sec.append((b_[:,0].min(),b_[:,0].max()))
sec=np.array(sec);xmid=sec.mean(1);hwid=(sec[:,1]-sec[:,0])/2;f1=np.polyfit(us,xmid,3);f2=np.polyfit(us,hwid,4)
xm=lambda u:np.polyval(f1,np.clip(u,.13,.95));hw0=lambda u:np.polyval(f2,np.clip(u,.13,.95))+.0070
def outline(u):                                                            # half width with a slim round toe and round heel
    return hw0(u)*np.sqrt(np.maximum(0,1-np.maximum(0,(.30-u)/.30)**2.7))*np.sqrt(np.maximum(0,1-np.maximum(0,(u-.84)/.16)**2.1))
NA=32;aa=np.arange(NA)/NA*2*PI;uo=.5-.5*np.cos(aa);sg_=np.sign(np.sin(aa))*(np.abs(np.sin(aa))>1e-9)
O_=np.stack([xm(uo)+sg_*outline(uo),y0+uo*LN,lift(y0+uo*LN)],-1)
ut=.345+(.985-.345)*(.5-.5*np.cos(aa));q_=(ut-.345)/.64;tw_=np.sqrt(np.maximum(0,1-np.abs(2*np.clip(q_,0,1)-1)**2.3))
T_=np.stack([xm(ut)+sg_*np.minimum(outline(ut)*.93,hw0(ut))*tw_,y0+ut*LN,0*ut],-1)
def outfoot(p,g):                                                          # keep a point at least g outside the stocking
    hl=(p[1]-y0)/LN>.66                                                     # round the heel push level, over the toes push up and out
    c=Vector((float(xm(.82)),y0+.80*LN,float(p[2]))) if hl else Vector((float(xm((p[1]-y0)/LN)),p[1],.030));d=Vector(p)-c
    if not hl:d.y=0
    l=d.length;d=d/max(l,1e-6);h=FB.ray_cast(c+d*.12,-d,.12)
    if h[0] is None:return p
    r=.12-h[3]+g;return np.array(c+d*r) if l<r else p
topz=np.interp(ut,[.345,.42,.52,.66,.80,.90,.985],[0,.0330,.0315,.0320,.0360,.0410,.0430])+lift(y0+ut*LN)
hc=FB.ray_cast(Vector((float(xm(.345)),y0+.345*LN,.2)),Vector((0,0,-1)))[0].z
wt=np.exp(-((ut-.345)/.085)**2);topz=topz*(1-wt)+(hc+.0022)*wt;T_[:,2]=np.maximum(topz,lift(y0+ut*LN)+.020)
T_=np.array([outfoot(p,.0016) for p in T_])
for _ in range(4):T_=.5*T_+.25*(np.roll(T_,1,0)+np.roll(T_,-1,0))
T_=np.array([outfoot(p,.0014+.0012*float(ss(.6,.8,(p[1]-y0)/LN))) for p in T_]);tt=np.array([0,.16,.34,.54,.76,1.]);G=[]
for t in tt:
    row=[]
    for k in range(NA):
        o,e_=O_[k],T_[k];out=unit((o-[xm(.5 if .25<uo[k]<.75 else uo[k]),y0+np.clip(uo[k],.22,.80)*LN,o[2]])*[1,1,0]);toe=float(ss(.36,.10,uo[k]))
        c1=o+out*(.0045+.004*toe)+[0,0,.0125+.024*toe];c2=e_*(.60)+o*.40+[0,0,.0045+.0190*toe] if toe>0 else e_*.8+o*.2+out*.001
        p_=(1-t)**3*o+3*(1-t)**2*t*c1+3*(1-t)*t*t*c2+t**3*e_;row.append(outfoot(p_,.0018+.0022*float(ss(.45,.2,uo[k]))+.0015*float(ss(.8,.95,uo[k]))) if 0<t<1 else p_)
    G.append(row)
G=np.array(G);roll=G[-1]*1.;roll[:,2]-=.005;cen=np.stack([xm(np.clip(ut,.4,.95)),y0+np.clip(ut,.45,.9)*LN,roll[:,2]],-1);roll=roll+unit((cen-roll)*[1,1,0])*.0008
nn=gnorm(G,True);ce=np.stack([xm(uo),y0+np.clip(uo,.2,.85)*LN,0*uo+.01],-1)[None];nn=nn if (nn*(G-ce)).sum()>0 else -nn
for _ in range(3):nn=unit(nn*.5+.25*(np.roll(nn,1,1)+np.roll(nn,-1,1)))
au=np.append(np.minimum(aa,2*PI-aa),0)/PI;uv=np.stack([reg(P.M['shoe'],au,1-t) for t in tt]);nc_=len(C);add('shoe',G,uv,MAIN,nn,wft,True);C[nc_:]=[(x[0],x[1],0) for x in C[nc_:]]
tp=np.stack([G[-1]+nn[-1]*.0012-[0,0,.0000],G[-1]+(G[-2]-G[-1])*(.0030/np.maximum(np.linalg.norm(G[-2]-G[-1],axis=1),.003))[:,None]+nn[-1]*.0012]);tp=np.concatenate([roll[None],tp]);add('shoetrim',tp,np.stack([reg(P.R['goldband'],np.linspace(0,1,NA+1),v) for v in(.95,.05,.9)]),TRIM,np.stack([unit(nn[-1]*.3+[0,0,1]),unit(nn[-1]+[0,0,.8]),nn[-1]]),wft,True,line=.5)
# thick ivory sole: a rounded welt all round, flat on the floor in front, rising under the arch
od=unit((O_-ce[0])*[1,1,0]);zb=np.interp(uo,[0,.06,.14,.50,.66,.72,1.],[.0035,.0010,.0004,.0004,.0125,.0165,.0185]);flat=lambda z:np.stack([0*z,0*z,z],-1);lo=O_*[1,1,0]+flat(zb)
so=np.stack([O_+od*.0010+[0,0,.0015],O_+od*.0036+[0,0,.0004],lo+od*.0036+[0,0,.0022],lo+od*.0012]);iv=np.array([1561.,1547.]);add('sole',so,np.broadcast_to(iv,(4,NA+1,2)),TRIM,np.stack([unit(od*.4+[0,0,1.]),od,od,unit(od*.4-[0,0,1.])]),wft,True,line=.8)
bo=so[3];half=NA//2;rawadd('sole',bo,[(k,k+1,NA-k-1,(NA-k)%NA) for k in range(1,half-1)]+[(0,1,NA-1),(half-1,half,half+1)],[[tuple(iv)]*4]*(half-2)+[[tuple(iv)]*3]*2,TRIM,wft,nrm=np.tile([0,0,-1.],(NA,1)),line=.3)
# small curved heel
hu=.79;nh_=14;ha_=np.arange(nh_)/nh_*2*PI;HR=[]
for zz,kx,ys_,ye in((None,1.06,.735,1.0),(.5,.98,.760,.994),(0.,1.02,.750,.998)):
    yc=(ys_+ye)/2;u_=yc+(ye-ys_)/2*np.cos(ha_);x_=xm(.9)+hw0(.88)*.80*kx*np.sign(np.sin(ha_))*np.abs(np.sin(ha_))**.8;yy=y0+u_*LN;zt_=np.interp(u_,[.66,.72,1.],[.0125,.0165,.0185])+.0006;HR.append(np.stack([x_,yy,zt_ if zz is None else zt_*zz+.0004],-1))
HR=np.array(HR);hn=gnorm(HR,True);hn=hn if (hn*(HR-HR.mean(1,keepdims=True))).sum()>0 else -hn;add('sole',HR,np.stack([reg(P.M['sole'],np.linspace(0,1,nh_+1),v) for v in(0,.5,1)]),MAIN,hn,wft,True)
# instep strap and its bow
ysu=.52;sp=np.linspace(-.02,1.02,11);Cs=[];Ns=[];zb_=float(lift(y0+ysu*LN))+.018
for q in sp:
    a_=q*PI;d=np.array([-math.cos(a_),0,math.sin(a_)*1.0]);d=unit(d);yy=y0+(ysu-.02*math.sin(a_))*LN;c=Vector((float(xm(ysu)),yy,zb_));h=FB.ray_cast(c+Vector(d)*.15,-Vector(d),.15);r_=(.15-h[3] if h[0] else .03)+.0030;Cs.append(np.array(c)+d*r_);Ns.append(unit(d+[0,-.35*max(0,math.sin(a_)),0]))
Cs,Ns=np.array(Cs),np.array(Ns);tg_=unit(np.gradient(Cs,axis=0));up_=unit(np.cross(tg_,Ns));up_=up_*np.sign(up_[5]@np.array([0,1.,.5]));band('strap',Cs,Ns,up_,.0125,.0020,'ribbon',mat=MAIN,wf=lambda v,i=0,j=0:{nm+'Foot':1.},wrap=False,R_=P.M['ribbon'])
if globals().get('SHOE_BOW',True):bow('shoebow',Cs[5]+Ns[5]*.0035+[0,-.002,0],fx,unit([0,.55,1]),unit([0,-1,.55]),.040,True,lambda v,i=0,j=0:{nm+'Foot':1.},nu=6,nv=4,spread=.34,tl=.62,nt=3,pal=ROSE)

fbox=lambda a,b,z:dict(min=[-.2,round(float(y0+a*LN),4),-.01],max=[.2,round(float(y0+b*LN),4),z]);FEET=[fbox(-.3,.33,.07),fbox(-.3,1.1,.038),fbox(.84,1.1,.060)]       # stocking hidden inside the shoe
