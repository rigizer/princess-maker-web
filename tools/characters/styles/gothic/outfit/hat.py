# ------------------------------------------------------------------ small tilted hat with a rose and a quill (weight on the head bone)
HP=json.load(open(H+'/../hair/params.json'));HT=HP['hat'];_v=HP['volume'];HC=np.array([0,_v['cy'],_v['cz']]);hw={'head':1.}
def henv(d):
    d=unit(d);r=np.stack([_v['rx']+0*d[...,0],np.where(d[...,1]<0,_v['ryf'],_v['ryb']),np.where(d[...,2]>0,_v['rzt'],_v['rzl'])],-1);q=d*((np.abs(d)**_v['n']).sum(-1)**(-1/_v['n']))[...,None]*r;return HC+q,unit(np.sign(q)*np.abs(q/r)**(_v['n']-1)/r)
_a,_p=math.radians(HT['th']),math.radians(HT['ph']);hc,hn=henv(np.array([math.sin(_a)*math.sin(_p),-math.cos(_a)*math.sin(_p),math.cos(_p)]));HZ=unit(hn+np.array(HT['tilt']));HX=unit(np.cross([0,1.,0],HZ));HY=np.cross(HZ,HX)
hc=hc+hn*HT['lift'];S_=HT['size'];nh=24;ta=np.arange(nh)/nh*2*PI;hd=lambda a:np.cos(a)[:,None]*HX+np.sin(a)[:,None]*HY;t1_=np.append(ta,2*PI)/(2*PI)
def hring(r,z,wave=0.):return hc+hd(ta)*(r*S_)+HZ*(np.asarray(z+wave*np.cos(2*ta))[:,None]*S_)
# brim: dips a little in front and behind, rolls up at the sides
br=[(.032,.000,0),(.044,-.0060,.0012),(.056,-.0105,.0050),(.0600,-.0095,.0068),(.0575,-.0125,.0050),(.044,-.0092,.0012),(.030,-.004,0)]
G_=np.array([hring(r,z,w) for r,z,w in br]);nb_=[HZ,HZ,HZ,None,-HZ,-HZ,-HZ];add('hat',G_,np.stack([reg(R_['brim'],t1_,v) for v in(0,.3,.8,1,.9,.5,.1)]),TRIM,np.stack([hd(ta) if n is None else np.tile(n,(nh,1))*.8+hd(ta)*(.2 if i<3 else .1) for i,n in enumerate(nb_)]),hw,True,line=.9)
cr_=[(.0325,-.002),(.0322,.012),(.0330,.028),(.0352,.043),(.0345,.0462),(.0300,.0470),(0,.0455)];G_=np.array([hring(r,z) for r,z in cr_]);add('hat',G_,np.stack([reg(R_['hat'],t1_,1-v) for v in(0,.25,.55,.80,.86,.92,1)]),TRIM,np.stack([hd(ta),hd(ta),hd(ta),unit(hd(ta)+HZ*.15),unit(hd(ta)+HZ),np.tile(HZ,(nh,1)),np.tile(HZ,(nh,1))]),hw,True)
band('hatband',hring(.0330,.0075),hd(ta),np.tile(HZ,(nh,1)),.0135*S_,.0016,'hatband',wf=hw);band('hattrim',hring(.0334,.0150),hd(ta),np.tile(HZ,(nh,1)),.0028*S_,.0020,'goldband',wf=hw)
def rose(name,c,Zo,r,wf,petals=((3,.30,.05,.0),(4,.62,.30,.25),(5,.95,.62,.60)),seed=3,res=(5,4),X0=None):
    """petals wound in three turns round the axis Zo; each opens more than the one inside it"""
    g=np.random.default_rng(seed);Zo=unit(Zo);X=unit(np.cross(Zo,[.31,.22,.93] if X0 is None else X0));Y=np.cross(Zo,X);b=R_['rose'];nu,nv=res
    for k,(n,R1,op,low) in enumerate(petals):
        for i in range(n):
            a0=(i+.37*k)/n*2*PI+g.uniform(-.12,.12);wd=2*PI/n*(.80 if k else .95);hh=r*(1.02-.34*low)*g.uniform(.95,1.05);Gg=np.zeros((nv,nu,3))
            for a_,v in enumerate(np.linspace(0,1,nv)):
                for b2,u in enumerate(np.linspace(-1,1,nu)):
                    sp=(.42+.58*math.sin(min(1,v*1.25)*PI/2))*(1-.16*max(0,v-.7)/.3);an=a0+u*wd*sp;rr=r*(.10+(R1-.10)*math.sin(v*PI/2)**.8+op*.34*max(0,v-.45)**1.3*2+.03*(1-abs(u))*k);z=hh*(v**.85)*(1-.10*u*u*v)-r*op*.55*max(0,v-.55)**1.4*2-r*.18*low;Gg[a_,b2]=c+(X*math.cos(an)+Y*math.sin(an))*rr+Zo*z
            nn=gnorm(Gg);mid=Gg.mean((0,1))-c;mid=mid-Zo*(mid@Zo);nn=nn if (nn.mean((0,1))@mid)>0 else -nn;uv=np.stack([reg((b[0]+(k*94 if b[2]-b[0]>200 else 0),b[1],b[0]+(k+1)*92,b[3]),np.linspace(0,1,nu),1-v) for v in np.linspace(0,1,nv)]);add(name,Gg,uv,TRIM,unit(nn*.75+Zo*.35),wf,line=.55)
def leaf(name,c,D_,Up,L,w,wf):
    D_=unit(D_);S2=unit(np.cross(D_,Up));U2=np.cross(S2,D_);Gg=np.array([[c+D_*(L*t)+S2*(u*w*math.sin(PI*min(1,t*.93+.05))**.8)+U2*(.10*L*math.sin(PI*t)-.22*w*(1-abs(u))-.16*L*t*t) for u in(-1,0,1)] for t in(0,.3,.62,1.)]);nn=gnorm(Gg);nn=nn if (nn@Up).sum()>0 else -nn;add(name,Gg,np.stack([reg(R_['leaf'],np.array([0,.5,1.]),1-t) for t in(0,.3,.62,1.)]),TRIM,nn,wf,line=.5)
def hp(a,r,z):return hc+(HX*math.cos(a)+HY*math.sin(a))*r*S_+HZ*z*S_
fa=math.radians(HT['rose'])
for da,rr,zz,q in((0,.046,.006,.0150),(.52,.048,.004,.0115)):
    c=hp(fa+da,rr,zz);o=unit(c-hp(fa+da,0,zz));rose('hatrose',c-o*.006,unit(o*.9+HZ*.75),q,hw,petals=((3,.34,.05,0),(5,.85,.5,.5)) ,seed=4+int(da*9),res=(4,4))
for da,l in((-.42,.026),(.98,.024)):c=hp(fa+da,.040,.004);o=unit(c-hp(fa+da,0,.004));leaf('hatrose',c,unit(o*.7+np.cross(HZ,o)*(1 if da>0 else -1)+HZ*.25),HZ,l,.0085,hw)
def quill():
    """long soft feather: rises from the band, sweeps back and out, the tip falls over"""
    a=math.radians(HT['quill']);p0=hp(a,.033,.006);o=unit(p0-hp(a,0,.006));L=HT['quill_len'];k=np.array(HT['quill_dir'],float);d0=unit(HZ*.9+o*.5+k*.3);d1=unit(k);p=[p0];n=13
    for i in range(n-1):t=i/(n-2);d=unit(d0*(1-t)**1.3+d1*(t**.9)*1.1+np.array([0,0,-.75])*t**2.6);p.append(p[-1]+d*L/(n-1))
    p=np.array(p);T_=unit(np.gradient(p,axis=0));side=unit(np.cross(T_,np.array(HT['quill_face'],float)));nn=np.cross(side,T_);t=np.linspace(0,1,n);w=.0215*(np.sin(PI*np.clip(t*1.02-.03,0,1)**.72)**.75)*(1-.25*t)+.0008;Gg=[]
    for i in range(n):Gg.append([p[i]+side[i]*(u*w[i]*(1. if u>0 else .72))+T_[i]*(-.006*abs(u)*(t[i]>.1))+nn[i]*(.0045*(1-abs(u))-.006*u*u*t[i]) for u in(-1,-.5,0,.5,1)])
    Gg=np.array(Gg);m=gnorm(Gg);f_=np.array(HT['quill_face'],float);m=m if (m@f_).sum()>0 else -m;add('quill',Gg,np.stack([reg(R_['feather'],np.full(5,x),np.array([0,.25,.5,.75,1.])) for x in t]),TRIM,unit(m*.6+unit(f_)*.5),hw,line=.7)
quill()
