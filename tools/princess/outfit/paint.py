"""Textures of the outfit. Cloth shading is computed from the same fold fields that shape the mesh (numpy); borders, stars,
seams and bows are vector drawings rasterised by the browser and laid on top. Writes tex/*.png"""
import sys,os,base64,subprocess,numpy as np,math
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/design']
import draw as D,pattern as P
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
    CAN[name].append(((x0-5,y0-5),np.clip(im,0,1)))
fld=lambda k:(lambda u,v:P.G[k](P.ufi(u,P.KU.get(k,0.)),v))
def trim():
    R=P.R;CAN['gown_trim']=[]
    F=lambda k,c,**q:field('gown_trim',R[k],fld(k),c,**q)
    F('tier1',CR,ticks=64,tl=.34,delta=.004,blur=2.2);F('tier2',RO,ticks=70,tl=.3,delta=.003,blur=1.8)
    F('yokeA',IV,ticks=70,tl=.5,delta=.003,blur=1.2);F('yokeB',IV|dict(hem='#fdeae6'),delta=.003,blur=1.2)
    F('frill',IV,ticks=34,tl=.4,delta=.006);F('wrist',IV,ticks=24,tl=.4,delta=.006);F('neckfrill',IV,delta=.004)
    field('gown_trim',R['puff'],lambda u,v:P.puff(P.ufi(u,0),v),IV|dict(top='#fff8f0',mid='#fffbf4',hem='#fdeeea'),delta=.006,blur=2.,core=.9)
    X=lambda k,u:R[k][0]+u*(R[k][2]-R[k][0])
    # tier 1: a drift of small gold stars, one larger star on every wide fold
    r=R['tier1'];begin(r);g=P.G['tier1'];rng=np.random.default_rng(8)
    path(f'M{r[0]-9} {r[3]-20}H{r[2]+9}',st=GO,w=5);path(f'M{r[0]-9} {r[3]-9}H{r[2]+9}',st='#fffdf8',w=9);path(f'M{r[0]-9} {r[3]-34}H{r[2]+9}',st=GO,w=1.8,op=.8)
    for i in range(g.n+1):
        p=(g.v[i]+g.v[i+1])/2;k=(1+P.KU['tier1']*math.cos(p));x=X('tier1',P.uf(p,P.KU['tier1']));wd=(g.v[i+1]-g.v[i])
        if abs(p)>2.3:continue
        ky=1.05/k
        if wd>.24:star(x,r[3]-74,15*k,GO,st='none',ky=ky)
        for q in range(3 if wd>.24 else 2):star(x+rng.uniform(-.3,.3)*wd*2048/2/PI*k,r[3]-130-rng.uniform(40,90)*q-rng.uniform(0,40),(6.5-q)*k,GO,st='none',k=.42,ky=ky)
    end()
    r=R['tier2'];begin(r);path(f'M{r[0]-9} {r[3]-7}H{r[2]+9}',st='#fff8f4',w=12);path(f'M{r[0]-9} {r[3]-17}H{r[2]+9}',st='#e99bb2',w=1.8);path(f'M{r[0]-9} {r[3]-30}H{r[2]+9}',st='#fff1ef',w=3,ex='stroke-dasharray="2 9"');end()
    r=R['yokeA'];begin(r);path(f'M{r[0]-9} {r[3]-9}H{r[2]+9}',st=GO,w=3.6);end()
    r=R['yokeB'];begin(r);path(f'M{r[0]-9} {r[3]-6}H{r[2]+9}',st='#eda4b8',w=6);end()
    for k in('frill','wrist'):r=R[k];begin(r);path(f'M{r[0]-9} {r[3]-6}H{r[2]+9}',st='#eda4b8',w=6);end()
    r=R['puff'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r);U=lambda u,v:(x0+u*w,y0+v*h)                 # x: .5 outer side, 0 and 1 under the arm
    for m in(0,1):soft(D.cr([U(m-.20,-.05),U(m-.15,.3),U(m-.17,.7),U(m-.22,1.05),U(m+.22,1.05),U(m+.17,.7),U(m+.15,.3),U(m+.20,-.05)],True),'#e3cfe0',30,.75)
    soft(f'M{x0-20} {y0+h*.80}H{x1+20}V{y1+20}H{x0-20}Z','#f6cfd6',20,.55);end()
    # blouse: pin tucks beside a small placket
    r=R['blouse'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#f3e4ea','#fffaf2'));soft(f'M{x0+w*.40} {y0-9}H{x0+w*.62}V{y1+9}H{x0+w*.40}Z','#e2cbdc',30,.9)
    for i in range(6):xx=x0+w*(.045+.03*i);path(f'M{xx:.1f} {y0}V{y1}',st='#dcc6da',w=2.2,op=.8);path(f'M{xx+3:.1f} {y0}V{y1}',st='#ffffff',w=2.2)
    for i in range(7):xx=x0+w*(.70+.05*i);soft(blade((xx,y0-5),(xx+6,y0+h*.8),16),'#dfc9dc',4,.7)
    end()
    r=R['collar'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#fffdf8','#f3e2e8'));gc=np.cumsum(np.random.default_rng(4).uniform(.7,1.4,27));gc=gc/gc[-1]
    for q in gc:xx=x0+q*w;path(f'M{xx} {y0-5}V{y1+5}',st='#e0ccdd',w=2.2);path(f'M{xx+3} {y0-5}V{y1+5}',st='#ffffff',w=2.5)
    end()
    r=R['gem'];cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2;q=(r[2]-r[0])/180;begin(r,'#2f49b4');O.append(f'<g transform="translate({cx} {cy}) scale({q})"><circle r="92" fill="url(#sap)"/>')
    for i in range(8):a=i*math.pi/4+.39;path(f'M0 0L{88*math.cos(a):.1f} {88*math.sin(a):.1f}L{88*math.cos(a+.785):.1f} {88*math.sin(a+.785):.1f}Z','#ffffff' if i%2 else '#1b2f95',op=.16)
    path('M-50 -22Q-40 -62 4 -62Q-24 -44 -32 -10Z','#ffffff',op=.95);O.append('<circle cx="32" cy="38" r="10" fill="#d6ecff"/></g>');end()
    begin(R['gold'],GO);end();begin(R['ivory'],'#fff8ec');end()
    r=R['goldband'];begin(r,'#efc067');x0,y0,x1,y1=r;path(f'M{x0} {y0+7}H{x1}',st='#fff3c8',w=6);path(f'M{x0} {y1-2}H{x1}',st='#cf9140',w=5);end()
    bowset(R,'#fffdf7','#f0dfe6','#dcc2d4','#bf9fbe',('#fffaf2','#f6e8e8'),GO,True)
    rs={k[1:]:v for k,v in R.items() if k in('rloop','rtail','rknot')};bowset(rs,'#ffe3e4','#ee9db2','#d9768f','#b85277',('#f8bcc8','#f09db1'),'#ffe9e4',True)
    r=R['rribbon'];x0,y0,x1,y1=r;begin(r,grad('#fbc9d2','#e98fa8'));path(f'M{x0} {y0+5}H{x1}',st='#ffe9e4',w=3);path(f'M{x0} {y1-4}H{x1}',st='#ffe0df',w=2,op=.8)
    for i in range(16):soft(blade((x0+(i+.5)*26+(i*7)%11,y0-3),(x0+(i+.3)*26,y1+3),8),'#d9768f',2,.55)
    end()
    r=R['tights'];begin(r,'#fbf5f4');f=H+'/'+'../body'+'/tex/tights_swatch.png';O.append(f'<image x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(open(f,"rb").read()).decode()}"/>');end()
    border(R['border'])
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
def main_():
    M=P.M;CAN['gown_main']=[]
    for k,sd in(('over_l',13),('over_r',17)):
        r=M[k];field('gown_main',r,lambda u,v,k=k:P.G[k](u,v),MN,ticks=46,tl=.30,delta=.006,blur=2.6,seed=sd)
        x0,y0,x1,y1=r;begin(r);w,h=x1-x0,y1-y0;X=lambda u:x0+u*w;Y=lambda v:y0+v*h
        soft(f"M{x0-90} {Y(.80)}H{x1+90}V{y1+60}H{x0-90}Z",'#c3bbee',20,.30)                                     # shade above the border
        rng=np.random.default_rng(sd)
        def cons(u0,v0,pts,links):
            q=[(X(u0)+x,Y(v0)+y*.84) for x,y,_ in pts]
            for i,j in links:path('M%.1f %.1fL%.1f %.1f'%(*q[i],*q[j]),st='#ffffff',w=2.4,op=.8,ex='stroke-dasharray="6 6"')
            for (x,y),(_,_,z) in zip(q,pts):star(x,y,z*1.15,'#ffffff',st='none',k=.42,ky=.84)
        A=[(0,0,11),(34,-46,8),(70,-16,14),(58,40,9),(104,58,11)];B=[(-20,30,12),(18,-14,8),(60,0,10),(78,-52,15),(112,-86,8)];L=[(0,1),(1,2),(2,3),(3,4)]
        cons(.34,.52,A if k=='over_l' else B,L);cons(.60,.66,B if k=='over_l' else A,L);cons(.84,.50,A if k=='over_l' else B,L)
        for i in range(26):star(X(rng.uniform(.25,.98)),Y(rng.uniform(.30,.80)),rng.uniform(3.5,6.5),'#ffffff',st='none',k=.4,ky=.84)
        end()
    bodice(M['bodice']);bowset(M,HI,SHD,DEEP,'#9a92cf',('#f7f5fe','#dcd7f1'),HI)
    r=M['ribbon'];x0,y0,x1,y1=r;begin(r,grad('#ffffff','#d2cdec'));path(f'M{x0} {y0+9}H{x1}M{x0} {y1-9}H{x1}',st='#ffffff',w=4)
    for i in range(18):soft(blade((x0+(i+.5)*35,y0-3),(x0+(i+.3)*35,y1+3),11),DEEP,3,.5)
    end()
    # shoe: u toe 0 .. heel 1, v throat 0 .. sole 1; soft leather with one gloss spot on the toe
    r=M['shoe'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#e9e5f8','#b0a7de',mid=(.5,'#d6d0f0')))
    soft(D.cr([U(-.1,.16),U(.10,.20),U(.34,.32),U(.62,.34),U(1.05,.26),U(1.05,.44),U(.6,.54),U(.30,.54),U(.10,.50),U(-.1,.46)],True),HI,20,.9)
    soft(f"M{x0-90} {y1-110}H{x1+90}V{y1+90}H{x0-90}Z",'#9d95d2',20,.6);None
    path(f'M{x0-5} {y0+44}H{x1+5}',st='#b3acdd',w=3,ex='stroke-dasharray="9 7"')
    soft(D.cr([U(-.06,.40),U(.05,.40),U(.10,.49),U(.05,.58),U(-.06,.58)],True),'#ffffff',3,1);soft(D.cr([U(.145,.44),U(.165,.44),U(.18,.50),U(.165,.56),U(.145,.52)],True),'#ffffff',2,.9);end()
    r=M['sole'];begin(r,grad('#d9d5f0','#a59dd6'));end()
def bodice(r):
    x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;Y=lambda z:y0+(P.ZBT-z)/(P.ZBT-P.ZBB)*h;X=lambda p:x0+p/PI*w;begin(r,grad('#fbfaff','#eeebf9'))
    soft(D.cr([(X(.10),Y(1.155)),(X(.55),Y(1.168)),(X(.78),Y(1.125)),(X(.55),Y(1.085)),(X(.22),Y(1.10))],True),HI,20,1)
    soft(D.cr([(X(.02),Y(1.075)),(X(.45),Y(1.08)),(X(.95),Y(1.06)),(X(.80),Y(1.01)),(X(.3),Y(.985)),(X(.02),Y(1.0))],True),SHD,30,.45)       # the waist turns away from the light
    soft(f'M{X(1.02)} {Y(1.21)}H{X(1.85)}L{X(1.7)} {Y(.92)}H{X(1.12)}Z','#c6bfe8',30,.7)
    for p,q in((.50,.33),(1.14,.98),(2.45,2.62)):                                                            # panel seams: a soft roll either side of a fine line
        c=D.cr([(X(p),Y(1.19)),(X(p+.02),Y(1.11)),(X(q+.02),Y(1.03)),(X(q-.03),Y(.93))]);path(c,st=DEEP,w=30,op=.42,ex='transform="translate(8 0)" filter="url(#b10)"');path(c,st='#9f96d2',w=2.6,op=.85);path(c,st=HI,w=9,op=.75,ex='transform="translate(-9 0)" filter="url(#b3)"')
    rng=np.random.default_rng(12)
    for p,z,l,t in((.58,1.052,.42,.016),(.66,1.032,.42,.006),(.60,1.014,.36,-.010),(1.9,1.050,.45,-.012),(1.95,1.028,.42,-.006),(.52,1.074,.30,.018),(1.22,1.085,.34,.014),(1.2,1.045,.5,.004)):    # small pulls at the waist
        soft(blade((X(p),Y(z+t)),(X(p+l),Y(z)),17,9),'#b5ace0',6,.75);soft(blade((X(p)+6,Y(z+t)-13),(X(p+l),Y(z)-15),10,9),HI,4,.7)
    for z in(1.148,1.130):pass
    path(f'M{X(0)} {y0}V{y1}',st='#9188c8',w=5);soft(f'M{X(.0)} {y0}H{X(.05)}V{y1}H{X(.0)}Z',SHD,4,.9);path(f'M{X(.085)} {y0}V{y1}',st='#ada5da',w=2.4,ex='stroke-dasharray="9 7"')
    for px,pz,pr in((.27,1.020,8),(.33,1.055,11),(.24,1.092,7),(.30,1.130,9),(.80,1.135,8),(.74,1.10,6),(1.35,1.12,8),(1.5,1.06,7),(2.2,1.11,8),(2.25,1.06,6)):star(X(px),Y(pz),pr*1.9,'#ffffff',st='none',k=.42,ky=.46)
    for i in range(7):                                                                                     # back lacing
        z0,z1=1.140-i*.021,1.119-i*.021;path(f'M{X(2.90)} {Y(z0)}L{X(P.PI)} {Y((z0+z1)/2)}L{X(2.90)} {Y(z1)}',st='#a59cd6',w=15,op=.8);path(f'M{X(2.90)} {Y(z0)}L{X(P.PI)} {Y((z0+z1)/2)}L{X(2.90)} {Y(z1)}',st='#ffffff',w=10)
    path(f'M{X(2.90)} {y0}V{y1}',st='#a59cd6',w=5)
    p=np.linspace(0,PI,160);top=[(X(a),Y(P.iZ(P.bodtop(a))-.0125)) for a in p];path('M'+'L'.join('%.1f %.1f'%tuple(q) for q in top),st=HI,w=4.5,ex='stroke-dasharray="1 11"');path('M'+'L'.join('%.1f %.1f'%(a,b+13) for a,b in top),st=DEEP,w=14,op=.45,ex='filter="url(#b6)"')
    end()
def render(f,name,bg):
    O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}{"".join(O)}</svg>';p=f'{H}/work/{name}.svg';open(p,'w').write(s);q=f'{H}/work/{name}_ink.png';subprocess.check_call(['node',H+'/svg2png.mjs',p,q,'2048','2048'])
    im=np.ones((2048,2048,3))*hx(bg);rng=np.random.default_rng(1)
    for (x,y),a in CAN[name]:
        X0,Y0=max(x,0),max(y,0);b=a[Y0-y:,X0-x:];b=b[:2048-Y0,:2048-X0];im[Y0:Y0+b.shape[0],X0:X0+b.shape[1]]=b
    k=np.asarray(Image.open(q).convert('RGBA'),float)/255;im=im*(1-k[...,3:])+k[...,:3]*k[...,3:];
    if name=='gown_main':g=(im@[.3,.59,.11])[...,None];im=g*(1+.75*(im/np.maximum(g,1e-3)-1))*[1.012,.994,1.0];im=1-(1-im.clip(0,1))*.84          # shading nearly neutral: every dress colour stays clean
    Image.fromarray((im*255+.5).clip(0,255).astype('u1')).save(f'{H}/tex/{name}.png',optimize=True)
if __name__=='__main__':
    render(trim,'gown_trim','#f8efee');render(main_,'gown_main','#e9e7f6')
