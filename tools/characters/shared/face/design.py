"""Face art. Shapes of the eye opening, the strips that carry lashes, and every layered vector drawing.
No file is read. Units: millimetres unless noted.
Run `python3 design.py` for the design sheet (out/design_sheet.png)."""
import numpy as np,os,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__));W=H+'/work'
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
lerp=lambda a,b,t:a+(b-a)*t
U=21.25                                  # head height / 12
# ------------------------------------------------------------------ 1. eye opening. origin (eye centre x, z0); +x outer corner
SHAPES={
 'soft':    dict(hw=24.8,up=26.7,lo=18.8,tilt=-.5,droop=.05,peak=-.04,px=.92,pu=.80,pl=.90,lskew=.04),
 'droopy':  dict(hw=25.0,up=26.3,lo=19.1,tilt=-2.7,droop=.17,peak=-.09,px=.92,pu=.84,pl=.92,lskew=.15),
 'upturned':dict(hw=25.2,up=25.4,lo=17.9,tilt=1.8,droop=-.06,peak=.03,px=.97,pu=.88,pl=.98,lskew=-.12)}
def rim(phi,S,mode='open'):
    """phi 0 = outer corner, +90 deg = top of the upper lid"""
    c,s=np.cos(phi),np.sin(phi);t=np.sign(c)*abs(c)**S['px'];up=s>0;a=abs(s)
    x=S['hw']*(t+S['peak']*np.where(up,a**1.5,0))
    z=S['tilt']*t+np.where(up,S['up']*a**S['pu']*(1-S['droop']*t),-S['lo']*a**S['pl']*(1+S['lskew']*t))
    if mode=='open':return x,z
    if mode=='smile':return x,np.where(up,z-1.4*a,z*.70+1.6*a*(1-t*t))            # cheeks push the lower lid up
    eps=-.5*np.sign(s)*a                                                 # lids overlap a hair
    if mode=='blink':return S['hw']*t+.5,-7.0+S['tilt']*.6*t-7.0*(1-t*t)+eps
    if mode=='joy':return S['hw']*.95*t,-6.4+S['tilt']*.6*t+14.0*(1-abs(t)**2.1)+eps
import sys as _s;_s.path.insert(0,os.path.dirname(H));import stylecfg as SC
_F=lambda k,d:SC.num('FACE',k,d)                                     # a style's own size, opening, lashes, brows and blush
for _n in('droopy','upturned'):                                      # a style may make a lid option stronger; its blinks follow, the unmorphed eye does not change
    if _F(_n,None):_t=SHAPES[_n]['tilt'];SHAPES[_n].update(_F(_n,None));SHAPES[_n].setdefault('flick',SHAPES[_n]['tilt']-_t)
_k=_F('eye_size',1.)
if _k!=1 or _F('eye_open',1.)!=1:
    for _q in SHAPES.values():_q.update(hw=_q['hw']*_k,up=_q['up']*_k*_F('eye_open',1.),lo=_q['lo']*_k)
IRIS=dict(x=.7,z=5.1,rx=20.0,rz=24.0)     # the upper lid cuts its top; it nearly rests on the lower lid
if _k!=1:IRIS.update(rx=IRIS['rx']*_k,rz=IRIS['rz']*_k,z=IRIS['z']*_k)
# ------------------------------------------------------------------ 2. strips along the lid rim (2D, front view)
def smooth(c,n=2):
    for _ in range(n):c=np.vstack([c[:1],.25*c[:-2]+.5*c[1:-1]+.25*c[2:],c[-1:]])
    return c
def along(c,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,d[-1],n),d,c[:,i])for i in range(c.shape[1])],-1)
UP=dict(rim=62.,tail=10.,rows=np.array([-2.6,-1.0,.8,2.6,4.6,6.8,9.2]),closed=np.array([-2.4,-.9,.8,2.4,4.3,4.3,4.3]),nr=25,nt=5,leave=.78)
LO=dict(rim=78.,rows=np.array([-1.6,0,1.6,3.6]),closed=np.array([-.5,0,.5,1.0]),n=27)
SHD=dict(rows=np.array([-.18,.25,.62,1.]),depth=12.5,n=15)
def upper_line(q,closed=None,s=1,flick=0.):
    """q: upper rim inner->outer (n,2) in a frame where +x is the outer side. Returns centre line (rim part + flick) and unit normals."""
    c=smooth(along(along(q,80)[:int(80*(UP['leave'] if not closed else 1))+1],UP['nr']))
    tip=np.array({None:[8.2,-1.6],'joy':[4.0,-2.2],'blink':[4.6,.8]}[closed])+np.array([0,flick*(.5 if closed else 1)]);v0=(c[-1]-c[-3])*1.3;k=np.arange(1,UP['nt']+1)/UP['nt']
    tail=c[-1]+np.outer(k*(1-k)**2,v0)+np.outer(k*k*(3-2*k)*.55+k*.45,tip)+np.outer(ss(.45,1,k)*k,[0,2.2 if not closed else .6])   # the tip lifts: a gentle flick
    c=np.vstack([c,tail]);t=np.r_[np.linspace(0,UP['rim'],UP['nr']),UP['rim']+UP['tail']*k]
    tan=np.gradient(c,axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True)+1e-12;nr=smooth(np.stack([-tan[:,1],tan[:,0]],-1),4)   # left of travel = away from the eye
    kk=ss(.62,.98,t/t[-1])[:,None];nr=lerp(nr,np.array([.42,.91]),kk*.85);nr/=np.linalg.norm(nr,axis=1,keepdims=True)
    return c,nr,t
def lower_line(q,closed=None):
    """q: lower rim inner -> outer corner -> a little up the outer side"""
    c=smooth(along(q,LO['n']));tan=np.gradient(c,axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True)+1e-12
    nr=smooth(np.stack([tan[:,1],-tan[:,0]],-1),4);nr/=np.linalg.norm(nr,axis=1,keepdims=True);return c,nr,np.linspace(0,LO['rim'],LO['n'])
def shadow_line(q):
    c=smooth(along(along(q,100)[3:97],SHD['n']));u=np.linspace(0,1,SHD['n']);return c,SHD['depth']*np.sin(np.pi*np.clip(u*.94+.03,0,1))**.55,u
# ------------------------------------------------------------------ 3. drawing helpers: every shape is a dense polygon in its own mm frame
def cr(pts,n=24,close=False):
    P=np.array(pts,float);m=len(P);o=[]
    for i in range(m if close else m-1):
        a,b,c,d=(P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]) if close else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m-1)])
        f=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.vstack(o+([] if close else [P[-1:]]))
def ell(cx,cy,rx,ry,rot=0,n=96,a0=0,a1=2*np.pi):
    a=np.linspace(a0,a1,n,endpoint=(a1-a0)<2*np.pi-1e-9);x,y=rx*np.cos(a),ry*np.sin(a);c,s=np.cos(rot),np.sin(rot);return np.stack([cx+x*c-y*s,cy+x*s+y*c],-1)
def band(xs,lo,hi):
    """closed polygon between two edges given as control points (x,value)"""
    x=np.linspace(xs[0],xs[1],240);f=lambda P:np.interp(x,*zip(*[(p[0],p[1])for p in cr(P,16)]));return np.vstack([np.stack([x,f(hi)],-1),np.stack([x,f(lo)],-1)[::-1]])
def stroke(P,w):
    """tapered stroke: P control points (x,y), w control points (0..1 along, half width)"""
    c=cr(P,20);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];d/=d[-1];hw=np.interp(d,*zip(*w))
    t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12;n=np.stack([-t[:,1],t[:,0]],-1)*hw[:,None];return np.vstack([c+n,(c-n)[::-1]])
def spike(b0,b1,tip,bend=.25):
    b0,b1,tip=map(np.array,(b0,b1,tip));m=(b0+b1)/2;k=np.linspace(0,1,14)[:,None];d=tip-m;n=np.array([-d[1],d[0]])*bend
    q=lambda a:(1-k)**2*a+2*k*(1-k)*((a+tip)/2+n)+k*k*tip;return np.vstack([q(b0),q(b1)[::-1]])
class Layer:
    """shapes in one local frame; emitted either into an atlas rectangle or through a free mapping (design sheet)"""
    def __init__(s):s.E=[]
    def add(s,pts,fill,op=1,blur=0,grad=None,mode=None):s.E.append(dict(p=np.asarray(pts,float),fill=fill,op=op,blur=blur,grad=grad,mode=mode));return s
_id=[0]
def emit(L,f,scale,clip=None):
    """f maps (n,2) local -> px; scale px per mm for blur"""
    o=[]
    clip=[clip] if isinstance(clip,str) else (clip or [])
    for c in clip:_id[0]+=1;o.append(f'<clipPath id="k{_id[0]}"><path d="{c}"/></clipPath><g clip-path="url(#k{_id[0]})">')
    for e in L.E:
        q=f(e['p']);d='M'+'L'.join('%.2f %.2f'%tuple(p)for p in q)+'Z';fill=e['fill'];ex=''
        if e['grad']:
            _id[0]+=1;g=e['grad'];a,b=f(np.array(g[0],float).reshape(2,2))
            if g[1]=='r':o.append(f'<radialGradient id="g{_id[0]}" gradientUnits="userSpaceOnUse" cx="{a[0]:.2f}" cy="{a[1]:.2f}" r="{np.hypot(*(b-a)):.2f}">')
            else:o.append(f'<linearGradient id="g{_id[0]}" gradientUnits="userSpaceOnUse" x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}">')
            o+=[f'<stop offset="{s[0]}" stop-color="{s[1]}" stop-opacity="{s[2] if len(s)>2 else 1}"/>'for s in g[2]];o.append('</radialGradient>'if g[1]=='r'else'</linearGradient>');fill=f'url(#g{_id[0]})'
        if e['blur']:
            _id[0]+=1;o.append(f'<filter id="f{_id[0]}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{e["blur"]*scale:.2f}"/></filter>');ex+=f' filter="url(#f{_id[0]})"'
        if e['mode']:ex+=f' style="mix-blend-mode:{e["mode"]}"'
        o.append(f'<path d="{d}" fill="{fill}" opacity="{e["op"]}"{ex}/>')
    o+=['</g>']*len(clip)
    return''.join(o)
def raster(svg,out,w,h):
    open(out[:-4]+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{svg}</svg>')
    subprocess.run(['node',H+'/svg2png.mjs',out[:-4]+'.svg',out,str(w),str(h)],check=True)
# ------------------------------------------------------------------ 4. the drawings
INK,INK2,WARM,ROSE='#2c1a20','#3a232a','#8a4638','#b9695c'
if _F('lash',None):INK=_F('lash',None);INK2=INK
if _F('lash_tip',None):WARM=_F('lash_tip',None)
def art_upper(closed=False):
    """frame: x = mm along the lash line (0 inner corner, 62 where it leaves the lid, 72 flick tip), y = mm outward from the lid edge.
    One smooth tapered band, heaviest on the outer third; two soft flicks grow out of it next to the tail, which is the third."""
    L=Layer();hi=[(0,.05),(3,.55),(10,1.5),(22,2.5),(34,3.2),(46,4.1),(55,4.9),(61,5.2),(66,4.0),(70,1.9),(72,.45)];lo=[(0,-.05),(4,-.5),(12,-1.0),(40,-1.35),(56,-1.5),(62,-1.7),(66,-1.2),(70,-.1),(72,.3)]
    g=((0,0,72,0),'l',[(0,WARM,.45),(.10,'#55302c'),(.26,INK),(.84,INK),(.95,'#4a2826'),(1,'#6a3630',.9)])
    L.add(band((0,72),lo,hi),INK,1,.16,g)
    for b,w,tip in((55.2,5.6,(60.2,8.5)),(61.6,5.2,(66.6,8.3))):             # soft flicks at the outer corner only
        h=np.interp(b,*zip(*hi));L.add(spike((b-w/2,h-1.2),(b+w/2,h-1.0),tip,-.13),INK,1,.16,g)
    L.add(band((16,56),[(16,1.9),(30,2.75),(44,3.55),(56,4.5)],[(16,2.15),(30,3.1),(44,3.95),(56,4.85)]),'#9a4f44',.42,.3)      # warm upper edge: the lash is soft, not a black bar
    L.add(stroke([(9,4.3),(16,5.7),(24,6.7),(33,7.3),(42,7.5),(50,7.3)],[(0,0),(.18,.10),(.6,.14),(.88,.09),(1,0)]),'#a65a50',.8,.07)   # fine upper-lid crease
    return L
def art_lower():
    """x = mm along the lower lid (0 inner corner, 62 outer corner, 78 up the outer side), y = mm outward. A hint only."""
    L=Layer();g=((24,0,78,0),'l',[(0,ROSE,0),(.3,ROSE,.6),(.62,'#6a3836',.9),(.8,INK2),(1,INK)])
    L.add(stroke([(24,.12),(36,.12),(48,.12),(58,.14),(62,.15),(70,.1),(78,.0)],[(0,0),(.25,.10),(.55,.15),(.70,.26),(.78,.5),(.9,1.1),(1,1.7)]),INK2,1,.1,g)
    for b,tip in((50.5,(52.6,1.9)),(55.5,(58.0,2.1))):L.add(spike((b-.7,.15),(b+.7,.15),tip,.12),'#7a4640',.5,.12)
    return L
def art_shadow():
    """x 0..1 along the upper lid, y 0 (at the lid) .. 1 (deepest). Stacked bands, so it can follow a curved lid."""
    L=Layer()
    for y,a in((.34,.20),(.44,.13),(.56,.11),(.70,.09),(.86,.07),(1.0,.05)):x=np.linspace(-.05,1.05,45);L.add(np.vstack([np.stack([x,x*0-.3],-1),np.stack([x[::-1],x*0+y],-1)]),'#2c1d3c',a,.035 if y<.5 else .06)
    return L
def art_sclera():
    """x,y in -1..1 over the eye-white card"""
    L=Layer();L.add([(-1.2,-1.2),(1.2,-1.2),(1.2,1.2),(-1.2,1.2)],'#fdfbff')
    L.add([(-1.2,-1.2),(1.2,-1.2),(1.2,1.2),(-1.2,1.2)],'#e6d9ee',1,0,((0,.1,1.25,.1),'r',[(0,'#e6d9ee',0),(.55,'#e6d9ee',0),(1,'#dccbe6',.9)]))
    L.add(ell(0,-1.1,1.3,.5),'#f6cfd6',.55,.12);return L
def art_iris():
    """unit disc, +y up. Neutral painting: the material colour multiplies it, so white here = the chosen iris colour.
    Top to bottom: dark under the lid -> body colour -> clear lower crescent. The glow that goes lighter than the colour is in the highlight layer."""
    L=Layer();R=[(-1.1,-1.1),(1.1,-1.1),(1.1,1.1),(-1.1,1.1)];rng=np.random.default_rng(11)
    L.add(R,'#fff',1,0,((0,1,0,-1),'l',[(0,'#34355f'),(.26,'#545c9a'),(.46,'#8c9ad2'),(.62,'#c8d6f4'),(.80,'#f0f8ff'),(1,'#ffffff')]))
    for i in range(150):                                                     # fine radial fibres
        a=rng.uniform(0,2*np.pi);w=rng.uniform(.006,.022);r0=rng.uniform(.30,.46);r1=rng.uniform(.74,.95);d=np.array([np.cos(a),np.sin(a)]);n=np.array([-d[1],d[0]])
        L.add([d*r0,d*r1+n*w*r1,d*r1-n*w*r1],'#ffffff'if rng.random()<.55 else'#33345c',rng.uniform(.10,.24),.004)
    L.add(np.vstack([ell(0,0,.91,.91,0,60,np.pi*1.05,np.pi*1.95),ell(0,.34,.80,.78,0,60,np.pi*1.88,np.pi*1.12)]),'#ffffff',.92,.04)       # bright lower crescent
    for a in np.linspace(np.pi*1.15,np.pi*1.85,13):                           # small rays inside the crescent
        d=np.array([np.cos(a),np.sin(a)]);n=np.array([-d[1],d[0]]);L.add([d*.50,d*.80+n*.022,d*.80-n*.022],'#aab6e6',.5,.006)
    L.add(ell(0,.03,.62,.68),'#2c2a58',1,.06,((0,.03,.66,.03),'r',[(0,'#26244c',.50),(.62,'#2c2a58',.34),(1,'#2c2a58',0)]))               # depth round the pupil
    inner=np.vstack([ell(0,.03,.47,.535,0,80),ell(0,.03,.345,.405,0,80)[::-1]]);L.add(inner,'#ffffff',.50,.035)                         # lighter ring close to the pupil
    top=np.vstack([ell(0,0,1.05,1.05,0,60,0,np.pi),cr([(-1.05,0),(-.7,.16),(-.3,.28),(0,.31),(.3,.28),(.7,.16),(1.05,0)],10)[::-1]])
    L.add(top,'#1e1b36',.9,.09,((0,1,0,.02),'l',[(0,'#1c1b40',1),(.45,'#2a2a60',.92),(.8,'#34346e',.55),(1,'#3a3a78',.12)]))           # dark under the lid, joined to the pupil
    L.add(ell(0,.03,.285,.345),'#14122a',1,.012)
    ring=np.vstack([ell(0,0,1.08,1.08,0,120),ell(0,0,.93,.93,0,120)[::-1]]);L.add(ring,'#242148',1,.018,((0,1,0,-1),'l',[(0,'#1a1838',1),(.6,'#262450',.96),(1,'#34346a',.88)]))
    return L
def star4(cx,cy,r,k=.34,rot=0,n=12):
    P=[]
    for i in range(4):
        a0=rot+i*np.pi/2;a1=a0+np.pi/2;p0=np.array([np.cos(a0),np.sin(a0)])*r;p1=np.array([np.cos(a1),np.sin(a1)])*r;m=np.array([np.cos(a0+np.pi/4),np.sin(a0+np.pi/4)])*r*k*.4
        t=np.linspace(0,1,n,endpoint=False)[:,None];P.append((1-t)**2*p0+2*t*(1-t)*m+t*t*p1)
    return np.vstack(P)+[cx,cy]
HL=('oval','sparkle','dew')
def art_highlight(kind):
    """iris frame (unit disc, +y up), never mirrored: the light comes from the viewer's upper left for both eyes.
    Also carries the glow of the lower crescent: it is not multiplied by the iris colour, so it can go lighter than it."""
    L=Layer()
    if kind=='oval':
        L.add(ell(-.31,.36,.40,.44,-.4),'#dff1ff',.30,.06);L.add(ell(-.31,.37,.275,.33,-.42),'#ffffff',1,.012);L.add(ell(.43,-.38,.13,.115,.5),'#ffffff',.97,.008);L.add(ell(.60,-.16,.045,.045),'#ffffff',.85,.006)
    if kind=='sparkle':
        L.add(ell(-.31,.36,.36,.36),'#dff1ff',.30,.07);L.add(star4(-.31,.36,.44,.42,np.pi/2),'#ffffff',1,.008);L.add(star4(.42,-.38,.19,.42,np.pi/2),'#ffffff',.96,.006);L.add(ell(.02,.68,.045,.045),'#ffffff',.85,.006)
    if kind=='dew':
        L.add(ell(-.34,.34,.40,.46,-.3),'#dff1ff',.28,.07);L.add(ell(-.29,.43,.255,.255),'#ffffff',1,.012);L.add(ell(-.55,.10,.12,.12),'#ffffff',.97,.008);L.add(ell(.42,-.40,.135,.095,.5),'#ffffff',.94,.008)
    return L
def art_glow():
    """iris frame. The glow of the lower crescent: drawn over the iris, not multiplied by its colour, so it can go lighter than it.
    Its own layer, fixed to the iris (the highlights may slide with the view, this must not)."""
    L=Layer();glow=np.vstack([ell(0,0,.89,.89,0,60,np.pi*1.10,np.pi*1.90),ell(0,.42,.80,.86,0,60,np.pi*1.84,np.pi*1.16)])
    L.add(glow,'#ffffff',.34,.07);L.add(np.vstack([ell(0,0,.85,.85,0,40,np.pi*1.26,np.pi*1.74),ell(0,.08,.81,.79,0,40,np.pi*1.72,np.pi*1.28)]),'#ffffff',.62,.02)     # wet line low on the iris
    return L
def art_brow():
    """x 0 inner .. 1 outer, y -1..1 across"""
    L=Layer();bw=_F('brow','#8a5638');g=((0,0,1,0),'l',[(0,_F('brow_in',bw if bw!='#8a5638' else '#a06c48'),.8),(.3,bw,.97),(1,bw,.72)])      # darker than the hair it is tinted with
    L.add(band((.03,.985),[(.03,-.05),(.10,-.50),(.30,-.58),(.60,-.36),(.85,-.16),(.985,-.02)],[(.03,.05),(.10,.44),(.30,.56),(.60,.40),(.85,.20),(.985,.02)]),'#a36a46',1,.0,g);return L
def art_mouth(mw,z0,z1):
    """mouth interior card. x mm from the middle, y mm above the closed lip line; card spans +-mw, z0..z1"""
    L=Layer();R=[(-mw-2,z0-2),(mw+2,z0-2),(mw+2,z1+2),(-mw-2,z1+2)]
    L.add(R,'#8a2c40',1,0,((0,z1,0,z0),'l',[(0,'#6e2034'),(.45,'#98354a'),(1,'#b64a5a')]))
    L.add(ell(0,-15.5,12.5,10.5),'#f58e98',1,.5,((0,-8,0,-22),'l',[(0,'#ff9fa6'),(1,'#e8707e')]));L.add(ell(0,-9.6,7.5,2.2),'#ffc2c4',.55,.8)
    L.add(band((-mw,mw),[(-mw,4.2+3.0),(-12,4.2+.9),(0,4.0),(12,4.2+.9),(mw,4.2+3.0)],[(-mw,14),(0,14),(mw,14)]),'#fffaf6',1,.12)
    L.add(band((-mw,mw),[(-mw,4.2+3.4),(-12,4.2+1.5),(0,4.8),(12,4.2+1.5),(mw,4.2+3.4)],[(-mw,4.2+3.0+.9),(-12,6.6),(0,6.1),(12,6.6),(mw,8.1)]),'#f0d9e0',.0,.2)
    return L
def art_blush():
    """x,y -1..1"""
    L=Layer();c=_F('blush',None);k=_F('blush_op',1.);a,b,d=(c,)*3 if c else ('#ff8a98','#ff8f9c','#ff9aa4');L.add(ell(0,0,1,1),b,1,0,((0,0,1,0),'r',[(0,a,.40*k if k!=1 else .40),(.45,b,.24*k if k!=1 else .24),(.8,d,.06*k if k!=1 else .06),(1,d,0)]));return L
def art_lip():
    L=Layer();L.add(ell(0,0,.70,.50),_F('lip_light','#ffd8cf'),.50,.14);return L
# ------------------------------------------------------------------ 5. atlas (2048 square, top-left origin)
AT=2048
RECT=dict(lash=(8,8,2040,424),low=(8,440,1016,568),shadow=(1032,440,2040,696),brow=(8,584,1016,760),sclera=(8,776,392,1160),mouth=(408,776,920,1160),lip=(8,1176,392,1272),blush=(408,1176,792,1432),
          hl0=(1032,712,1528,1208),hl1=(1544,712,2040,1208),hl2=(1032,1224,1528,1720),glow=(1544,1224,2040,1720))
def frame(name,x0,x1,y0,y1):
    """local box -> atlas rectangle (y up in the local frame)"""
    a,b,c,d=RECT[name];return lambda p:np.stack([a+(p[...,0]-x0)/(x1-x0)*(c-a),d-(p[...,1]-y0)/(y1-y0)*(d-b)],-1),(c-a)/abs(x1-x0)
def clipd(name,pad=6):a,b,c,d=RECT[name];return f'M{a-pad} {b-pad}H{c+pad}V{d+pad}H{a-pad}Z'
def atlas(out):
    o=[];mw,mz0,mz1=MOUTH
    for n,L,box in(('lash',art_upper(),(0,72,UP['rows'][0],UP['rows'][-1])),('low',art_lower(),(0,78,LO['rows'][0],LO['rows'][-1])),('shadow',art_shadow(),(0,1,1,-.25)),('brow',art_brow(),(0,1,-1,1)),
                   ('sclera',art_sclera(),(-1,1,-1,1)),('mouth',art_mouth(mw,mz0,mz1),(-mw,mw,mz0,mz1)),('lip',art_lip(),(-1,1,-1,1)),('blush',art_blush(),(-1,1,-1,1)),('glow',art_glow(),(-HLR,HLR,-HLR,HLR)))+tuple((f'hl{i}',art_highlight(k),(-HLR,HLR,-HLR,HLR))for i,k in enumerate(HL)):
        f,sc=frame(n,*box);o.append(emit(L,f,sc,clipd(n)))
    raster(''.join(o),out,AT,AT)
    from PIL import Image;from scipy import ndimage
    A=np.asarray(Image.open(out).convert('RGBA')).copy()
    for a,b,c,d in RECT.values():                                            # colour under transparent texels = nearest painted colour, so filtering never pulls in black
        S=A[b-8:d+8,a-8:c+8];m=S[...,3]<8
        if m.any() and not m.all():i=ndimage.distance_transform_edt(m,return_distances=False,return_indices=True);S[...,:3]=S[...,:3][i[0],i[1]]
    Image.fromarray(A).save(out,optimize=True)
IRIS_UV=.46                # disc radius in UV: 8 % margin of edge colour round it, so the shader may shift the iris
def iris(out,N=1024):
    k=N*IRIS_UV;f=lambda p:np.stack([N/2+p[...,0]*k,N/2-p[...,1]*k],-1);raster(f'<rect width="{N}" height="{N}" fill="#242148"/>'+emit(art_iris(),f,k),out,N,N)
MOUTH=(27.,-22.5,11.)      # interior card: half width, bottom, top (mm from the lip line)
HLR=1.25                   # highlight card half size in iris radii
# ------------------------------------------------------------------ 6. design sheet: the same drawings laid out flat, front view
def eye_svg(shape,hl,cx,cy,k,mode='open',mirror=1,tint='#8cc0ff'):
    S=SHAPES[shape];ph=np.linspace(0,2*np.pi,241);rx,rz=rim(ph,S,mode);f=lambda p:np.stack([cx+mirror*p[...,0]*k,cy-p[...,1]*k],-1)
    R=np.stack([rx,rz],-1);clip='M'+'L'.join('%.2f %.2f'%tuple(p)for p in f(R))+'Z';o=[]
    I=IRIS;fi=lambda p:f(np.stack([I['x']+p[...,0]*I['rx'],I['z']+p[...,1]*I['rz']],-1))
    fh=lambda p:np.stack([cx+(mirror*I['x']+p[...,0]*I['rx'])*k,cy-(I['z']+p[...,1]*I['rz'])*k],-1)
    Ls=art_sclera();fs=lambda p:f(p*np.array([S['hw']*1.12,25.])+[0,3]);o.append(emit(Ls,fs,k*20,clip))
    Li=art_iris();Li.add(ell(0,0,1.12,1.12),tint,1,0,mode='multiply');Li.E=[dict(p=ell(0,0,1.0,1.0),fill='#242148',op=1,blur=0,grad=None,mode=None)]+Li.E;o.append(emit(Li,fi,k*I['rx'],[clip,'M'+'L'.join('%.2f %.2f'%tuple(p)for p in fi(ell(0,0,1,1)))+'Z']))
    closed=mode if mode in('blink','joy')else None
    up=R[(ph>=0)&(ph<=np.pi)][::-1];lo=np.vstack([R[ph>=np.pi],R[(ph<.62)]])
    c,depth,u=shadow_line(up);o.append(emit(art_shadow(),lambda p:f(np.stack([np.interp(p[...,0],u,c[:,0]),np.interp(p[...,0],u,c[:,1])-p[...,1]*np.interp(p[...,0],u,depth)],-1)),k,clip))
    o.append(emit(art_glow(),fh,k*I['rx'],clip));o.append(emit(art_highlight(hl),fh,k*I['rx'],clip))
    def strip(c,nr,t,rows,rows0):
        def g(p):
            d=np.interp(p[...,1],rows0,rows);return f(np.stack([np.interp(p[...,0],t,c[:,0])+np.interp(p[...,0],t,nr[:,0])*d,np.interp(p[...,0],t,c[:,1])+np.interp(p[...,0],t,nr[:,1])*d],-1))
        return g
    c,nr,t=lower_line(lo,closed);o.append(emit(art_lower(),strip(c,nr,t,LO['closed']if closed else LO['rows'],LO['rows']),k))
    c,nr,t=upper_line(up,closed);o.append(emit(art_upper(),strip(c,nr,t,UP['closed']if closed else UP['rows'],UP['rows']),k))
    return''.join(o)
def sheet(out=H+'/out/design_sheet.png'):
    os.makedirs(H+'/out',exist_ok=True);Wd,Hd=1800,1180;o=[f'<rect width="{Wd}" height="{Hd}" fill="#ffe6da"/>'];k=5.2
    for i,s in enumerate(SHAPES):
        for j,m in enumerate(('open','smile','blink','joy')):
            o.append(eye_svg(s,HL[i],190+j*330,170+i*300,k,m));
        o.append(f'<text x="14" y="{40+i*300}" font-family="sans-serif" font-size="20" fill="#7a5a60">{s} / highlight {HL[i]}: open, smile, blink, joy</text>')
        o.append(eye_svg(s,HL[i],1520,170+i*300,k,'open',-1))
    for i,s in enumerate(SHAPES):                                        # both eyes small: what a phone shows
        for m,x in((1,1),(-1,-1)):o.append(eye_svg(s,HL[i],300+i*560+x*47.5*1.1,1060,1.1,'open',m))
        for m,x in((1,1),(-1,-1)):o.append(eye_svg(s,HL[i],300+i*560+220+x*47.5*.45,1060,.45,'open',m))
    raster(''.join(o),out,Wd,Hd)
if __name__=='__main__':sheet()
