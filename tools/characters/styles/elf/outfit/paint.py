"""Textures of the outfit. Fold shading is computed from the fold fields that also shape the mesh; embroidery, seams and trims are vector
drawings laid on top. The one motif is a willow twig: slender leaves in pairs on a bending stem. Writes tex/*.png"""
import sys,os,base64,subprocess,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/design']
import draw as D,pattern as P
from PIL import Image
from scipy.ndimage import gaussian_filter as GF
from draw import path,soft,grad,clip,end,blade,O
PI=np.pi;ss=P.ss
DEF='<defs>'+''.join(f'<filter id="b{b}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in(1,2,3,4,6,8,10,14,20,30))+'</defs>'
hx=lambda h:np.array([int(h[i:i+2],16)/255. for i in(1,3,5)])
GO,GL,GD='#e6bb62','#fff0c0','#c9933f'
IV=dict(top='#f3eef4',mid='#fffdf7',hem='#fbfaf3',sh='#dbe2f0',dp='#b4c2de',hi='#ffffff')
SK=dict(top='#e3e6f2',mid='#fffcf4',hem='#f2f7f3',sh='#d3dff0',dp='#a3b9dc',hi='#ffffff')
MN=dict(top='#dfeaf0',mid='#f6fafa',hem='#d9e6ee',sh='#a6b9da',dp='#7488bb',hi='#ffffff')            # neutral main cloth, multiplied by the dress colour
CP=dict(top='#c5d3e2',mid='#b4c4da',hem='#9db0cf',sh='#8396bf',dp='#5f72a6',hi='#d9e4ee')            # the cape: the same dye, deeper
CAN={}
def field(name,r,fn,c,blur=1.6,core=1.):
    """fn(u,v) -> (relief, valley depth): soft-edged shade, darker heart, thin crease, light on the crests"""
    x0,y0,x1,y1=r;w,h=x1-x0+10,y1-y0+10;u=((np.arange(w)-5+.5)/(x1-x0)).clip(0,1);v=((np.arange(h)-5+.5)/(y1-y0)).clip(0,1);U,Vv=np.meshgrid(u,v)
    rel,dip=fn(U,Vv);f=Vv[...,None];im=hx(c['top'])*(1-ss(0,.42,f))+hx(c['mid'])*ss(0,.42,f);im=im*(1-ss(.5,1,f))+hx(c['hem'])*ss(.5,1,f)
    def lay(im,m,col,o=1.):m=(GF(m,blur)*o)[...,None];return im*(1-m)+hx(col)*m
    im=lay(im,ss(.14,.46,dip),c['sh'],.85);im=lay(im,ss(.52,.84,dip),c['dp'],.75*core);im=lay(im,ss(.88,.985,dip),c['dp'],.75*core)
    im=lay(im,ss(.95,1.25,rel)*(1-ss(.02,.16,dip))*ss(.08,.3,Vv)*(1-ss(.8,1.,Vv)),c['hi'],.9);CAN[name].append(((x0-5,y0-5),np.clip(im,0,1)))
def begin(r,f=None,pad=5):
    x0,y0,x1,y1=r;d=f'M{x0-pad} {y0-pad}H{x1+pad}V{y1+pad}H{x0-pad}Z';clip(d)
    if f:path(d,f)
def leaf(x,y,L,w,a,f,rib=None,op=1.,bend=.12,kx=1.,ky=1.):
    """slender willow leaf from its stalk (x,y) in direction a; kx, ky undo the stretch of the texture"""
    c,s=math.cos(a),math.sin(a);T=lambda u,v:(x+(u*c-v*s)*kx,y+(u*s+v*c)*ky);b=bend*L;q=[T(0,0),T(.28*L,-w*.5+b*.5),T(.62*L,-w*.42+b*.9),T(L,b*.55),T(.60*L,w*.48+b*.9),T(.25*L,w*.5+b*.4)]
    d='M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fZ'%(*q[0],*q[1],*q[2],*q[3],*q[4],*q[5],*q[0]);path(d,f,op=op)
    if rib:m=[T(.06*L,b*.1),T(.5*L,b*.85),T(.90*L,b*.62)];path('M%.1f %.1fQ%.1f %.1f %.1f %.1f'%(*m[0],*m[1],*m[2]),st=rib,w=max(1.4,w*.13),op=op)
def twig(pts,n,L,w,f,rib=None,stem=None,sw=3,op=1.,open_=.62,tip=True,kx=1.,ky=1.,taper=.45):
    """willow twig: leaves in alternating pairs along a curve"""
    C=D.sample(pts,200);path('M'+'L'.join('%.1f %.1f'%tuple(p) for p in C),st=stem or f,w=sw,op=op)
    for i in range(n):
        t=.06+.88*i/n;k=int(t*199);d=(C[min(k+2,199)]-C[max(k-2,0)])/[kx,ky];a=math.atan2(d[1],d[0]);s=1 if i%2 else -1;l=L*(1-taper*t);leaf(*C[k],l,w*(1-.3*t),a+s*open_,f,rib,op,-.10*s,kx,ky)
    if tip:d=(C[-1]-C[-4])/[kx,ky];leaf(*C[-1],L*.6,w*.7,math.atan2(d[1],d[0]),f,rib,op,.02,kx,ky)
fld=lambda k:(lambda u,v:P.G[k](P.ufi(u,P.KU.get(k,0.)),v))
def trim():
    R=P.R;CAN['gown_trim']=[];field('gown_trim',R['under'],fld('under'),SK,2.2)
    r=R['under'];begin(r);x0,y0,x1,y1=r;w=x1-x0;ky=1.0
    soft(f'M{x0-20} {y0}H{x1+20}V{y0+230}H{x0-20}Z','#c3cbe2',30,.30)
    path(f'M{x0-9} {y1-9}H{x1+9}',st='#fffefa',w=18);path(f'M{x0-9} {y1-22}H{x1+9}',st=GO,w=6);path(f'M{x0-9} {y1-33}H{x1+9}',st=GO,w=2,op=.8)
    g=P.G['under'];rng=np.random.default_rng(4)
    for i in range(g.n+1):
        p=(g.v[i]+g.v[i+1])/2;x=x0+w*float(P.uf(p,P.KU['under']));kx=(1+P.KU['under']*math.cos(p))*.95;h_=(105,150,88,128)[i%4];b=rng.uniform(-22,22)
        twig([(x,y1-36),(x+b*.5*kx,y1-36-h_*.5),(x+b*kx,y1-36-h_)],6,40,11,GO,GD,sw=2.6,kx=kx,op=.95)
    end()
    # sleeve: u around the arm (0 and 1 under it), v from the shoulder to the cuff
    r=R['sleeve'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#eef0f7','#fffdf8'))
    for m in(0,1):soft(D.cr([U(m-.16,-.05),U(m-.13,.3),U(m-.15,.7),U(m-.17,1.05),U(m+.17,1.05),U(m+.15,.7),U(m+.13,.3),U(m+.16,-.05)],True),'#cfd8eb',30,.85)
    for u,v,l,t in((.08,.46,.30,-.05),(.12,.52,.34,-.01),(.10,.58,.26,.05),(.95,.47,-.30,-.05),(.90,.53,-.34,0),(.93,.59,-.24,.05),(.2,.10,.16,.10),(.5,.06,.02,.14),(.75,.09,-.14,.11),(.35,.07,.05,.13)):
        soft(blade(U(u+l,v+t),U(u,v),15,7),'#bac7e2',4,.75);soft(blade((U(u+l,v+t)[0],U(u+l,v+t)[1]-14),(U(u,v)[0],U(u,v)[1]-15),11,7),'#ffffff',4,.9)
    for u in(.22,.40,.62,.80):soft(blade(U(u,1.02),U(u+.02,.74),15,5),'#c3cfe6',4,.7)
    end()
    field('gown_trim',R['cuff'],lambda u,v:P.G['cuff'](P.ufi(u,0),v),IV,1.6)
    r=R['collar'];x0,y0,x1,y1=r;begin(r,grad('#ffffff','#e6eaf4'));n=14
    for i in range(n):x=x0+(i+.5)*(x1-x0)/n;leaf(x,y1-12,(y1-y0)*.78,24,-PI/2,GO,GD,1,.0)
    path(f'M{x0-5} {y0+6}H{x1+5}',st=GO,w=9);path(f'M{x0-5} {y0+3}H{x1+5}',st=GL,w=3);end()
    # front panel: u across (.5 centre), v from the collar to the point
    r=R['plastron'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#f4f2f8','#fffdf6'));U=lambda u,v:(x0+u*w,y0+v*h)
    soft(f'M{x0} {y0-9}H{x1}V{y0+h*.10}H{x0}Z','#cdd5e8',20,.8);cx=(x0+x1)/2
    path(f'M{cx} {y0+h*.10}V{y0+h*.93}',st=GD,w=5)
    for i in range(9):
        v=.14+.085*i;L=(150,176,186,180,164,142,118,92,66)[i]
        for s in(1,-1):leaf(cx,y0+h*(v+.02),L*.86,27-1.3*i,-PI/2+s*(.95-.03*i) if 0 else (PI/2+s*(-1.05+.02*i)),GO,GL,1,.10*s)
    end()
    r=R['lining'];begin(r,grad('#dbe7ee','#f4f8f6'));x0,y0,x1,y1=r
    for i in range(7):soft(blade((x0+(i+.4)*112,y0-5),(x0+(i+.5)*112+(i*37)%30-15,y1+5),44),'#bccbdf',10,.7)
    end()
    for k,n in(('border',16),('capeborder',13)):
        x0,y0,x1,y1=R[k];h=y1-y0;cy=(y0+y1)/2;begin(R[k],'#fffdf6');s=(x1-x0)/n
        for i in range(-1,n+1):                                              # a running twig; both ends meet, so it tiles
            x=x0+i*s;a=1 if i%2 else -1;path(f'M{x:.1f} {cy+a*h*.07:.1f}C{x+s*.35:.1f} {cy+a*h*.16:.1f} {x+s*.65:.1f} {cy-a*h*.16:.1f} {x+s:.1f} {cy-a*h*.07:.1f}',st=GD,w=h*.034)
            leaf(x+s*.05,cy+a*h*.08,s*1.02,h*.20,a*.34,GO,GL,1,-.10*a);leaf(x+s*.30,cy,s*.86,h*.17,-a*.50,GO,GL,1,.12*a)
        path(f'M{x0-9} {y0+h*.05}H{x1+9}M{x0-9} {y1-h*.05}H{x1+9}',st=GO,w=h*.115);path(f'M{x0-9} {y0+h*.03}H{x1+9}M{x0-9} {y1-h*.08}H{x1+9}',st=GL,w=h*.03);end()
    r=R['goldband'];x0,y0,x1,y1=r;begin(r,'#edc26c');path(f'M{x0} {y0+7}H{x1}',st='#fff3c8',w=6);path(f'M{x0} {y1-2}H{x1}',st='#c9933f',w=5);end()
    r=R['belt'];x0,y0,x1,y1=r;begin(r,grad('#fdfbf4','#e2e3ee'));path(f'M{x0} {y0+7}H{x1}M{x0} {y1-7}H{x1}',st=GO,w=13);path(f'M{x0} {y0+4}H{x1}M{x0} {y1-10}H{x1}',st=GL,w=4)
    for i in range(34):x=x0+(i+.5)*(x1-x0)/34;leaf(x-26,(y0+y1)/2,54,15,0,GO,GD,1,.0)
    end()
    begin(R['gold'],GO);end();begin(R['ivory'],'#eef2f4');end()
    r=R['gem'];x0,y0,x1,y1=r;cx,cy=(x0+x1)/2,(y0+y1)/2;begin(r,grad('#4fc9c9','#1d6f8f'));soft(D.cr([(cx-50,cy-20),(cx-10,cy-58),(cx+30,cy-50),(cx-10,cy-24),(cx-40,cy+10)],True),'#ffffff',3,.95);soft(D.cr([(cx-30,cy+40),(cx+20,cy+56),(cx+52,cy+10),(cx+20,cy+30)],True),'#b9fff0',6,.9);end()
    r=R['tights'];begin(r,'#fdf7ea');end()
HI,SHD,DEEP='#ffffff','#bccbe2','#8a9ec8'
def main_():
    M=P.M;CAN['gown_main']=[];field('gown_main',M['tunic'],fld('tunic'),MN,2.6);r=M['tunic'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r)
    X=lambda p:x0+w*float(P.uf(p,P.KU['tunic']));Y=lambda z:y0+(P.ZT0-z)/(P.ZT0-P.ZT1)*h
    soft(f'M{x0-20} {y0-20}H{x1+20}V{y0+46}H{x0-20}Z','#8ea2cc',14,.75)                       # under the belt
    for p0,z,d in((0,.93,1),(PI,.93,1),(-PI,.93,1)):                         # one tall twig on each panel, tone on tone
        kx=(1+P.KU['tunic']*math.cos(p0));
        for s in(1,-1):twig([(X(p0)+s*40*kx,Y(.47)),(X(p0)+s*100*kx,Y(.60)),(X(p0)+s*120*kx,Y(.74)),(X(p0)+s*92*kx,Y(.88))],11,86,22,'#ffffff','#b9c9e0','#ffffff',4,.80,kx=kx)
    rng=np.random.default_rng(3)
    for i in range(26):
        p=rng.uniform(.5,2.7)*(1 if i%2 else -1);leaf(X(p),Y(rng.uniform(.70,.93)),rng.uniform(26,40),10,rng.uniform(.5,2.4),'#ffffff',None,.7)
    end()
    field('gown_main',M['cape'],lambda u,v:P.G['cape'](u,v),CP,4.);r=M['cape'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r)
    for u,v0,v1,b in((.20,.86,.34,26),(.44,.84,.40,-24),(.66,.90,.42,22),(.86,.84,.46,-20)):twig([(x0+u*w,y0+v0*h),(x0+u*w+b,y0+(v0+v1)/2*h),(x0+u*w-b*.4,y0+v1*h)],10,74,20,'#e4edf4','#a9bbd6','#e4edf4',3.4,.72)
    soft(f'M{x0-20} {y0-20}H{x1+20}V{y0+60}H{x0-20}Z','#e6eef4',20,.5);end()
    r=M['bodice'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;X=lambda p:x0+(p/(2*PI)+.5)*w;Y=lambda v:y0+v*h;begin(r,grad('#f4f8fa','#dde8ee'))
    for s in(1,-1):
        soft(D.cr([(X(s*.35),Y(.30)),(X(s*.9),Y(.26)),(X(s*1.0),Y(.42)),(X(s*.6),Y(.52)),(X(s*.3),Y(.46))],True),HI,20,.95)
        soft(f'M{X(s*1.15)} {Y(.25)}L{X(s*1.95)} {Y(.25)}L{X(s*1.8)} {Y(1.02)}L{X(s*1.2)} {Y(1.02)}Z','#a9bcdb',20,.75)
        for p,q in((.62,.42),(2.35,2.60)):
            c=D.cr([(X(s*p),Y(.30)),(X(s*(p+.02)),Y(.52)),(X(s*(q+.03)),Y(.78)),(X(s*q),Y(1.02))]);path(c,st=DEEP,w=18,op=.45,ex=f'transform="translate({5*s} 0)" filter="url(#b6)"');path(c,st='#7c90bd',w=2.6,op=.9);path(c,st=HI,w=6,op=.8,ex=f'transform="translate({-6*s} 0)" filter="url(#b3)"')
        for p,v,l,t in((.75,.86,.5,.05),(.8,.80,.45,.03),(.7,.91,.5,.05),(1.3,.72,.4,-.05)):soft(blade((X(s*(p+l)),Y(v-t)),(X(s*p*.8),Y(v)),9,5),'#93a8ce',4,.75)
    soft(f'M{x0-9} {Y(.95)}H{x1+9}V{y1+9}H{x0-9}Z','#8ea2cc',8,.7);end()
    r=M['shoe'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#dfe9f0','#90a5c8',mid=(.5,'#c6d6e4')))
    soft(D.cr([U(-.1,.16),U(.10,.20),U(.34,.32),U(.62,.34),U(1.05,.26),U(1.05,.44),U(.6,.54),U(.30,.54),U(.10,.50),U(-.1,.46)],True),HI,20,.9);soft(D.cr([U(-.06,.40),U(.05,.40),U(.10,.49),U(.05,.58),U(-.06,.58)],True),'#ffffff',3,1);end()
    r=M['sole'];begin(r,grad('#b5c5da','#8499c0'));end()
    r=M['cap'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;cx=(x0+x1)/2;begin(r,grad('#dbe6ee','#f6fafb'));soft(f'M{x0} {y0}H{cx-w*.10}V{y1}H{x0}Z','#b3c4de',20,.7);path(f'M{cx} {y0}V{y1}',st='#8195c0',w=6);path(f'M{cx+7} {y0}V{y1}',st='#ffffff',w=5)
    for i in range(7):
        y=y0+h*(.10+.12*i)
        for s in(1,-1):path(f'M{cx} {y}Q{cx+s*w*.16} {y+h*.03} {cx+s*w*.38} {y+h*.15}',st='#8fa3ca',w=3.2,op=.8)
    end()
    for k in('band','ribbon'):r=M[k];x0,y0,x1,y1=r;begin(r,grad('#ffffff','#c6d4e6'));end()
    bow=dict(loop=M['loop'],tail=M['tail'],knot=M['knot'])
    for k,r in bow.items():begin(r,grad('#f6fafc','#b9c9e0'));end()
def render(f,name,bg):
    O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}{"".join(O)}</svg>';p=f'{H}/work/{name}.svg';open(p,'w').write(s);q=f'{H}/work/{name}_ink.png';subprocess.check_call(['node',H+'/svg2png.mjs',p,q,'2048','2048'])
    im=np.ones((2048,2048,3))*hx(bg)
    for (x,y),a in CAN[name]:X0,Y0=max(x,0),max(y,0);b=a[Y0-y:,X0-x:];b=b[:2048-Y0,:2048-X0];im[Y0:Y0+b.shape[0],X0:X0+b.shape[1]]=b
    k=np.asarray(Image.open(q).convert('RGBA'),float)/255;im=im*(1-k[...,3:])+k[...,:3]*k[...,3:]
    if name=='gown_main':g=(im@[.3,.59,.11])[...,None];im=(g*(1+.55*(im/np.maximum(g,1e-3)-1))).clip(0,1)           # shading stays nearly neutral: every dress colour stays clean
    Image.fromarray((im*255+.5).clip(0,255).astype('u1')).save(f'{H}/tex/{name}.png',optimize=True)
if __name__=='__main__':
    os.makedirs(H+'/tex',exist_ok=True);os.makedirs(H+'/work',exist_ok=True);render(trim,'gown_trim','#f6f5f2');render(main_,'gown_main','#e6eef2')
