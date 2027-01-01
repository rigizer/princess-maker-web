"""Textures of the shrine outfit, computed from the fold fields of pattern.py: tex/gown_trim.png (white cloth, cords, footwear), tex/gown_main.png
(hakama, near white because the dress colour multiplies it), tex/metal.png (metal swatches and the bell)."""
import os,sys,numpy as np
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import pattern as P
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF
ss=P.ss;PI=np.pi;S=P.TX;T=H+'/tex';os.makedirs(T,exist_ok=True)
hx=lambda h:np.array([int(h[i:i+2],16)/255. for i in(1,3,5)])
mixc=lambda im,c,m:im*(1-np.asarray(m)[...,None])+(hx(c) if isinstance(c,str) else c)*np.asarray(m)[...,None]
def uv(r,pad=6):
    x0,y0,x1,y1=r;u=((np.arange(x0-pad,x1+pad)+.5-x0)/(x1-x0)).clip(0,1);v=((np.arange(y0-pad,y1+pad)+.5-y0)/(y1-y0)).clip(0,1);return np.meshgrid(u,v)
def put(img,r,im,pad=6):
    x0,y0,x1,y1=r;a,b=max(x0-pad,0),max(y0-pad,0);c,d=min(x1+pad,S),min(y1+pad,S);img[b:d,a:c]=np.clip(im[b-(y0-pad):d-(y0-pad),a-(x0-pad):c-(x0-pad)],0,1)
def flake(size,seed,w=1.):
    """a snow crystal of our own: six equal arms with side needles; returns coverage (size,size)"""
    k=4;n=size*k;im=Image.new('L',(n,n));d=ImageDraw.Draw(im);g=np.random.default_rng(seed);c=n/2;L=n*.46;lw=max(2,int(n*.034*w));need=[(t,l) for t,l in((.38,.20),(.60,.27),(.80,.15)) if g.random()<.95]
    for a in np.arange(6)*PI/3+PI/6:
        q=lambda r,t,s=0.:(c+r*np.cos(a)+t*np.cos(a+s),c+r*np.sin(a)+t*np.sin(a+s));d.line([q(0,0),q(L,0)],fill=255,width=lw)
        for t,l in need:
            for s in(1,-1):d.line([q(L*t,0),q(L*t,L*l,s*PI/3)],fill=255,width=lw)
        x,y=q(L,0);d.ellipse([x-lw*.9,y-lw*.9,x+lw*.9,y+lw*.9],fill=255)
    d.regular_polygon((c,c,n*.10),6,rotation=30,fill=255)
    return np.asarray(im.resize((size,size),Image.LANCZOS))/255.
def asp(fl,k):im=Image.fromarray((fl*255).astype(np.uint8));return np.asarray(im.resize((im.width,max(8,int(im.height*k))),Image.LANCZOS))/255.       # the picture is denser upwards than across
def stamp(im,r,fl,x,y,col,op,pad=6):
    """fl centred at region pixel x,y of a padded tile im"""
    h_,n=fl.shape;x0,y0=int(x-n/2)+pad,int(y-h_/2)+pad;a,b=max(0,-x0),max(0,-y0);c,d=min(n,im.shape[1]-x0),min(h_,im.shape[0]-y0)
    if c>a and d>b:im[y0+b:y0+d,x0+a:x0+c]=mixc(im[y0+b:y0+d,x0+a:x0+c],col,fl[b:d,a:c]*op)
# white cloth: snow white, lilac-blue shade, deeper heart of the fold
WH=dict(top='#f6f3fa',mid='#fffdfa',hem='#fbf8fc',sh='#d5d5ee',dp='#a9aad6',cr='#8587bd',hi='#ffffff')
def cloth(U,V,dip,rid,c=WH,blur=2.,k=1.):
    im=np.ones((*U.shape,3))*hx(c['mid']);im=mixc(im,c['top'],(1-ss(0,.35,V))*.8);im=mixc(im,c['hem'],ss(.6,1,V)*.8)
    im=mixc(im,c['hi'],rid*.9);im=mixc(im,c['sh'],GF(ss(.14,.42,dip),blur)*.92*k);im=mixc(im,c['dp'],GF(ss(.50,.82,dip),blur*.7)*.75*k);return mixc(im,c['cr'],GF(ss(.88,.985,dip),1.)*.55*k)
def trim():
    img=np.ones((S,S,3))*.95;R=P.R
    # sleeve: x = around (0 top fold, .25 outer face, .5 lower edge, .75 inner face), y = along (0 shoulder, 1 cuff)
    r=R['sleeve'];U,V=uv(r);dip,rid=P.sleeve(U,V);im=cloth(U,V,dip,rid,dict(WH,top='#eeedf8',mid='#f7f6fc'),blur=2.6)
    im=mixc(im,WH['sh'],.55*np.exp(-((U-.5)/.035)**2)+.45*ss(.10,.0,V));im=mixc(im,'#efe6ef',.5*np.exp(-((U-.75)/.2)**2))      # lower edge, shoulder seam, warmer inner face
    w,h=r[2]-r[0],r[3]-r[1];fl=[flake(n,i) for i,n in enumerate((150,112,84,60,44))]
    for x,y,k in((.235,.845,0),(.335,.735,1),(.405,.875,1),(.165,.70,2),(.285,.615,2),(.415,.64,3),(.345,.945-.06,3),(.12,.82,3),(.215,.52,3),(.37,.53,4),(.135,.60,4),(.47,.78,3),(.765,.84,0),(.665,.735,1),(.595,.875,1),(.84,.70,2),(.72,.62,2),(.60,.63,3),(.87,.83,3),(.54,.76,4)):stamp(im,r,fl[k],x*w,y*h,'#a9bfe4',.62)
    # crimson cord laced along the cuff: slanted stitches between two hem lines, a narrow sky line beside them
    q=(V-.955)/.022;im=mixc(im,'#b9c6ea',np.exp(-((V-.915)/.0022)**2)*.9);n=46;f=(U*n-q*.28)%1;st=ss(.20,.27,f)*ss(.80,.73,f)*ss(1.,.82,np.abs(q));sh_=ss(.26,.33,f)*ss(.86,.79,f)*ss(1.,.82,np.abs(q-.35));im=mixc(im,'#b8a9cf',sh_*.7);im=mixc(im,'#d5303f',st);im=mixc(im,'#f0707a',st*np.exp(-((q+.35)/.28)**2)*.7)
    im=mixc(im,'#ffffff',ss(.984,.992,V));put(img,r,im)
    r=R['body'];U,V=uv(r);dip,rid=P.kosode(U,V);im=cloth(U,V,dip,rid,dict(WH,top='#f0eff9',mid='#f8f7fc',hem='#eeedf8',sh='#c9c9ea',dp='#a3a5d6'),blur=2.0,k=1.15);im=mixc(im,WH['sh'],.55*ss(.84,1.,V));put(img,r,im)
    def strip(k,base,lo,hi,stitch=None):
        r=R[k];U,V=uv(r);im=np.ones((*U.shape,3))*hx(base);im=mixc(im,lo,ss(.55,.95,V)*.9);im=mixc(im,hi,np.exp(-((V-.25)/.16)**2)*.8);rg=np.random.default_rng(3)
        for x in rg.uniform(.02,.98,26):im=mixc(im,lo,.45*np.exp(-((U-x-.004*V)/.0030)**2)*rg.uniform(.3,1))
        if stitch:im=mixc(im,stitch,(np.abs(V-.86)<.03)*((U*120)%1<.55)*.8)
        put(img,r,im)
    strip('collar','#fffdfa','#b9bbe2','#ffffff','#9a9cd0');strip('under','#fdfbfd','#b9bbe2','#ffffff');strip('redline','#d5303f','#a31c3d','#f0656c');strip('thong','#d5303f','#9e1b3c','#f58a8a')
    r=R['lining'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#fbfaff');im=mixc(im,'#dddff5',ss(.05,.8,V)*.9);f=np.sin(U*40+np.sin(U*9)*2)*.5+.5;im=mixc(im,'#e2e3f7',ss(.55,.9,f)*.5);put(img,r,im)
    r=R['tabi'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#fdfbfc');im=mixc(im,'#cfcfe8',ss(.55,1,V)*.8+.5*np.exp(-((U-.5)/.02)**2)*0);put(img,r,im)
    r=R['weave'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#f3e6c8');g=((np.floor(U*22)+np.floor(V*14))%2);im=mixc(im,'#dcc596',g*.55);im=mixc(im,'#c9ab78',(1-ss(.0,.18,(V*14)%1))*.35);put(img,r,im)
    r=R['zori'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#fff4ea');im=mixc(im,'#d5303f',(np.abs(V-.18)<.07)*1.);im=mixc(im,'#d9c3c6',ss(.6,1,V)*.7);put(img,r,im)
    def cord(k,a,b,c):
        r=R[k];U,V=uv(r);w=(r[2]-r[0])/(r[3]-r[1]);f=(U*w*1.1+np.abs(V-.5)*1.2)%1;im=np.ones((*U.shape,3))*hx(a);im=mixc(im,b,ss(.55,.75,f));im=mixc(im,c,ss(.25,.5,np.abs(V-.5))*.5);put(img,r,im)
    cord('cord','#d93644','#b02340','#8e1838')
    r=R['tassel'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#d93644');f=(U*17+.3*np.sin(V*5))%1;im=mixc(im,'#a31c3d',ss(.6,.9,f)*.8);im=mixc(im,'#f2757c',np.exp(-((f-.3)/.14)**2)*.6);im=mixc(im,'#8e1838',ss(.25,0,V)*.6);put(img,r,im)
    r=R['paper'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#fffefb');im=mixc(im,'#d3d4ec',ss(.55,1,(U*4)%1)*.7);put(img,r,im)
    r=R['mizu'];U,V=uv(r);f=(V*5)%1;im=np.ones((*U.shape,3))*hx('#fffdfb');im=mixc(im,'#d5303f',(np.floor(V*5)%2==0)*1.);im=mixc(im,'#8d6f92',ss(.72,1,f)*.45+ss(.2,0,f)*.3);put(img,r,im)
    r=R['snow'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#f4f7ff');im=mixc(im,'#b4c4ea',ss(.3,1,V)*.8);put(img,r,im)
    for k,c in(('red','#d5303f'),('gold','#edbb55'),('ivory','#fffaf0'),('tights','#fbf8fc')):r=R[k];U,V=uv(r);put(img,r,np.ones((*U.shape,3))*hx(c))
    r=R['slit'];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#eef0fb');im=mixc(im,'#b3b5dd',ss(.5,1,np.abs(U*2-1))*.6);f=(U*5)%1;im=mixc(im,'#c3c5e6',ss(.6,.9,f)*.7);put(img,r,im)
    Image.fromarray((img*255+.5).astype(np.uint8)).save(T+'/gown_trim.png')
def main_():
    """near-white painting of the red cloth; shade leans to plum so that the red does not go brown"""
    img=np.ones((S,S,3))*.9;M=P.M;MID,SH,DP,CR,HI='#dccbd6','#b98ba6','#875775','#56334f','#f4e6ee'
    for key in('front','back'):
        r=M[key];U,V=uv(r);rel,cr,sh,rid,wv=P.panel(key,U,V);im=np.ones((*U.shape,3))*hx(MID);im=mixc(im,'#cdb7c6',(1-ss(0,.25,V))*.7)
        im=mixc(im,SH,GF(np.maximum(ss(.10,.75,sh)*.85,ss(.30,.85,wv)*.62),3));im=mixc(im,DP,GF(ss(.25,.85,cr),2)*.85);im=mixc(im,CR,GF(ss(.72,.95,cr),1.)*.8);im=mixc(im,HI,GF(rid,1.)*.9)
        im=mixc(im,HI,np.exp(-((rel-.80)/.14)**2)*.40*(1-cr)*ss(.1,.4,V))
        # a drift of snow crystals over the lower third, tone on tone
        w,h=r[2]-r[0],r[3]-r[1];g=np.random.default_rng(6 if key=='front' else 9);e=[x for x,_ in(P.FRONT if key=='front' else P.BACK)];pts=[];ky=(h/.923)/(w/(.86 if key=='front' else .73));fl=[asp(flake(n,20+i,1.15),ky) for i,n in enumerate((150,112,84,60))]
        for _ in range(4000):
            k=int(g.choice(4,p=(.2,.25,.3,.25)));R_=fl[k].shape[1]/2;x=g.uniform(R_,w-R_);y=h*(1-.045)-R_*ky-g.random()**1.7*h*.52
            if all(np.hypot(x-a,(y-b)/ky)>R_+c+10+(h-y)*.07 for a,b,c in pts) and all(abs(x-q*w)>R_*.75+4 for q in e):pts.append((x,y,R_));stamp(im,r,fl[k],x,y,'#ffffff',.97*(.6+.4*y/h))
        im=mixc(im,SH,np.exp(-((V-.975)/.0035)**2)*.9);im=mixc(im,'#ffffff',ss(.982,.990,V)*.4);put(img,r,im)
    for k,n in(('belt',18),('backbelt',14),('ribbon',0),('plain',0),('knot',0)):
        r=M[k];U,V=uv(r);im=np.ones((*U.shape,3))*hx('#ecdfe7')
        if n:im=mixc(im,SH,ss(.70,1,V)*.8);im=mixc(im,HI,np.exp(-((V-.2)/.12)**2)*.9);im=mixc(im,SH,np.exp(-((V-.5)/.05)**2)*.5)
        if k=='ribbon':im=mixc(im,SH,ss(.72,1,np.abs(U*2-1))*.3);im=mixc(im,CR,ss(.90,.97,np.abs(U*2-1))*.8);im=mixc(im,'#ffffff',np.exp(-((np.abs(U-.5)-.37)/.02)**2)*.8);im=mixc(im,HI,np.exp(-((U-.35)/.12)**2)*.7);im=mixc(im,DP,ss(.10,0,V)*.8)
        if k=='knot':im=mixc(im,SH,ss(.55,1,np.abs(U*2-1))*.8);im=mixc(im,DP,np.exp(-((U-.62+.12*V)/.03)**2)*.6);im=mixc(im,HI,np.exp(-((U-.36)/.1)**2)*.8)
        put(img,r,im)
    Image.fromarray((img*255+.5).astype(np.uint8)).save(T+'/gown_main.png')
SW=[('#ffe59a','#d99a3a'),('#fff6cf','#e9bd68'),('#ffffff','#c9d2ec'),('#eaf3ff','#8fb0e6'),('#ff9c9c','#c02a45'),('#d79b45','#8d5729'),('#ffffff','#f1eefa'),('#f7c0cc','#d96a86')]       # gold, pale gold, silver, ice, crimson, deep gold, white, plum pink
def metal():
    n=1024;im=np.zeros((n,n,3))
    for i,(a,b) in enumerate(SW):t=np.linspace(0,1,512)[:,None,None];im[:512,i*128:(i+1)*128]=hx(a)*(1-t)+hx(b)*t
    U,V=np.meshgrid((np.arange(n)+.5)/n,(np.arange(512)+.5)/512)                     # bell: u round (front .5), v 0 top pole .. 1 bottom pole
    b=np.ones((512,n,3))*hx('#f6c85f');b=mixc(b,'#fff0b0',np.exp(-((V-.24)/.11)**2)*.75);b=mixc(b,'#d8913a',ss(.60,1,V)*.75);b=mixc(b,'#a7622b',np.exp(-((V-.462)/.008)**2)+np.exp(-((V-.548)/.008)**2)*.9);b=mixc(b,'#fff3c2',np.exp(-((V-.490)/.010)**2)*.95)
    lon=(U-.5)*2*PI;lat=(.5-V)*PI;x=np.cos(lat)*np.sin(lon);y=np.cos(lat)*np.cos(lon);z=np.sin(lat)              # y towards the front
    hole=lambda la:np.arccos(np.clip(y*np.cos(la)+z*np.sin(la),-1,1));la=np.radians(-27);slot=(np.abs(x)<.060)*(z<np.sin(la))*1.;hb=np.arccos(np.clip(-y*np.cos(la)+z*np.sin(la),-1,1));d=np.minimum(hole(la),hb)
    rim=np.maximum(ss(.21,.19,d),(np.abs(x)<.090)*(z<np.sin(la)));b=mixc(b,'#9c5a28',rim*.75);b=mixc(b,'#3d1f1d',np.maximum(ss(.150,.135,d),slot))
    f=Image.fromarray((flake(150,41,1.1)*255).astype(np.uint8)).resize((96,150))
    for u0 in(.5,.5-1/3,.5+1/3,.5-1/6,.5+1/6):
        a=np.asarray(f)/255.;x0=int(u0*n)-48;y0=int(.30*512)-75;b[y0:y0+150,x0:x0+96]=mixc(b[y0:y0+150,x0:x0+96],'#c07a30',a*.85)
    im[512:]=b;Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).save(T+'/metal.png')
if __name__=='__main__':trim();main_();metal()
