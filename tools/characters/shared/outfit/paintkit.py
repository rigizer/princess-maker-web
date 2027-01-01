"""Tools for painting the outfit: drawn folds (field), vector drawing (begin, path, soft, star ...), ready pieces (shoe_art, collar_art ...), render. Paints nothing by itself. Run by paint.py with exec.
seams and bows are vector drawings rasterised by the browser and laid on top."""
import sys,os,base64,subprocess,numpy as np,math
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/design']
import draw as D,pattern as P
sys.path.insert(0,os.path.dirname(H));import stylecfg as SC
from PIL import Image
from scipy.ndimage import gaussian_filter as GF
from draw import path,soft,grad,clip,end,blade,moon,O
PI=np.pi;ss=P.ss
DEF='<defs>'+''.join(f'<filter id="b{b}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in(1,2,3,4,6,8,10,14,20,30))+'<radialGradient id="sap" cx=".38" cy=".3"><stop offset="0" stop-color="#a9dcff"/><stop offset=".45" stop-color="#4b86ea"/><stop offset="1" stop-color="#2a3fa8"/></radialGradient></defs>'
hx=lambda h:np.array([int(h[i:i+2],16)/255. for i in(1,3,5)])
def rect(r,pad=5):x0,y0,x1,y1=r;return f'M{x0-pad} {y0-pad}H{x1+pad}V{y1+pad}H{x0-pad}Z'
def begin(r,f=None):
    d=rect(r);clip(d)
    if f:path(d,f)
def star(x,y,r,*a,ky=1.,**k):
    D.star(x,y,r,*a,**k)
    if ky!=1:O[-1]=f'<g transform="translate({x:.1f} {y:.1f}) scale(1 {ky}) translate({-x:.1f} {-y:.1f})">{O[-1]}</g>'
GO,GL,GD='#e9b85c','#ffeebb','#d79a3c'
# ivory and rose cloth: lit ramp top, middle, hem; shade; deep; light
IV=dict(top='#fbefe8',mid='#fffaf2',hem='#fff6ec',sh='#eddbe3',dp='#d3b7ce',hi='#fffefb')
RO=dict(top='#f3b6c4',mid='#fcd8dc',hem='#f9c6cf',sh='#eaa6b9',dp='#cf7f9e',hi='#fff0ee')
CR=dict(top='#f6e6e6',mid='#fff8ec',hem='#fff1de',sh='#ead8e6',dp='#cbb3d6',hi='#fffefa')
MN=dict(top='#dcd8ef',mid='#f4f2fc',hem='#efecf9',sh='#a89ee2',dp='#7c70cb',hi='#ffffff')          # neutral main cloth, multiplied by the dress colour
CAN={}
def field(name,r,fn,c,ticks=None,tl=.30,delta=.0,blur=1.2,core=1.,seed=3):
    """fn(u,v)->(relief, valley depth) on the region; shaped like a drawn fold: soft-edged shade, darker heart, thin crease"""
    x0,y0,x1,y1=r;w,h=x1-x0+10,y1-y0+10;u=((np.arange(w)-5+.5)/(x1-x0)).clip(0,1);v=((np.arange(h)-5+.5)/(y1-y0)).clip(0,1);U,Vv=np.meshgrid(u,v)
    rel,dip=fn(U,Vv);tone=lambda k:hx(c[k]);f=Vv[...,None];im=tone('top')*(1-ss(0,.42,f))+tone('mid')*ss(0,.42,f);im=im*(1-ss(.5,1,f))+tone('hem')*ss(.5,1,f)
    def lay(im,m,col,o=1.):m=(GF(m,blur)*o)[...,None];return im*(1-m)+hx(col)*m
    d2=fn((U-delta).clip(0,1),Vv)[1] if delta else dip
    im=lay(im,ss(.16,.46,np.maximum(dip,.92*d2)),c['sh'],.85);im=lay(im,ss(.56,.86,dip),c['dp'],.80*core);im=lay(im,ss(.90,.985,dip),c['dp'],.75*core)
    im=lay(im,ss(.95,1.25,rel)*(1-ss(.02,.16,dip))*ss(.12,.4,Vv)*(1-ss(.72,.98,Vv)),c['hi'],.9)
    if ticks:                                                                       # small gathers at the seam
        g=P.Gather(seed,ticks,0,1,gap=.4,late=0,sharp=.5,ends=False);L=.35+.65*np.random.default_rng(seed).random(ticks+3);q=g(U,1.)[1];l=L[np.searchsorted(g.v,U.ravel()).reshape(U.shape)%len(L)]*tl
        im=lay(im,ss(.42,.80,q)*(1-ss(.15,1.,Vv/l)),c['dp'],.62);im=lay(im,ss(.15,.5,q)*(1-ss(.1,1.,Vv/(l*1.3))),c['sh'],.6)
    CAN.setdefault(name,[]).append(((x0-5,y0-5),np.clip(im,0,1)))
fld=lambda k:(lambda u,v:P.G[k](P.ufi(u,P.KU.get(k,0.)),v))
def blouse_art(r):
    x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#f3e4ea','#fffaf2'));soft(f'M{x0+w*.40} {y0-9}H{x0+w*.62}V{y1+9}H{x0+w*.40}Z','#e2cbdc',30,.9)
    for i in range(6):xx=x0+w*(.045+.03*i);path(f'M{xx:.1f} {y0}V{y1}',st='#dcc6da',w=2.2,op=.8);path(f'M{xx+3:.1f} {y0}V{y1}',st='#ffffff',w=2.2)
    for i in range(7):xx=x0+w*(.70+.05*i);soft(blade((xx,y0-5),(xx+6,y0+h*.8),16),'#dfc9dc',4,.7)
    end()
def collar_art(r):
    x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#fffdf8','#f3e2e8'));gc=np.cumsum(np.random.default_rng(4).uniform(.7,1.4,27));gc=gc/gc[-1]
    for q in gc:xx=x0+q*w;path(f'M{xx} {y0-5}V{y1+5}',st='#e0ccdd',w=2.2);path(f'M{xx+3} {y0-5}V{y1+5}',st='#ffffff',w=2.5)
    end()
def gem_art(r):
    cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2;q=(r[2]-r[0])/180;begin(r,'#2f49b4');O.append(f'<g transform="translate({cx} {cy}) scale({q})"><circle r="92" fill="url(#sap)"/>')
    for i in range(8):a=i*math.pi/4+.39;path(f'M0 0L{88*math.cos(a):.1f} {88*math.sin(a):.1f}L{88*math.cos(a+.785):.1f} {88*math.sin(a+.785):.1f}Z','#ffffff' if i%2 else '#1b2f95',op=.16)
    path('M-50 -22Q-40 -62 4 -62Q-24 -44 -32 -10Z','#ffffff',op=.95);O.append('<circle cx="32" cy="38" r="10" fill="#d6ecff"/></g>');end()
def rribbon_art(r):
    x0,y0,x1,y1=r;begin(r,grad('#fbc9d2','#e98fa8'));path(f'M{x0} {y0+5}H{x1}',st='#ffe9e4',w=3);path(f'M{x0} {y1-4}H{x1}',st='#ffe0df',w=2,op=.8)
    for i in range(16):soft(blade((x0+(i+.5)*26+(i*7)%11,y0-3),(x0+(i+.3)*26,y1+3),8),'#d9768f',2,.55)
    end()
def tights_art(r):
    c=SC.num('TIGHTS','colour',None)
    if c:begin(r,c);end();return
    begin(r,'#fbf5f4');f=H+'/'+'../body'+'/tex/tights_swatch.png';O.append(f'<image x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(open(f,"rb").read()).decode()}"/>');end()
def ribbon_art(r):
    x0,y0,x1,y1=r;begin(r,grad('#ffffff','#d2cdec'));path(f'M{x0} {y0+9}H{x1}M{x0} {y1-9}H{x1}',st='#ffffff',w=4)
    for i in range(18):soft(blade((x0+(i+.5)*35,y0-3),(x0+(i+.3)*35,y1+3),11),DEEP,3,.5)
    end()
def shoe_art(r):
    x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#e9e5f8','#b0a7de',mid=(.5,'#d6d0f0')))
    soft(D.cr([U(-.1,.16),U(.10,.20),U(.34,.32),U(.62,.34),U(1.05,.26),U(1.05,.44),U(.6,.54),U(.30,.54),U(.10,.50),U(-.1,.46)],True),HI,20,.9)
    soft(f"M{x0-90} {y1-110}H{x1+90}V{y1+90}H{x0-90}Z",'#9d95d2',20,.6);None
    path(f'M{x0-5} {y0+44}H{x1+5}',st='#b3acdd',w=3,ex='stroke-dasharray="9 7"')
    soft(D.cr([U(-.06,.40),U(.05,.40),U(.10,.49),U(.05,.58),U(-.06,.58)],True),'#ffffff',3,1);soft(D.cr([U(.145,.44),U(.165,.44),U(.18,.50),U(.165,.56),U(.145,.52)],True),'#ffffff',2,.9);end()
def sole_art(r):
    begin(r,grad('#d9d5f0','#a59dd6'));end()
def border(r):
    """moon phases, few and bold: crescent, half, full, half, crescent, star. Light gold on ivory between two gold lines, readable when tiny"""
    x0,y0,x1,y1=r;h=y1-y0;cy=(y0+y1)/2;begin(r,'#fff9ee');path(f'M{x0} {y0+6}H{x1}',st=GO,w=15);path(f'M{x0} {y0+3}H{x1}',st=GL,w=4);path(f'M{x0} {y1-8}H{x1}',st=GO,w=18);path(f'M{x0} {y1-12}H{x1}',st=GL,w=4)
    ph=[.25,.5,1,-.5,-.25];n=10;s=(x1-x0)/n
    for i in range(n):
        x=x0+(i+.5)*s;q=ph[i%5]
        if q is None:star(x,cy,27,'#f2c368',st='none',k=.46)
        elif q==1:O.append(f'<circle cx="{x}" cy="{cy}" r="33" fill="#f2c368"/><circle cx="{x-5}" cy="{cy-5}" r="22" fill="#ffe7a6"/>')
        else:moon(x,cy,32,q,0,'#f0bf62')
        star(x+s/2,cy,13,'#f3c873',st='none',k=.44)
    end()
HI,MID,SHD,DEEP='#ffffff','#f1eefb','#d3cdee','#b1a8de'
exec(open(H+'/bowset.py').read())
def render(f,name,bg):
    CAN.setdefault(name,[]);os.makedirs(H+'/work',exist_ok=True);os.makedirs(H+'/tex',exist_ok=True);O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}{"".join(O)}</svg>';p=f'{H}/work/{name}.svg';open(p,'w').write(s);q=f'{H}/work/{name}_ink.png';subprocess.check_call(['node',H+'/svg2png.mjs',p,q,'2048','2048'])
    im=np.ones((2048,2048,3))*hx(bg);rng=np.random.default_rng(1)
    for (x,y),a in CAN[name]:
        X0,Y0=max(x,0),max(y,0);b=a[Y0-y:,X0-x:];b=b[:2048-Y0,:2048-X0];im[Y0:Y0+b.shape[0],X0:X0+b.shape[1]]=b
    k=np.asarray(Image.open(q).convert('RGBA'),float)/255;im=im*(1-k[...,3:])+k[...,:3]*k[...,3:];
    if name=='gown_main':g=(im@[.3,.59,.11])[...,None];im=g*(1+.75*(im/np.maximum(g,1e-3)-1))*[1.012,.994,1.0];im=1-(1-im.clip(0,1))*.84          # shading nearly neutral: every dress colour stays clean
    Image.fromarray((im*255+.5).clip(0,255).astype('u1')).save(f'{H}/tex/{name}.png',optimize=True)
