"""Pictures of the navigation coat-dress, the cap and the compass dial. Everything is drawn here from formulas and vector shapes. Writes tex/*.png"""
import sys,os,subprocess,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,H+'/design']
import draw as D,coat as P
from PIL import Image
from scipy.ndimage import gaussian_filter as GF
from draw import path,soft,grad,clip,end,blade,O
PI=np.pi;ss=P.ss;R,M=P.R,P.M
DEF='<defs>'+''.join(f'<filter id="b{b}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in(1,2,3,4,6,8,10,14,20,30))+'</defs>'
GO,GL,GD='#e6b04e','#ffe9ae','#b97f35';IVO='#fffaf0';SHA,DP='#e8dcd6','#cbb9c4';NV='#5a6fae';CO,COL,COD='#ef7d6c','#ffb3a0','#c8504e'
HI,SHD,DEEP='#ffffff','#cfd2e6','#a5abd0'                                 # main cloth: near white, multiplied by the coat colour
hx=lambda h:np.array([int(h[i:i+2],16)/255. for i in(1,3,5)])
def begin(r,f=None):
    x0,y0,x1,y1=r;d=f'M{x0-5} {y0-5}H{x1+5}V{y1+5}H{x0-5}Z';clip(d)
    if f:path(d,f)
U=lambda r:(lambda u,v:(r[0]+u*(r[2]-r[0]),r[1]+v*(r[3]-r[1])))
def line(pts,col,w,op=1.,dash=None,blur=None):
    ex=(f'stroke-dasharray="{dash}" ' if dash else '')+(f'filter="url(#b{blur})"' if blur else '');path(D.cr(pts),st=col,w=w,op=op,ex=ex)
def seam(pts,w=1.):
    """a tailored seam: soft roll on both sides of a fine line"""
    line([(x+7*w,y) for x,y in pts],DEEP,26*w,.38,blur=8);line([(x-9*w,y) for x,y in pts],HI,11*w,.9,blur=3);line(pts,'#7e86b4',2.6,.9)
def stitch(pts,w=3.2):line(pts,'#ffffff',w,.95,'10 8')
def rose(cx,cy,r,gold=GO,dark=GD,ring=True,light=GL):
    """eight-point compass star, each point split into a light and a dark half"""
    if ring:O.append(f'<circle cx="{cx}" cy="{cy}" r="{r*.60:.1f}" fill="none" stroke="{gold}" stroke-width="{r*.055:.1f}"/>')
    for k,(q,w) in enumerate(((.62,.13),(1.,.15))):
        for i in range(4):
            a=i*PI/2+(PI/4 if k==0 else 0);t=(cx+r*q*math.sin(a),cy-r*q*math.cos(a))
            for s,c in((1,dark),(-1,light if k else gold)):b=a+s*PI/4;path(f'M{t[0]:.1f} {t[1]:.1f}L{cx+r*w*1.41*math.sin(b):.1f} {cy-r*w*1.41*math.cos(b):.1f}L{cx} {cy}Z',c)
CAN={'gown_trim':[],'gown_main':[]}
def trim():
    # pleated underskirt: the field is computed so that the shade lies in the mesh's folds
    x0,y0,x1,y1=R['under'];w,h=x1-x0,y1-y0+5;u=(np.arange(w)+.5)/w*44%1;v=((np.arange(h)+.5)/(y1-y0)).clip(0,1);Uu,Vv=np.meshgrid(u,v)
    lit=1-ss(.56,.74,Uu);deep=ss(.66,.80,Uu)*(1-ss(.93,1.,Uu)*.4);f=ss(.0,.5,Vv);im=hx('#f79a87')[None,None]*np.ones((h,w,1));mix=lambda im,m,c,o:im*(1-(m*o)[...,None])+hx(c)*(m*o)[...,None]
    im=mix(im,GF(1-lit,1.),'#ec7c6c',.9);im=mix(im,GF(deep,1.),'#d0606a',.7);im=mix(im,GF(ss(.10,.03,Uu)+ss(.97,1,Uu),1.),'#ffc0ab',.9);im=mix(im,ss(.55,.0,Vv),'#dd7a72',.4);CAN['gown_trim'].append(((x0,y0),im))
    begin(R['under']);path(f'M{x0} {y1-22}H{x1}',st='#fffaf1',w=56);path(f'M{x0} {y1-50}H{x1}',st=GO,w=6)
    for i in range(44):X=x0+(i+.60)/44*w;path(f'M{X:.1f} {y1-47}h{.38/44*w:.1f}v50h{-.38/44*w:.1f}Z','#cbb6c6',op=.8)
    end()
    for k in('collar','lapel'):                                                 # u along the edge, v from the roll line to the edge
        r=R[k];x0,y0,x1,y1=r;X=U(r);begin(r,grad('#f1e6e2','#fffdf7',mid=(.35,IVO)));soft(f'M{x0-9} {y0-9}H{x1+9}V{y0+70}H{x0-9}Z','#dccbd0',20,.75)
        for a in(.16,.34,.55,.78):soft(blade(X(a,-.05),X(a+.03,.62),40,8),SHA,10,.45)
        path(f'M{x0-9} {y1-46}H{x1+9}',st=NV,w=9);path(f'M{x0-9} {y1-8}H{x1+9}',st='#ffffff',w=14);end()
    r=R['collar'];X=U(r);begin(r);O.append(f'<g transform="translate({X(.0,.46)[0]} {X(0,.46)[1]}) scale(1 1)">');rose(0,0,112);O.append('</g>');end()
    x0,y0,x1,y1=R['hemband'];begin(R['hemband'],'#fffaf0');cy=y0+33                    # twisted rope between two lines
    path(f'M{x0} {cy}H{x1}',st='#dba243',w=34)
    for i in range(65):X=x0+i*32;path(f'M{X-15} {cy+17}C{X-11} {cy+3} {X+9} {cy+10} {X+17} {cy-17}C{X+33} {cy-15} {X+29} {cy-3} {X+13} {cy+17}Z','#f8cf7a');path(f'M{X-15} {cy+17}C{X-11} {cy+3} {X+9} {cy+10} {X+17} {cy-17}',st=GD,w=3.2,op=.85)
    path(f'M{x0} {y0+5}H{x1}',st=NV,w=8);path(f'M{x0} {y1-13}H{x1}',st=CO,w=26);path(f'M{x0} {y1-22}H{x1}',st=COL,w=5)
    end()
    r=R['blouse'];X=U(r);begin(r,grad('#fffaf3','#efe2de'))
    for i in range(7):q=.14+.12*i;path(f'M{X(q,0)[0]} {r[1]}V{r[3]}',st='#dfcfcf',w=3,op=.9);path(f'M{X(q,0)[0]+5} {r[1]}V{r[3]}',st='#fff',w=4)
    soft(f'M{r[0]-9} {r[1]-9}H{r[2]+9}V{r[1]+80}H{r[0]-9}Z','#d3c0c8',14,.7);end()
    r=R['stand'];begin(r,grad('#fffdf8','#eadcdc'));path(f'M{r[0]} {r[1]+14}H{r[2]}',st=GO,w=5);end()
    r=R['cuff'];x0,y0,x1,y1=r;begin(r,grad('#fffdf8','#f4e8e2'));path(f'M{x0} {y0+46}H{x1}',st=NV,w=17);path(f'M{x0} {y0+68}H{x1}',st=GO,w=6);soft(f'M{x0} {y1-34}H{x1}V{y1+9}H{x0}Z',SHA,8,.8)
    for i in range(9):soft(blade((x0+i*104+20,y1),(x0+i*104+34,y0+70),22),SHA,6,.5)
    end()
    r=R['cravat'];X=U(r);begin(r,grad(CO,COL,0,1,0,0));soft(D.cr([X(.0,-.1),X(.14,.5),X(.05,1.1),X(-.2,1.1),X(-.2,-.1)],True),COD,14,.8)
    for a,b,wd in((.30,.22,46),(.62,.66,54),(.86,.94,40)):soft(blade(X(a,.24),X(b,1.05),wd),COD,8,.62)
    for a,b,wd in((.44,.44,34),(.76,.80,26)):soft(blade(X(a,.26),X(b,1.0),wd),'#ffd2c2',6,.9)
    soft(f'M{r[0]-9} {X(0,.20)[1]}H{r[2]+9}V{X(0,.31)[1]}H{r[0]-9}Z','#a93c46',8,.75)
    for a in(.2,.45,.7):soft(blade(X(a+.1,.2),X(a,.0),34),COD,6,.7)
    soft(D.cr([X(.2,.05),X(.5,.03),X(.55,.10),X(.3,.13)],True),'#ffd8c9',6,.9);path(f'M{r[0]} {r[3]-10}H{r[2]}',st='#fff1e4',w=7);end()
    r=R['crown'];cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2;begin(r,'#fffaf0');O.append(f'<circle cx="{cx}" cy="{cy}" r="160" fill="#fffdf8"/>')
    for i in range(10):a=i*PI/5+.2;soft(blade((cx+40*math.sin(a),cy-40*math.cos(a)),(cx+158*math.sin(a+.1),cy-158*math.cos(a+.1)),30),SHA,8,.6)
    O.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="{GO}"/>');end()
    r=R['capside'];x0,y0,x1,y1=r;begin(r,grad('#fffdf8','#e2d3d6'))
    g=np.random.default_rng(3)
    for i in range(30):x=x0+(i+g.uniform(.2,.8))*46;soft(blade((x,y1+4),(x+g.uniform(-14,14),y0+g.uniform(10,60)),22),DP,4,.55)
    end()
    r=R['dial'];cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2;begin(r,'#fff6e2');O.append(f'<circle cx="{cx}" cy="{cy}" r="118" fill="#fffaf0" stroke="{NV}" stroke-width="12"/>')
    for i in range(32):a=i*PI/16;q=92 if i%4==0 else 100;path(f'M{cx+q*math.sin(a):.1f} {cy-q*math.cos(a):.1f}L{cx+110*math.sin(a):.1f} {cy-110*math.cos(a):.1f}',st='#5b4a52',w=5 if i%4==0 else 2.5)
    rose(cx,cy,84,'#7fa3d8','#3f5aa0',False,'#a9c8ee');end()
    begin(R['gold'],GO);end();begin(R['ivory'],'#fff5e6');end();begin(R['tights'],'#fdf6f1');end()
    for k in('goldband','piping'):r=R[k];x0,y0,x1,y1=r;begin(r,'#edb95b');path(f'M{x0} {y0+6}H{x1}',st='#fff0c0',w=6);path(f'M{x0} {y1-2}H{x1}',st='#c2873a',w=5);end()
    r=R['coral'];X=U(r);begin(r,grad(COL,CO));soft(blade(X(.3,-.1),X(.25,1.1),40),COD,6,.5);soft(blade(X(.7,-.1),X(.72,1.1),24),'#ffdccd',5,.8)
    for a in(.07,.93):line([X(a,-.1),X(a,1.1)],'#fff1e4',7)
    end()
    r=R['bootcuff'];x0,y0,x1,y1=r;begin(r,grad('#fffdf8','#efe1dc'));path(f'M{x0} {y1-26}H{x1}',st=NV,w=11);path(f'M{x0} {y1-41}H{x1}',st=GO,w=4);end()
def main_():
    # bodice: u .5 = front centre, her left above .5; v 0 = collar, 1 = waist
    r=M['bodice'];x0,y0,x1,y1=r;X=U(r);begin(r,grad('#ffffff','#f0f1f8'))
    for s in(1,-1):
        c=lambda a:.5+s*a/(2*PI)
        soft(D.cr([X(c(1.25),.25),X(c(1.9),.22),X(c(1.8),1.05),X(c(1.3),1.05)],True),SHD,30,.75)                     # the side turns away
        soft(D.cr([X(c(.25),.50),X(c(.62),.44),X(c(.85),.56),X(c(.55),.66)],True),HI,14,1)
        seam([X(c(.92),.28),X(c(.78),.50),X(c(.66),.78),X(c(.64),1.05)]);seam([X(c(1.62),.3),X(c(1.60),.7),X(c(1.58),1.05)]);seam([X(c(2.55),.1),X(c(2.45),.5),X(c(2.60),1.05)])
        for a,z,l,t in((.72,.86,.34,.05),(.74,.78,.30,.07),(1.7,.84,.42,-.05),(1.72,.93,.36,-.02),(2.3,.88,.4,.05),(1.28,.90,.28,.03)):soft(blade(X(c(a),z),X(c(a+l),z-t),17,8*s),DEEP,6,.6);soft(blade(X(c(a),z-.03),X(c(a+l),z-t-.03),10,8*s),HI,4,.8)
    seam([X(.003,0),X(.003,1.1)]);soft(f'M{x0} {y1-46}H{x1}V{y1+9}H{x0}Z',DEEP,10,.55);end()
    def pan(k,folds,stitched=True):
        r=M[k];X=U(r);begin(r,grad('#f4f5fa','#ffffff',mid=(.4,'#fbfbff')))
        for a,b,t,wd,c,o in folds:soft(blade(X(a,t),X(b,1.05),wd),c,10,o)
        soft(f'M{r[0]-9} {r[1]-9}H{r[2]+9}V{r[1]+34}H{r[0]-9}Z',DEEP,10,.6)
        for i in range(9):a=(i+.5)/9;soft(blade(X(a,-.01),X(a+.01*(i%3-1),.12+.05*(i%2)),9),DEEP,3,.45)
        soft(f'M{r[0]-9} {X(0,.90)[1]}H{r[2]+9}V{r[3]+9}H{r[0]-9}Z',SHD,20,.55)
        if stitched:
            for a in(.045,.955):stitch([X(a,.0),X(a,.86)]);line([X(a+(.022 if a<.5 else -.022),.0),X(a+(.022 if a<.5 else -.022),.9)],SHD,12,.8,blur=4)
        end()
    pan('front',[(.20,.16,.12,90,SHD,.8),(.36,.34,.2,60,SHD,.6),(.66,.68,.15,84,SHD,.8),(.84,.90,.1,80,DEEP,.6),(.15,.10,.3,60,DEEP,.5),(.58,.60,.35,50,DEEP,.5),(.40,.38,.3,44,DEEP,.4),(.28,.25,.2,60,HI,1),(.50,.50,.1,90,HI,1),(.76,.78,.2,60,HI,1)])
    pan('side',[(.22,.16,.15,80,SHD,.9),(.60,.64,.1,90,SHD,.9),(.62,.67,.25,60,DEEP,.7),(.24,.17,.3,54,DEEP,.55),(.40,.40,.1,70,HI,1),(.84,.88,.2,50,HI,1)])
    pan('back',[(.22,.17,.15,70,SHD,.9),(.5,.5,.12,46,DEEP,.6),(.20,.13,.25,64,DEEP,.6),(.80,.87,.25,64,DEEP,.6),(.77,.82,.1,70,SHD,.9),(.36,.34,.1,60,HI,1),(.64,.66,.1,60,HI,1)]);r=M['back'];X=U(r);begin(r);seam([X(.5,0),X(.5,1.1)],.9);end()
    r=M['sleeve'];X=U(r);begin(r,grad('#ffffff','#f3f4fa'))                         # u 0 and 1: outer side
    soft(f"M{X(.34,0)[0]} {r[1]-9}H{X(.66,0)[0]}V{r[3]+9}H{X(.34,0)[0]}Z",SHD,20,.9);seam([X(.5,-.1),X(.5,1.1)],.8)
    for i in range(10):a=(i*.1+.02)%1;soft(blade(X(a+.01,-.02),X(a,.15+.05*(i%3)),22),DEEP,10,.38)
    for a,v,l,t in((.30,.50,.22,.03),(.34,.55,.24,-.02),(.28,.46,.2,.05),(.70,.52,-.22,.03),(.66,.57,-.2,-.03),(.36,.72,.2,.04),(.66,.78,-.18,.03)):soft(blade(X(a,v),X(a+l,v-t),24,8),DEEP,5,.65);soft(blade(X(a,v-.025),X(a+l,v-t-.025),14,8),HI,4,.9)
    end()
    for k in('boot','shoe'):
        r=M[k];X=U(r);begin(r,grad('#eceef6','#c5cae0'))
        if k=='boot':
            soft(f"M{X(.10,0)[0]} {r[1]}H{X(.24,0)[0]}V{r[3]}H{X(.10,0)[0]}Z",HI,20,1);soft(f"M{X(.55,0)[0]} {r[1]}H{X(.85,0)[0]}V{r[3]}H{X(.55,0)[0]}Z",DEEP,30,.7)
            for v in(.60,.68,.77):soft(blade(X(.1,v),X(.5,v+.03),26,10),DEEP,6,.6);soft(blade(X(.95,v+.02),X(.55,v+.04),22,-8),DEEP,6,.6)
            stitch([X(.5,0),X(.5,1)])
        else:
            soft(D.cr([X(-.1,.2),X(.2,.24),X(.6,.34),X(1.05,.3),X(1.05,.46),X(.5,.54),X(-.1,.46)],True),HI,14,1);soft(f'M{r[0]-9} {r[3]-60}H{r[2]+9}V{r[3]+9}H{r[0]-9}Z','#8088b2',14,.7);line([X(-.1,.66),X(.26,.60),X(.30,.0)],'#7f87b0',5)
        end()
    r=M['flap'];x0,y0,x1,y1=r;begin(r,grad('#ffffff','#e4e6f1'));path(f'M{x0+12} {y0+12}H{x1-12}V{y1-14}H{x0+12}Z',st='#ffffff',w=4,ex='stroke-dasharray="9 7"');soft(f'M{x0} {y1-20}H{x1}V{y1+9}H{x0}Z',DEEP,6,.7);end()
    begin(M['sole'],grad('#9aa2c6','#7c85ae'));end()
    r=M['visor'];X=U(r);begin(r,grad('#dfe2ef','#ffffff'));soft(D.cr([X(.18,.30),X(.45,.22),X(.5,.42),X(.22,.52)],True),HI,8,1);soft(f'M{r[0]-9} {r[1]-9}H{r[2]+9}V{r[1]+46}H{r[0]-9}Z','#7c85ae',10,.8);end()
    for k in('belt','capband'):r=M[k];begin(r,grad('#f2f3fa','#d9dcec'));soft(f'M{r[0]} {r[1]+14}H{r[2]}V{r[1]+32}H{r[0]}Z',HI,6,1);end()
    r=M['ribbon'];begin(r,grad('#ffffff','#dfe2f0'));end()
    r=M['lapel'];x0,y0,x1,y1=r;begin(r,grad('#d4d8ea','#ffffff',mid=(.4,'#f8f9ff')));path(f'M{x0} {y1-18}H{x1}',st='#ffffff',w=3,ex='stroke-dasharray="7 6"');path(f'M{x0} {y1-14}H{x1}',st=SHD,w=3);end()
def render(f,name,bg):
    O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}{"".join(O)}</svg>';os.makedirs(H+'/work',exist_ok=True);os.makedirs(H+'/tex',exist_ok=True);p=f'{H}/work/{name}.svg';open(p,'w').write(s);q=f'{H}/work/{name}_ink.png';subprocess.check_call(['node',H+'/svg2png.mjs',p,q,'2048','2048'])
    im=np.ones((2048,2048,3))*hx(bg)
    for (x,y),b in CAN[name]:im[y:y+b.shape[0],x:x+b.shape[1]]=b
    k=np.asarray(Image.open(q).convert('RGBA'),float)/255;im=im*(1-k[...,3:])+k[...,:3]*k[...,3:];Image.fromarray((im*255+.5).clip(0,255).astype('u1')).save(f'{H}/tex/{name}.png',optimize=True)
def metal():
    """eight upright swatches, light to dark: gold, pale gold, steel, coral enamel, deep gold, white gold, copper, sea enamel"""
    c=[('#ffe08a','#b9752c'),('#fff3c4','#d79a45'),('#f4f6ff','#8f9cc4'),('#ff9c88','#c9453f'),('#d79a45','#7e4a22'),('#fffaf0','#e6c98a'),('#f2b58c','#a2573a'),('#a9d8ee','#3f78b4')];v=((np.arange(256)+.5)/256)[:,None]
    im=np.concatenate([np.repeat((hx(a)*(1-v)+hx(b)*v)[:,None],32,1) for a,b in c],1);Image.fromarray((im*255).astype('u1')).save(H+'/tex/metal.png')
if __name__=='__main__':render(trim,'gown_trim','#f6ebe6');render(main_,'gown_main','#eceef6');metal()
