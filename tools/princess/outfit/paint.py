"""Textures of the outfit, drawn as vectors and rasterised by the browser. Writes tex/*.png"""
import sys,os,base64,subprocess,numpy as np,math
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/design']
import draw as D,pattern as P
from draw import path,soft,grad,clip,end,blade,moon,O
DEF='<defs>'+''.join(f'<filter id="b{b}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in(1,2,3,4,6,8,10,14,20,30))+'<radialGradient id="sap" cx=".38" cy=".3"><stop offset="0" stop-color="#a9dcff"/><stop offset=".45" stop-color="#4b86ea"/><stop offset="1" stop-color="#2a3fa8"/></radialGradient></defs>'
def rect(r,pad=5):x0,y0,x1,y1=r;return f'M{x0-pad} {y0-pad}H{x1+pad}V{y1+pad}H{x0-pad}Z'
def begin(r,f):d=rect(r);clip(d);path(d,f)
def star(x,y,r,*a,ky=1.,**k):                                                # ky undoes the stretch of the painting on the cloth
    D.star(x,y,r,*a,**k)
    if ky!=1:O[-1]=f'<g transform="translate({x:.1f} {y:.1f}) scale(1 {ky}) translate({-x:.1f} {-y:.1f})">{O[-1]}</g>'
GO,GL='#e7b04a','#ffe9a6'
def ruffle(r,n,top,mid,bot,sh,sh2,edge=(),gather=1.,k=1.,deep=1.):
    """r region; n waves per tile; gathers at the top, open lobes at the hem. Valleys match the mesh."""
    x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad(top,bot,mid=(.5,mid)));W=w/n;vx=lambda i:x0+P.unwarp(i/n,n,k)*w
    rng=np.random.default_rng(int(w+h+n))
    for i in range(-1,n+2):
        a,b=vx(i),vx(i+1);g=b-a
        soft(blade((a+g*.10,y0-h*.1),(a+g*.10,y1+h*.05),g*.55*deep),sh,8 if h>200 else 4,.95)                 # broad shade on the turned side
        soft(blade((b-g*.12,y0-h*.1),(b-g*.06,y1+h*.05),g*.26*deep),sh,6 if h>200 else 3,.8)
        soft(blade((a,y0-h*.1),(a,y1+h*.02),g*.17*deep),sh2,3,.95)                                             # fold core
        path(blade((a+1,y0-4),(a+1,y0+h*.93),g*.055*deep),sh2,op=.85);soft(f'M{a+g*.10:.1f} {y1+6}Q{a+g*.30:.1f} {y1-h*.10:.1f} {a+g*.46:.1f} {y1+6}Z',sh2,3,.45)
        for q,l,o in((.30,.55,.6),(.52,.36,.7),(.72,.62,.55),(.42,.24,.5),(.84,.30,.5)):                          # gathers fading downwards
            l=l*gather*rng.uniform(.75,1.2);xx=a+g*(q+rng.uniform(-.04,.04));soft(f'M{xx-g*.035:.1f} {y0-4}L{xx+g*.035:.1f} {y0-4}Q{xx+g*.02:.1f} {y0+h*l*.5:.1f} {a+g*(.5+(q-.5)*1.25):.1f} {y0+h*l:.1f}Q{xx-g*.03:.1f} {y0+h*l*.5:.1f} {xx-g*.035:.1f} {y0-4}Z',sh2,2 if h>200 else 1,o)
        soft(blade((a+g*.50,y0+h*.30),(a+g*.52,y1+h*.08),g*.22),'#ffffff',6 if h>200 else 3,.85)                     # lit crown of the lobe
    soft(f'M{x0-20} {y0-20}H{x1+20}V{y0+h*.07:.1f}H{x0-20}Z',sh2,8 if h>200 else 4,.65)
    for o,c,t,op in edge:path(f'M{x0-9} {y1-o}H{x1+9}',st=c,w=t,op=op)
def trim():
    R=P.R
    # tier 1: ivory to ice blue with a drift of gold stars, lace-thin gold edge
    r=R['tier1'];ruffle(r,P.WV['tier1'],'#f8f6ff','#eff5ff','#cfe2fc','#d3d7f6','#aab0e6',edge=((15,GO,5,1),(28,'#ffffff',3,.9)),gather=.8,deep=.85)
    n=P.WV['tier1']
    for i in range(n):
        x=(P.unwarp((i+.5)/n,n))*2048;star(x,r[3]-64,17,GO,st='none',ky=.66);star(x-.5,r[3]-64,9,GL,st='none',ky=.66)
        for dx,dy,q in((-62,-118,7.5),(58,-142,6),(4,-196,8.5),(-50,-262,5),(66,-236,4.5),(10,-318,5)):star(x+dx,r[3]+dy,q*1.15,GO,st='none',k=.42,ky=.66)
    end()
    r=R['tier2'];ruffle(r,P.WV['tier2'],'#efe6fb','#fffafc','#fde0ec','#e9d0ea','#c6a9d8',edge=((11,'#f3b9d2',3.5,1),(26,'#ffffff',8,.9),(26,'#eec6dc',1.5,.8)),gather=.6)
    for i in range(0,2048,32):O.append(f'<circle cx="{i+16}" cy="{r[3]-26}" r="2.6" fill="#eab5d0"/>')
    end()
    ruffle(R['yokeA'],P.WV['yokeA'],'#efeafd','#ffffff','#ecebff','#d9d2f4','#afa5e0',edge=((9,GO,4,1),),gather=1.1);end()
    ruffle(R['yokeB'],P.WV['yokeB'],'#e6dcf6','#fffdff','#fdeaf3','#e2cfee','#bda6dc',edge=((8,'#f0bdd6',3,1),),gather=.9);end()
    ruffle(R['frill'],P.WV['frill'],'#ece2f8','#ffffff','#fbe3f0','#dfcfee','#b9a4dc',edge=((9,GO,3.6,1),),gather=1.1);end()
    ruffle(R['wrist'],P.WV['wrist'],'#ece2f8','#ffffff','#fbe3f0','#dfcfee','#b9a4dc',edge=((8,GO,3.2,1),),gather=1.);end()
    ruffle(R['neckfrill'],P.WV['neckfrill'],'#ffffff','#ffffff','#e9e0f6','#dcd0f0','#b7a8de',gather=.9);end()
    # puff sleeve: u around the arm (0 = outer top, .5 = underarm), v shoulder to band
    r=R['puff'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,'#fffdff');U=lambda u,v:(x0+u*w,y0+v*h)
    for m in(-1,0,1):
        soft(D.cr([U(.30+m,-.05),U(.34+m,.3),U(.28+m,.7),U(.24+m,1.05),U(.76+m,1.05),U(.72+m,.7),U(.66+m,.3),U(.70+m,-.05)],True),'#dfd2f3',30,1)
        soft(D.cr([U(.42+m,-.05),U(.42+m,.5),U(.38+m,1.05),U(.62+m,1.05),U(.58+m,.5),U(.58+m,-.05)],True),'#c3b2e6',20,.8)
        soft(f'M{U(m-.02,0)[0]} {U(0,.70)[1]}H{U(m+1.02,0)[0]}V{y1+20}H{U(m-.02,0)[0]}Z','#f6d3e6',20,.75)
    rng=np.random.default_rng(6);N=17
    for i in range(-1,N+1):
        u=(i+rng.uniform(-.25,.25))/N;lt=rng.uniform(.22,.42);lb=rng.uniform(.34,.58);bd=rng.uniform(-16,16)
        soft(blade(U(u+.015,lt),U(u,-.03),w/N*.62,bd),'#cfc0ec',4,.85);path(blade(U(u+.012,lt*.72),U(u,-.02),w/N*.20,bd*.6),'#a897d8',op=.8)
        soft(blade(U(u+rng.uniform(-.02,.02),1-lb),U(u+.01,1.03),w/N*.66,-bd),'#cdb9ea',4,.9);path(blade(U(u+.004,1-lb*.66),U(u+.01,1.02),w/N*.22,-bd*.6),'#a591d6',op=.85)
        soft(blade(U(u+.5/N,1-lb*.7),U(u+.5/N,1.03),w/N*.30),'#ffffff',3,.9)
    for u,v0,v1,b in((.10,.30,.82,26),(.90,.26,.80,-26),(.20,.44,.9,18),(.80,.42,.88,-18),(.0,.35,.66,8)):soft(blade(U(u,v0),U(u*.96+.02,v1),20,b),'#d9ccf0',8,.8)
    for m in(0,1):soft(D.cr([U(m-.10,.36),U(m,.24),U(m+.10,.36),U(m+.08,.58),U(m,.66),U(m-.08,.58)],True),'#ffffff',20,1)
    end()
    # blouse: u = angle from front/pi, v top to bottom; pin tucks beside a small placket
    r=R['blouse'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#efe8fb','#fffdff'));soft(f'M{x0+w*.40} {y0-9}H{x0+w*.62}V{y1+9}H{x0+w*.40}Z','#d5c8ee',30,.9)
    for i in range(6):xx=x0+w*(.045+.03*i);path(f'M{xx:.1f} {y0}V{y1}',st='#cabde6',w=2.2,op=.8);path(f'M{xx+3:.1f} {y0}V{y1}',st='#ffffff',w=2.2)
    for i in range(7):xx=x0+w*(.70+.05*i);soft(blade((xx,y0-5),(xx+6,y0+h*.8),16),'#d3c6ee',4,.7)
    end()
    r=R['collar'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#ffffff','#e6dcf5'))
    for i in range(22):xx=x0+(i+.5)*w/22;path(f'M{xx} {y0-5}V{y1+5}',st='#d8cdef',w=2);path(f'M{xx+3} {y0-5}V{y1+5}',st='#ffffff',w=2.5)
    end()
    r=R['gem'];cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2;begin(r,'#2f49b4');O.append(f'<circle cx="{cx}" cy="{cy}" r="90" fill="url(#sap)"/>')
    for i in range(8):a=i*math.pi/4+.39;path(f'M{cx} {cy}L{cx+88*math.cos(a):.1f} {cy+88*math.sin(a):.1f}L{cx+88*math.cos(a+.785):.1f} {cy+88*math.sin(a+.785):.1f}Z','#ffffff' if i%2 else '#1b2f95',op=.16)
    path(f'M{cx-50} {cy-22}Q{cx-40} {cy-62} {cx+4} {cy-62}Q{cx-24} {cy-44} {cx-32} {cy-10}Z','#ffffff',op=.95);O.append(f'<circle cx="{cx+32}" cy="{cy+38}" r="10" fill="#d6ecff"/>');end()
    begin(R['gold'],GO);end();begin(R['ivory'],'#fffdfb');end()
    r=R['goldband'];begin(r,'#eebc59');x0,y0,x1,y1=r;path(f'M{x0} {y0+10}H{x1}',st='#fff0bd',w=8);path(f'M{x0} {y1-3}H{x1}',st='#c98a35',w=8);end()
    bowset(R,'#ffffff','#e6dcf5','#cdbfe8','#b3a3da',('#ffffff','#eee6f9'),GO,True)
    r=R['tights'];begin(r,'#f7f3fc');O.append(f'<image x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" preserveAspectRatio="none" href="data:image/png;base64,{base64.b64encode(open(H+"/../body/tex/tights_swatch.png","rb").read()).decode()}"/>');end()
    r=R['hairbow'];f=H+'/../hair/tex/accessory_map.png'                        # ribbon swatch of the hair part (left half of its map), same way up
    if os.path.exists(f):
        begin(r,'#d6cff6');O.append(f'<svg x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" viewBox="0 0 256 512" preserveAspectRatio="none"><image width="512" height="512" href="data:image/png;base64,{base64.b64encode(open(f,"rb").read()).decode()}"/></svg>');end()
    # moon-phase border, 20 motifs per tile
    r=R['border'];x0,y0,x1,y1=r;begin(r,'#fffaf4');cy=(y0+y1)/2;path(f'M0 {y0+4}H2048',st=GO,w=17);path(f'M0 {y0+1}H2048',st=GL,w=4);path(f'M0 {y1-5}H2048',st=GO,w=20);path(f'M0 {y1-9}H2048',st=GL,w=4);path(f'M0 {y0+19}H2048',st='#e9dcf3',w=5);path(f'M0 {y1-21}H2048',st='#e9dcf3',w=5)
    ph=[.16,.33,.5,.75,1,-.75,-.5,-.33,-.16,None]
    for i in range(20):
        x=(i+.5)*102.4;q=ph[i%10]
        if q is None:star(x,cy,30,'#dd9c34',st='none');star(x,cy-1,13,GL,st='none')
        else:moon(x,cy,27,q,0,'#dd9c34')
        if i%10 not in(9,8):O.append(f'<circle cx="{x+51.2}" cy="{cy}" r="3.6" fill="{GO}"/>')
    end()
HI,MID,SHD,DEEP='#ffffff','#efeefa','#d3cff0','#b5aee0'      # neutral main cloth: multiplied by the dress colour
def bowset(M,HI,SHD,DEEP,CORE,base,edge,flipt=False):
    U0=lambda r:(lambda u,v:(r[0]+u*(r[2]-r[0]),r[1]+v*(r[3]-r[1])))
    r=M['loop'];U=U0(r);begin(r,grad(*base));q=(r[3]-r[1])/460;B=lambda b:max(3,min((3,4,6,8,10,14,20),key=lambda x:abs(x-b*q)))
    soft(D.cr([U(-.05,.42),U(.3,.40),U(.72,.46),U(.35,.60),U(-.05,.62)],True),DEEP,B(14),.85);soft(D.cr([U(-.02,.2),U(.25,.16),U(.5,.30),U(.2,.33)],True),SHD,B(14),.9);soft(D.cr([U(-.02,.8),U(.25,.86),U(.52,.70),U(.2,.70)],True),SHD,B(14),.9)
    for a,b,wd in((.34,.62,24),(.45,.80,30),(.56,.70,26),(.66,.52,20),(.24,.40,18)):soft(blade(U(b,.5+(a-.45)*1.3),U(-.02,a),wd*q,14*q),CORE,3,.75)
    soft(D.cr([U(.30,.10),U(.62,.04),U(.90,.16),U(.70,.24),U(.45,.22)],True),HI,B(14),1);soft(D.cr([U(.86,.0),U(1.05,.0),U(1.05,1.),U(.86,1.),U(.93,.5)],True),DEEP,B(20),.5);path(f'M{r[0]} {r[1]+13*q+3}H{r[2]}M{r[0]} {r[3]-13*q-3}H{r[2]}',st=edge,w=8*q);end()
    r=M['tail'];x0,y0,x1,y1=r;L=(lambda u,v:(x0+v*(x1-x0),y0+u*(y1-y0))) if flipt else U0(r);tw=(y1-y0) if flipt else (x1-x0);begin(r,grad(base[1],base[0],0,0,*((1,0) if flipt else (0,1))))
    for u,wd in((.25,.18),(.68,.2)):soft(blade(L(u,-.05),L(u+.05,1.05),wd*tw),SHD,8,1);path(blade(L(u-.05,-.02),L(u-.03,.8),.03*tw),CORE,op=.7)
    soft(blade(L(.48,.1),L(.47,1.05),.12*tw),HI,6,1)
    for u in(.055,.945):a,b=L(u,-.02),L(u,1.02);path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}',st=edge,w=.02*tw)
    end();r=M['knot'];U=U0(r);begin(r,grad(HI,SHD))
    for u in(.2,.42,.66,.85):soft(blade(U(u+.05,.75),U(u,-.05),.07*(r[2]-r[0])),DEEP,4,.7);soft(blade(U(u-.03,.3),U(u+.02,1.05),.055*(r[2]-r[0])),DEEP,4,.6)
    end()
def main_():
    M=P.M
    r=M['over'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;X=lambda p:x0+p/P.PI*w;Y=lambda z:y0+(P.ZT-z)/(P.ZT-P.ZB)*h;begin(r,grad('#f0effc','#e9e7f8',mid=(.55,'#f4f3fd')))
    E=P.edge(300);hz=lambda p:np.interp(p,E[:,0],E[:,1]) if p>E[0,0] else E[0,1]
    F=P.FOLDS;rid=np.concatenate([[.12],(F[1:]+F[:-1])/2,[P.PI]])
    for p in rid:
        z=hz(p);soft(blade((X(p*.97),Y(.984)),(X(p),Y(z-.02)),74),HI,14,.95);soft(blade((X(p*.97)-4,Y(.97)),(X(p)-10,Y(z+.05)),20),HI,6,.9)
    for p in F:
        z=hz(p);soft(blade((X(p)+10,Y(1.01)),(X(p)+16,Y(z-.02)),110),SHD,14,.95);soft(blade((X(p),Y(1.02)),(X(p)+2,Y(z-.02)),44),DEEP,8,.85);path(blade((X(p)-2,Y(1.01)),(X(p),Y(z+.02)),13),'#968dca',op=.55)
    rng=np.random.default_rng(3)
    for i in range(44):
        p=(i+.5+rng.uniform(-.3,.3))/44*P.PI;l=rng.uniform(.03,.085);soft(blade((X(p*1.0)+rng.uniform(-6,6),Y(.984-l)),(X(p),Y(1.014)),rng.uniform(9,17)),DEEP,3,.7)
    soft(f'M0 {Y(1.04)}H{x1+9}V{Y(.992)}H0Z'.replace('M0','M-9'),DEEP,10,.6)
    # little constellations embroidered in pale thread, kept between the folds
    def cons(p0,z0,pts,links,sc=1.):
        q=[(X(p0)+x*sc,Y(z0)+y*sc) for x,y,_ in pts]
        for i,j in links:path('M%.1f %.1fL%.1f %.1f'%(*q[i],*q[j]),st='#ffffff',w=2.6,op=.9,ex='stroke-dasharray="7 6"')
        for (x,y),(_,_,r_) in zip(q,pts):star(x,y,r_*sc,'#ffffff',st='none',k=.42)
    cons(.60,.800,[(0,0,11),(34,-52,8),(70,-20,14),(58,42,9),(104,70,11)],[(0,1),(1,2),(2,3),(3,4)]);cons(1.20,.700,[(-20,30,12),(18,-14,8),(60,0,10),(78,-58,15),(112,-96,8)],[(0,1),(1,2),(2,3),(3,4)]);cons(1.72,.795,[(0,0,10),(46,-28,14),(92,-8,8),(84,46,10)],[(0,1),(1,2),(2,3)]);cons(2.16,.680,[(0,20,14),(38,-26,9),(84,-10,11),(100,-70,8)],[(0,1),(1,2),(2,3)]);cons(2.62,.770,[(-6,0,9),(30,40,13),(72,24,9),(92,-28,11)],[(0,1),(1,2),(2,3)])
    pts=[(X(p),Y(z)) for p,z in E];path('M'+'L'.join('%.1f %.1f'%q for q in pts),st='#b9b3e0',w=136,op=.55,ex='filter="url(#b10)"')
    end()
    r=M['bodice'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;Y=lambda z:y0+(P.ZBT-z)/(P.ZBT-P.ZBB)*h;begin(r,grad('#f3f2fd','#dddaf1'))
    X=lambda p:x0+p/P.PI*w
    soft(D.cr([(X(.10),Y(1.15)),(X(.55),Y(1.165)),(X(.80),Y(1.12)),(X(.55),Y(1.085)),(X(.22),Y(1.10))],True),HI,20,1)
    soft(D.cr([(X(.05),Y(1.06)),(X(.40),Y(1.075)),(X(.9),Y(1.05)),(X(.75),Y(1.005)),(X(.3),Y(1.01)),(X(.05),Y(1.0))],True),SHD,20,.75)
    soft(f'M{X(1.05)} {Y(1.19)}H{X(1.75)}L{X(1.6)} {Y(.92)}H{X(1.15)}Z',SHD,30,.95)
    for p,q in((.50,.34),(1.18,1.02),(2.45,2.62)):
        c=D.cr([(X(p),Y(1.18)),(X(p+.02),Y(1.11)),(X(q+.02),Y(1.03)),(X(q-.04),Y(.92))]);path(c,st=DEEP,w=26,op=.34,ex='filter="url(#b10)"');path(c,st='#aaa2d8',w=2.6,op=.75);path(c,st=HI,w=4,op=.6,ex='transform="translate(5 0)" filter="url(#b2)"')
    for p,z,l,t in((.62,1.050,.42,.014),(.70,1.028,.40,.008),(1.9,1.045,.45,-.012),(1.95,1.022,.40,-.006),(.55,1.076,.30,.016)):soft(blade((X(p),Y(z+t)),(X(p+l),Y(z)),15,8),SHD,8,.9)
    path(f'M{X(0)} {y0}V{y1}',st='#8d84c6',w=6);soft(f'M{X(.0)} {y0}H{X(.05)}V{y1}H{X(.0)}Z',SHD,4,.9);path(f'M{X(.085)} {y0}V{y1}',st='#a59cd6',w=2.6,ex='stroke-dasharray="9 7"')
    for px,pz,pr in((.27,1.005,8),(.33,1.045,11),(.24,1.085,7),(.30,1.125,9)):star(X(px),Y(pz),pr*2.1,'#ffffff',st='none',k=.42,ky=.46)
    # back lacing
    for i in range(7):
        z0,z1=1.135-i*.022,1.113-i*.022;path(f'M{X(2.90)} {Y(z0)}L{X(P.PI)} {Y((z0+z1)/2)}L{X(2.90)} {Y(z1)}',st='#a59cd6',w=15,op=.8);path(f'M{X(2.90)} {Y(z0)}L{X(P.PI)} {Y((z0+z1)/2)}L{X(2.90)} {Y(z1)}',st='#ffffff',w=10)
    path(f'M{X(2.90)} {y0}V{y1}',st='#a59cd6',w=5)
    p=np.linspace(0,P.PI,160);top=[(X(a),Y(P.bodtop(a)-.0125)) for a in p];path('M'+'L'.join('%.1f %.1f'%q for q in top),st=HI,w=4.5,ex='stroke-dasharray="1 11"');end()
    bowset(M,HI,SHD,DEEP,'#9a92cf',('#f4f3fd','#d9d6ef'),HI)
    r=M['ribbon'];x0,y0,x1,y1=r;begin(r,grad('#ffffff','#d2cdec'));path(f'M{x0} {y0+9}H{x1}M{x0} {y1-9}H{x1}',st='#ffffff',w=4)
    for i in range(18):soft(blade((x0+(i+.5)*35,y0-3),(x0+(i+.3)*35,y1+3),11),DEEP,3,.5)
    end()
    # shoe: u toe 0 .. heel 1, v throat 0 .. sole 1; soft leather with one gloss spot on the toe
    r=M['shoe'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#f4f3fd','#c3bde6',mid=(.55,'#e6e4f6')))
    soft(D.cr([U(-.1,.18),U(.10,.22),U(.34,.34),U(.62,.36),U(1.05,.28),U(1.05,.46),U(.6,.56),U(.30,.56),U(.10,.50),U(-.1,.46)],True),HI,20,.95)
    soft(f'M{x0-9} {y1-95}H{x1+9}V{y1+9}H{x0-9}Z',DEEP,20,.95);soft(f'M{x0-9} {y1-30}H{x1+9}V{y1+9}H{x0-9}Z','#9a92cf',8,.6)
    soft(D.cr([U(.30,.0),U(.42,.0),U(.40,.5),U(.34,.9),U(.27,.9),U(.30,.4)],True),SHD,20,.7)
    soft(f'M{x0-9} {y0-9}H{x1+9}V{y0+26}H{x0-9}Z',DEEP,8,.45);path(f'M{x0-5} {y0+48}H{x1+5}',st='#b3acdd',w=3,ex='stroke-dasharray="9 7"')
    soft(D.cr([U(-.06,.46),U(.05,.46),U(.11,.53),U(.05,.60),U(-.06,.60)],True),'#ffffff',4,1)
    end();r=M['sole'];begin(r,grad('#d9d5f0','#a59dd6'));end()
def render(f,name,bg):
    O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}<rect width="2048" height="2048" fill="{bg}"/>{"".join(O)}</svg>';p=f'{H}/work/{name}.svg';open(p,'w').write(s);subprocess.check_call(['node',H+'/svg2png.mjs',p,f'{H}/tex/{name}.png','2048','2048'])
if __name__=='__main__':
    render(trim,'gown_trim','#f6f0fb');render(main_,'gown_main','#e9e8f7')
