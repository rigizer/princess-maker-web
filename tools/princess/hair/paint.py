"""Procedural painter: hair atlas (2048), accessory map (512). """
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
S=2048
# atlas columns in px: x0,x1,y0,y1
SHEET=(0,720,0,2048); FRINGE=(728,1352,0,960); INNER=(728,1228,976,2048); FWISP=[(1236+i*58,1236+i*58+50,976,2048) for i in range(2)]
LOCKS=[(1360+i*132,1360+i*132+124,0,2048) for i in range(4)]
WISPS=[(1890+i*53,1890+i*53+46,0,2048) for i in range(3)]
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
Y=np.arange(S)/S
def grad():
    k=[0,.18,.42,.62,.80,1.0]
    c=np.array([[.975,.945,.90],[.995,.985,.935],[.995,.970,.94],[.995,.89,.965],[.99,.765,1.0],[.995,.715,1.0]])
    g=np.stack([np.interp(Y,k,c[:,i]) for i in range(3)],1)
    return gaussian_filter1d(g,60,axis=0,mode='nearest')
G=grad()
SHADE=np.array([.93,.82,.82])
class P:
    def __init__(s,rng):
        s.rng=rng; s.G=G; s.rgb=np.repeat(G[:,None,:],S,1).copy(); s.a=np.zeros((S,S)); s.glow=np.zeros((S,S))
    def stroke(s,box,y0,y1,cx,hw,tone,op,alpha=True,soft=.9):
        """tapered curved strand. cx,hw: arrays over rows y0..y1; tone<0 shade, >0 light"""
        n=y1-y0
        if n<8:return
        R=int(np.ceil(hw.max()+2)); ic=np.round(cx).astype(int)
        off=np.arange(-R,R+1)[None]; X=ic[:,None]+off; r=np.arange(y0,y1)[:,None]
        cov=np.clip((hw[:,None]-np.abs(X-cx[:,None]))/soft*.5+.5,0,1)*np.clip(hw[:,None]*1.4,0,1)
        ok=(X>=box[0])&(X<box[1]); X=np.clip(X,0,S-1); cov=cov*ok
        g=s.G[y0:y1][:,None,:]
        col=g*(1+(SHADE-1)*-tone) if tone<0 else g+(1-g)*tone
        a=(cov*op)[...,None]
        s.rgb[r,X]=s.rgb[r,X]*(1-a)+col*a
        if alpha: s.a[r,X]=np.maximum(s.a[r,X],cov)
def wander(rng,n,amp,scale):
    k=max(3,int(n/scale)+3); return np.interp(np.linspace(0,k-1,n),np.arange(k),rng.normal(0,amp,k))
def sm(a,s): return gaussian_filter1d(a,s,mode='nearest')
def column(p,box,bundles,opaque_to,nstr,wid,shade_edge=.35,tone_s=1.,taper=1.7):
    """bundles: (centre, half, split_y, end_y). Opaque body down to opaque_to px, then bundles taper to points."""
    rng=p.rng; x0,x1,y0,y1=box; yy=np.arange(y0,y1); xx=np.arange(x0,x1)
    if opaque_to>y0: p.a[y0:opaque_to,x0:x1]=1
    # silhouettes
    for c,h,sp,en in bundles:
        t=np.clip((yy-sp)/(en-sp),0,1); hh=h*(1-t**taper)*np.where(yy<en,1,0)
        bend=wander(rng,len(yy),h*.10,260); bend=sm(bend,70)*ss(sp-150,en,yy)
        cov=np.clip((hh[:,None]-np.abs(xx[None]-(c+bend)[:,None]))/1.2+.5,0,1)*(hh>1)[:,None]
        p.a[y0:y1,x0:x1]=np.maximum(p.a[y0:y1,x0:x1],cov)
        # broad soft core shade at bundle borders, light in the centre
        d=np.abs(xx[None]-(c+bend)[:,None])/np.maximum(hh,2)[:,None]
        inside=(d<1.3).astype(float); k=(ss(.45,1.0,d)*shade_edge*ss(y0+ (en-y0)*.25,en,yy)[:,None]*inside)[...,None]
        p.rgb[y0:y1,x0:x1]*=1+(SHADE-1)*k
        m=int(nstr*h/ sum(b[1] for b in bundles))
        for i in range(m):
            o=rng.uniform(-1,1); e=int(en-rng.uniform(0,.16)*(en-sp)-abs(o)**2*.22*(en-sp))
            f=rng.random(); full=f<.55
            a=y0 if full else int(rng.uniform(y0,sp)); 
            if not full and rng.random()<.5: e=int(min(e,a+rng.uniform(.25,.7)*(e-a)))
            rr=np.arange(a,min(e,y1))
            if len(rr)<40: continue
            t=np.clip((rr-sp)/(en-sp),0,1)
            cx=c+np.interp(rr,yy,bend)+h*o*1.03*(1-t**taper)+sm(wander(rng,len(rr),1.6,300),60)
            q=(rr-a)/(e-a); w=rng.uniform(*wid)*(1-q**3.5)*(1 if full else 1)*ss(-.001,.12 if not full else .0005,q)
            r=rng.random(); tone=(-rng.uniform(.10,.48) if r<.52 else rng.uniform(.25,.95))*tone_s
            p.stroke(box,a,min(e,y1),cx,w+.05,tone,rng.uniform(.22,.62))
def gloss(p,box,yc,half,arch,n,strength,wmax=5,jit=.35):
    """anime highlight: dense vertical tapered streaks on one arched band"""
    rng=p.rng;x0,x1,_,_=box
    for i in range(n):
        x=rng.uniform(x0+2,x1-2); u=(x-x0)/(x1-x0)*2-1
        c=yc+arch*u*u+rng.normal(0,half*jit); L=half*rng.uniform(.5,1.25)
        a,b=int(max(0,c-L)),int(min(S-1,c+L)); rr=np.arange(a,b)
        if len(rr)<6: continue
        q=(rr-c)/L; w=rng.uniform(1,wmax)*(1-np.abs(q)**1.5); cx=x+sm(wander(rng,len(rr),.8,120),20)
        R=int(wmax+2);off=np.arange(-R,R+1)[None];X=np.round(cx).astype(int)[:,None]+off
        cov=np.clip((w[:,None]-np.abs(X-cx[:,None]))*.6+.4,0,1)*((X>=x0)&(X<x1)); X=np.clip(X,0,S-1)
        r=rr[:,None]; v=cov*rng.uniform(.35,1)*strength
        p.glow[r,X]=np.maximum(p.glow[r,X],v)
def fringe_edge(p,rng):
    """airy fringe: soft strand groups that end in many fine tapered tips along a gentle arc"""
    x0,x1,y0,y1=FRINGE; n=x1-x0; x=np.arange(n)[None]; yy=np.arange(y0,y1)[:,None]; yr=np.arange(y0,y1)
    # soft grouping: light in the middle of a group, shade between groups, growing towards the tips
    c=0.; cs=[]
    while c<n: w=rng.uniform(34,72); cs.append((c+w/2,w/2)); c+=w*.92
    g=np.full((y1-y0,n),9.)
    for c,h in cs:
        b=sm(wander(rng,len(yr),5,300),90); g=np.minimum(g,np.abs(x-c-b[:,None])/h)
    k=ss(.35,1.05,g)*ss(180,760,yy)*.26; p.rgb[y0:y1,x0:x1]*=1+(SHADE-1)*k[...,None]
    lite=(1-ss(0.,.75,g))*ss(380,700,yy)*.30; p.rgb[y0:y1,x0:x1]+=(1-p.rgb[y0:y1,x0:x1])*lite[...,None]
    for i in range(1500):
        c=rng.uniform(x0,x1); full=rng.random()<.45; a=0 if full else int(rng.uniform(0,760)); e=955 if full or rng.random()<.6 else int(min(955,a+rng.uniform(200,520)))
        rr=np.arange(a,e); q=(rr-a)/(e-a); cx=c+sm(wander(rng,len(rr),1.8,320),70); w=rng.uniform(.7,2.4)*(1-.6*q**3)*ss(-.001,.12 if not full else .0005,q)
        t=-rng.uniform(.10,.50) if rng.random()<.52 else rng.uniform(.25,.95); p.stroke(FRINGE,a,e,cx,w+.05,t,rng.uniform(.18,.50),alpha=False)
    U=lambda c:abs(c/n*2-1); A=np.zeros((y1-y0,n)); A[:770]=1
    def strand(c,h,en,ln,lean,pw=2.2):
        t=np.clip((yr-en+ln)/ln,0,1); hh=h*(1-t**pw)*(yr<en); cx=c+lean*ss(-.3,1,t)**2
        return np.clip((hh[:,None]-np.abs(x-cx[:,None]))/1.6+.5,0,1)*(hh>.5)[:,None]
    # a nearly even, softly arched line of many fine tapered strand tips (about 7 px = 1 mm along, 2.3 px = 1 mm across)
    X=x[0]/n; arc=890+44*np.abs(X*2-1)**1.7; gaps=(.285,.492,.700,.845)
    A=np.clip((arc[None]-46-yy)/2.+.5,0,1)
    for lay,(st_,h0,h1) in enumerate(((9.,5.5,8.5),(13.,3.,5.))):
        c=0.
        while c<n:
            u=c/n; h=rng.uniform(h0,h1); en=float(np.interp(u,X,arc))+rng.uniform(-10,8)+(6 if lay else 0)
            A=np.maximum(A,strand(c,h,min(en,945),rng.uniform(70,120),rng.uniform(-4,4),2.0)); c+=st_*rng.uniform(.75,1.25)
    for c,hh,w in zip(gaps,(112,80,124,84),(10.,8.,11.,8.)):            # narrow gaps, closing upwards
        e=float(np.interp(c,X,arc)); t=np.clip((yr-(e-hh))/hh,0,1); cx=c*n+6*(1-t)*(1 if c<.5 else -1); A=np.minimum(A,1-np.clip((w*t[:,None]**.8-np.abs(x-cx[:,None]))/1.4+.5,0,1)*(t>0)[:,None])
    # fine strands over the whole height: a darker line with a light one beside it
    for i in range(64):
        c=(i+rng.uniform(.1,.9))*n/64; cx=c+sm(wander(rng,len(yr),5,420),140); d=x-cx[:,None]; f=(ss(30,300,yr)*rng.uniform(.25,.62))[:,None]
        w=rng.uniform(1.3,2.6); wide=rng.uniform(5,11); k=(np.exp(-(d/w)**2)*.9+np.where(d>0,np.exp(-(d/wide)**2),0)*.45)*f
        p.rgb[y0:y1,x0:x1]*=1+(np.array([.945,.845,.80])-1)*np.clip(k,0,1)[...,None]
        li=np.exp(-((d+w*2.2)/1.8)**2)*.34*f; p.rgb[y0:y1,x0:x1]+=(1-p.rgb[y0:y1,x0:x1])*li[...,None]
    # temples: no border at all, only strands that end one after another over the side lock
    uu=np.abs(x/n*2-1); A=A*(uu<.74); ur=np.linspace(.70,1.,24)
    for sg in(-1,1):
        for u in ur:
            c=(sg*u+1)/2*n+rng.normal(0,2); m=ss(.72,1.02,u); en=min(float(np.interp(c/n,X,arc))+6-m*rng.uniform(260,560),945)
            A=np.maximum(A,strand(c,rng.uniform(9,14)*(1-.35*m),en,min(en-20,rng.uniform(260,400)),-sg*rng.uniform(0,8),1.8))
    p.a[y0:y1,x0:x1]=np.minimum(A,(yy<947)*1.)
    sh=.10*ss(.45,.72,uu)*(1-ss(.74,.92,uu))+.16*(1-ss(20,170,yy)); p.rgb[y0:y1,x0:x1]*=1+(SHADE-1)*sh[...,None]
    lt=.24*ss(760,920,yy); p.rgb[y0:y1,x0:x1]+=(np.array([1.,.985,.955])-p.rgb[y0:y1,x0:x1])*lt[...,None]   # light comes through the thin lower ends
def paint(out,seed):
    rng=np.random.default_rng(seed); p=P(rng)
    # soft broad tonal variation (locks inside the mass), low contrast
    n=rng.normal(0,1,(S//8,S)); n=gaussian_filter(n,(60,11),mode='wrap'); n/=n.std()
    n=np.repeat(n,8,0); p.rgb*=1+(SHADE-1)*(np.clip(.10+.11*n,0,.45))[...,None]
    def tips(box,k,sp,en,js,je,over=1.25):
        x0,x1=box[:2]; w=(x1-x0)/k; r=[]
        for i in range(k):
            r.append((x0+(i+.5+rng.uniform(-.18,.18))*w, w*.5*over*rng.uniform(.85,1.25), sp+rng.uniform(-js,js), en-rng.uniform(0,je)))
        return r
    column(p,SHEET,tips(SHEET,11,1760,2040,40,36),1560,1500,(1.0,3.2))
    fringe_edge(p,rng)
    for i,b in enumerate(LOCKS):
        x0,x1=b[:2];c=(x0+x1)/2;h=(x1-x0)/2-5
        bl=[(c,h*.88,1640,2036),(c-h*.46,h*.50,1720,2022-i*5),(c+h*.46,h*.50,1700,2010+i*5)]
        column(p,b,bl,0,330,(.9,2.8),.30,taper=3.)
    for b in WISPS:
        x0,x1=b[:2];c=(x0+x1)/2;h=(x1-x0)/2-3
        column(p,b,[(c,h*.9,500,2036)],0,70,(.8,2.2),.2)
    # fringe pieces: same colours as the top 47% of the hair, squeezed into the lower atlas
    gf=G.copy(); gf[976:]=G[(np.linspace(.06,.46,1072)*S).astype(int)]; p.G=gf
    for i,b in enumerate(FWISP):
        x0,x1=b[:2];c=(x0+x1)/2;h=(x1-x0)/2-3; p.rgb[976:,x0:x1]=gf[976:,None]*(1+(SHADE-1)*.10)
        column(p,b,[(c,h*.95,1180,2034)],976,70,(.8,2.2),.10,taper=2.)
    p.G=G
    # inner: darker, calm, opaque to near the end
    x0,x1,y0,y1=INNER
    column(p,INNER,tips(INNER,6,1820,2044,40,70),1780,900,(.9,2.8),.42,1.)
    # shaded inner hair: the hair's own warm blonde, a gentle rose only near the tips
    yy=np.arange(y0,y1); t=ss(1560,2010,yy)[:,None]; want=np.array([.985,.890,.955])*(1-t)+np.array([.985,.79,1.])*t
    p.rgb[y0:y1,x0:x1]*=(want/G[y0:y1])[:,None]
    # fringe: gentle shade low down and translucent bright tips
    x0,x1,y0,y1=FRINGE; yy=np.arange(y0,y1)
    p.rgb[y0:y1,x0:x1]*=1+(np.array([1.,.985,.97])-1)*(ss(420,760,yy)*(1-.7*ss(800,950,yy)))[:,None,None]
    gloss(p,FRINGE,330,46,18,300,.45,3.6,.18)
    gloss(p,SHEET,330,70,0,260,.6,4); gloss(p,SHEET,905,95,0,170,.22,3,.6); gloss(p,SHEET,1450,110,0,120,.16,3,.7)
    for b in LOCKS:                                            # front locks: strand groups and a soft shade on the inner side
        x0,x1,y0,y1=b; n=x1-x0; yy=np.arange(y0,y1); x=np.arange(n)[None]; rng=p.rng; down=ss(500,900,yy)
        k=.55*(1-ss(0,.34,np.minimum(x,n-1-x)/n))*down[:,None]
        for c in np.linspace(.12,.88,6)*n+rng.normal(0,3,6):
            cx=c+sm(wander(rng,len(yy),7,420),160); d=x-cx[:,None]; w=rng.uniform(4,9); g=np.where(d>0,np.exp(-(d/w)**2),np.exp(-(d/1.6)**2)); k=k+rng.uniform(.45,.85)*g*down[:,None]
            e=np.exp(-((d+w*.9)/3.)**2)*.30*down[:,None]; p.rgb[y0:y1,x0:x1]+=(1-p.rgb[y0:y1,x0:x1])*e[...,None]
        p.rgb[y0:y1,x0:x1]*=1+(np.array([.925,.80,.80])-1)*np.clip(k,0,1.1)[...,None]
    for b in LOCKS: gloss(p,b,330,70,0,70,.75,4); gloss(p,b,910,100,18,34,.26,3,.5); gloss(p,b,1440,120,18,24,.2,2.6,.6)
    soft=gaussian_filter(p.glow,(22,9)); p.glow=np.clip(p.glow*.8+soft*.25,0,1)
    # painted sheen: lifts value only, so any base colour keeps its hue
    p.rgb+=(1-p.rgb)*(p.glow*.85)[...,None]
    p.a[-14:]=0; p.a[948:976,728:1352]=0
    ed=np.clip(1-gaussian_filter(np.clip(p.a,0,1),3.5),0,.6)/.6*(1-.75*ss(.80,1.,Y))[:,None]
    ed[:960,728:1352]*=1-.5*ss(.60,.74,np.abs(np.linspace(-1,1,624)))[None]
    p.rgb*=1+(SHADE-1)*(.9*ed)[...,None]   # soft coloured edge instead of pale pixels
    # clean colour under transparent pixels: diffuse the painted colour outwards
    a=np.clip(p.a,0,1); rgb=np.clip(p.rgb,0,1); w=a[...,None]; bl=gaussian_filter(rgb*w,(6,6,0))/(gaussian_filter(a,6)[...,None]+1e-4)
    m=(gaussian_filter(a,6)>.02)[...,None]; fill=np.where(m,bl,np.repeat(G[:,None,:],S,1)*(1+(SHADE-1)*.5)); rgb=rgb*w+fill*(1-w)
    im=np.dstack([rgb,a]); Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8),'RGBA').save(out+'/hair_map.png')
    # accessory map 512: [0-256)x ribbon, [256-384) gold, [384-448) pearl, [448-512) gem
    A=512; im=np.ones((A,A,3)); v=np.arange(A)/A; u=np.arange(256)/255
    U,V=np.meshgrid(u,v); edge=np.minimum(U,1-U)
    base=np.array([.80,.77,.975]);lite=np.array([.95,.94,1.0]);dark=np.array([.60,.56,.86])
    f=np.zeros_like(U)
    for i in range(26):
        c=rng.uniform(.08,.92); wd=rng.uniform(.012,.05); l=rng.uniform(.18,.5); s=rng.choice([-1,1],p=[.6,.4])
        f+=s*np.exp(-((U-c-(.5-c)*.35*(1-V))/wd)**2)*np.exp(-(V/l)**2)*rng.uniform(.3,.8)
    f=gaussian_filter(f,(6,1.5)); k=ss(.25,.85,V)*(1-ss(.85,1.02,V)*.5)
    col=base+(lite-base)*np.clip(k*.75+np.clip(f,0,1)*.7,0,1)[...,None]; col=col+(dark-col)*np.clip(np.clip(-f,0,1)*.75+.45*np.exp(-(V/.12)**2),0,.85)[...,None]
    g1=np.exp(-((edge-.065)/.014)**4)[...,None]; col=col*(1-g1)+np.array([.93,.78,.47])*g1
    im[:,:256]=col
    v2=v[:,None]; gold=np.array([.99,.84,.50])*(1-v2)+np.array([.80,.55,.27])*v2; gold=gold+(np.array([1,.97,.82])-gold)*np.exp(-((v2-.25)/.10)**2)*.85
    im[:,256:384]=gold[:,None]
    pe=np.array([1,.985,.99])*(1-v2)+np.array([.86,.80,.90])*v2; im[:,384:448]=pe[:,None]
    ge=np.array([.62,.80,1.0])*(1-v2)+np.array([.28,.36,.82])*v2; ge=ge+(1-ge)*np.exp(-((v2-.22)/.07)**2)*.9; im[:,448:]=ge[:,None]
    Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).save(out+'/accessory_map.png')
if __name__=='__main__':
    import sys,os; os.makedirs(sys.argv[1],exist_ok=True); paint(sys.argv[1],7)
