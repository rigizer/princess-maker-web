"""Costume drawing (front and back), drawn as vectors. Units: mm, 1 px = 1 mm, floor y=1690."""
import math,sys,numpy as np
MAIN='#a9a6ec';MAIN_D='#7f7bd0';MAIN_L='#cdcbfb';IV='#fffdfb';SH='#d9cdf0';SH2='#b9abe2';PK='#f9d9ea';GO='#e9b44c';GL='#fff0b8';SKIN='#ffe6d9';SKS='#f6bfae';HAIR='#f0c987';LINE='#8c76a8'
O=[]
def Y(z):return 1690-z*1000
def cr(pts,close=False,t=.5):
    P=[np.array(p,float) for p in pts];n=len(P);s='M%.1f %.1f'%tuple(P[0])
    for i in range(n if close else n-1):
        a,b,c,d=(P[(i-1)%n],P[i],P[(i+1)%n],P[(i+2)%n]) if close else (P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)])
        q=b+(c-a)*t/3;r=c-(d-b)*t/3;s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(*q,*r,*c)
    return s+('Z' if close else '')
def sample(pts,n,t=.5):
    P=np.array(pts,float);out=[];m=len(P)-1
    for u in np.linspace(0,m,n):
        i=min(int(u),m-1);f=u-i;a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,m)]
        out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(out)
def path(d,fill='none',st=None,w=0,op=1,ex=''):O.append(f'<path d="{d}" fill="{fill}" stroke="{st or "none"}" stroke-width="{w}" opacity="{op}" stroke-linejoin="round" stroke-linecap="round" {ex}/>')
_g=0
def grad(c0,c1,x0=0,y0=0,x1=0,y1=1,mid=None):
    global _g;_g+=1;m=f'<stop offset="{mid[0]}" stop-color="{mid[1]}"/>' if mid else ''
    O.append(f'<defs><linearGradient id="g{_g}" x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}"><stop offset="0" stop-color="{c0}"/>{m}<stop offset="1" stop-color="{c1}"/></linearGradient></defs>');return f'url(#g{_g})'
_c=0
def clip(d):
    global _c;_c+=1;O.append(f'<clipPath id="c{_c}"><path d="{d}"/></clipPath><g clip-path="url(#c{_c})">')
def end():O.append('</g>')
def soft(d,c,b=6,op=.6):path(d,c,op=op,ex=f'filter="url(#b{b})"')
def blade(p0,p1,w,bend=0):       # a fold: pointed at the top, widening down
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;n=np.array([-d[1],d[0]])/np.hypot(*d);m=(p0+p1)/2+n*bend
    return f'M{p0[0]:.1f} {p0[1]:.1f}Q{m[0]-n[0]*w*.35:.1f} {m[1]-n[1]*w*.35:.1f} {p1[0]-n[0]*w/2:.1f} {p1[1]-n[1]*w/2:.1f}L{p1[0]+n[0]*w/2:.1f} {p1[1]+n[1]*w/2:.1f}Q{m[0]+n[0]*w*.35:.1f} {m[1]+n[1]*w*.35:.1f} {p0[0]:.1f} {p0[1]:.1f}Z'
def ruffle(top,bot,n,c0=IV,c1=IV,sh=SH,sh2=SH2,amp=9,edge=None,line=1.1,seed=1):
    rng=np.random.default_rng(seed);w=np.abs(rng.normal(1,.18,n))+.25;w=np.concatenate([[0],np.cumsum(w)/w.sum()]);N=2001;T=sample(top,N);B=sample(bot,N);at=lambda C,u:C[int(round(np.clip(u,0,1)*(N-1)))]
    back=np.concatenate([T[::20],(B-(B-T)*.07)[::-20]]);path('M'+'L'.join('%.1f %.1f'%tuple(p) for p in back)+'Z',sh2)
    lob=[]
    for i in range(n):
        a,b=w[i],w[i+1];g=(b-a);a0,b0=a-g*.03,b+g*.03;t0,t1=at(T,a+g*.12),at(T,b-g*.12);b0_,b1_=at(B,a0),at(B,b0);m=(b0_+b1_)/2;dn=(at(B,(a+b)/2)-at(T,(a+b)/2));L=np.hypot(*dn)+1e-6;dn/=L;q1=b0_+(b1_-b0_)*.2+dn*amp;q2=b0_+(b1_-b0_)*.8+dn*amp*.9
        d=f'M{t0[0]:.1f} {t0[1]:.1f}Q{(t0[0]*.55+b0_[0]*.45):.1f} {(t0[1]*.55+b0_[1]*.45):.1f} {b0_[0]:.1f} {b0_[1]:.1f}C{q1[0]:.1f} {q1[1]:.1f} {q2[0]:.1f} {q2[1]:.1f} {b1_[0]:.1f} {b1_[1]:.1f}Q{(t1[0]*.55+b1_[0]*.45):.1f} {(t1[1]*.55+b1_[1]*.45):.1f} {t1[0]:.1f} {t1[1]:.1f}Z'
        path(d,grad(c0,c1),sh2,line*.6);clip(d)
        wd=np.hypot(*(b1_-b0_));soft(blade(at(T,a+g*.1),b0_+(b1_-b0_)*.10-dn*4,wd*.42,0),sh,3,.85);soft(blade(at(T,b-g*.2),b0_+(b1_-b0_)*.97-dn*4,wd*.20,0),sh2,3,.6);soft(blade(at(T,a+g*.55),b0_+(b1_-b0_)*.55-dn*L*.35,wd*.12),sh,3,.9)
        if edge:
            e=lambda o:f'M{b0_[0]-dn[0]*o:.1f} {b0_[1]-dn[1]*o:.1f}C{q1[0]-dn[0]*o:.1f} {q1[1]-dn[1]*o:.1f} {q2[0]-dn[0]*o:.1f} {q2[1]-dn[1]*o:.1f} {b1_[0]-dn[0]*o:.1f} {b1_[1]-dn[1]*o:.1f}'
            path(e(edge[1]),st=edge[0],w=edge[2])
        end()
def star(x,y,r,f=GO,k=.5,rot=0,st='#b9822c'):
    p=[(x+(r if i%2==0 else r*k)*math.sin(i*math.pi/5+rot),y-(r if i%2==0 else r*k)*math.cos(i*math.pi/5+rot)) for i in range(10)];path('M'+'L'.join('%.1f %.1f'%q for q in p)+'Z',f,st,.8)
def moon(x,y,r,ph,rot=0,f=GO,bg=None):    # ph 0 thin crescent .. 1 full, sign = side
    if abs(ph)>=1:O.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>');return
    s=1 if ph>0 else -1;k=(1-2*abs(ph))*r;O.append(f'<path transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(rot):.1f})" d="M0 {-r}A{r} {r} 0 0 {1 if s>0 else 0} 0 {r}A{abs(k):.2f} {r} 0 0 {(0 if s>0 else 1) if k>0 else (1 if s>0 else 0)} 0 {-r}Z" fill="{f}"/>')
def bow(x,y,s,c=MAIN,d=MAIN_D,l=MAIN_L,tail=1.,knot=True,sp=1.):
    for m in(-1,1):
        O.append(f'<g transform="translate({x} {y}) scale({m*s} {s})">')
        if tail:
            t=f'M2 2C{14*sp} 22 {18*sp} {46*tail} {26*sp} {78*tail}L{13*sp} {70*tail}L{4*sp} {82*tail}C4 {50*tail} 2 20 -2 4Z';path(t,grad(d,c),d,.8);soft(f'M6 8C12 30 14 50 18 {74*tail}L12 {70*tail}C10 40 6 20 3 8Z',d,3,.6)
        b='M2 -4C18 -30 50 -38 60 -27C66 -16 66 12 59 22C46 31 18 22 2 6Z';path(b,grad(l,c),d,.9);clip(b);soft('M0 0C18 -6 34 -8 48 -4C36 2 18 6 0 4Z',d,3,.9);soft('M2 -2C14 -12 24 -18 34 -20C26 -12 14 -4 2 2Z',d,2,.5);soft('M48 -40C60 -20 62 10 52 34L80 30L80 -40Z',d,6,.35);soft('M14 -18C30 -30 46 -33 54 -26C42 -26 28 -20 14 -12Z','#fff',3,.55);end();O.append('</g>')
    if knot:O.append(f'<g transform="translate({x} {y}) scale({s})">');path('M-8 -9Q0 -13 8 -9Q11 0 8 9Q0 12 -8 9Q-11 0 -8 -9Z',grad(l,d),d,.9);O.append('</g>')
def mirror(f):
    O.append('<g>');f();O.append('</g><g transform="translate(1000 0) scale(-1 1)">');f();O.append('</g>')
def X(x):return 500+x*1000
def pt(x,z):return(X(x),Y(z))
# ------------------------------------------------------------------ figure
def leg():
    d=cr([pt(.008,.60),pt(.012,.45),pt(.018,.40),pt(.020,.30),pt(.026,.16),pt(.030,.085),pt(.028,.03),pt(.072,.03),pt(.068,.085),pt(.077,.18),pt(.088,.30),pt(.082,.42),pt(.090,.50),pt(.100,.60)],True)
    path(d,grad('#ffffff','#f3ecfb',0,0,1,0),LINE,1);clip(d);soft(blade(pt(.02,.62),pt(.030,.05),22),SH,6,.7);soft(blade(pt(.10,.62),pt(.072,.06),20),PK,6,.8);soft(f'M{X(0)} {Y(.62)}H{X(.11)}V{Y(.49)}Q{X(.05)} {Y(.44)} {X(0)} {Y(.50)}Z',SH2,6,.8);soft('M%f %fq14 8 28 0q-4 12 -26 10z'%pt(.034,.425),SH,3,.6);end()
def shoe(front=True):
    sole='M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fL%.1f %.1fH%.1fZ'%(*pt(.016,.035),*pt(.014,.0),*pt(.02,-.002),*pt(.050,-.002),*pt(.086,.0),X(.088));
    d=cr([pt(.020,.055),pt(.012,.02),pt(.022,-.008),pt(.052,-.012),pt(.083,-.008),pt(.090,.02),pt(.078,.055),pt(.062,.040),pt(.036,.040)],True)
    path(d,grad(MAIN_L,MAIN),LINE,1);clip(d);soft('M%f %fq35 22 80 0v-30h-80z'%pt(.010,-.014),MAIN_D,3,.6);soft('M%f %fq14 -10 30 0q-15 6 -30 0z'%pt(.034,.014),'#fff',3,.9);end()
    path('M%.1f %.1fQ%.1f %.1f %.1f %.1f'%(*pt(.020,.055),*pt(.050,.02),*pt(.078,.055)),st=GO,w=2);path('M%.1f %.1fq24 8 46 0'%pt(.027,.088),st=MAIN,w=7);path('M%.1f %.1fq24 8 46 0'%pt(.027,.0915),st=MAIN_L,w=1.6)
    bow(X(.050),Y(.083),.36,tail=.55)
def arm():
    d=cr([pt(.150,1.16),pt(.205,1.03),pt(.236,.965),pt(.290,.845),pt(.306,.800),pt(.316,.745),pt(.322,.690),pt(.332,.690),pt(.336,.735),pt(.346,.728),pt(.348,.780),pt(.338,.825),pt(.318,.868),pt(.278,.985),pt(.240,1.08),pt(.205,1.17)],True,.8)
    path(d,grad(SKIN,'#ffeee6',0,0,1,0),'#b0746c',1);clip(d);soft(blade(pt(.16,1.18),pt(.312,.72),16),SKS,6,.55);end()
def sleeve():
    # elbow frill first, then puff, then band and little bow
    ruffle([pt(0.167,1.090),pt(0.199,1.074),pt(0.239,1.093)],[pt(0.160,1.027),pt(0.205,0.997),pt(0.272,1.031)],8,IV,PK,amp=6,edge=(GO,6,1.3),seed=3)
    d=cr([pt(0.100,1.265),pt(0.143,1.289),pt(0.193,1.265),pt(0.239,1.203),pt(0.257,1.141),pt(0.239,1.093),pt(0.200,1.074),pt(0.165,1.090),pt(0.134,1.143),pt(0.107,1.203)],True,.9)
    path(d,grad('#ffffff','#f4ebfb',.1,0,.8,1),LINE,1);clip(d)
    soft(cr([pt(0.107,1.203),pt(0.134,1.143),pt(0.165,1.090),pt(0.216,1.079),pt(0.186,1.126),pt(0.147,1.186),pt(0.117,1.255)],True),SH,10,.95)
    for p0,p1,w,b in(((0.117,1.265),(0.150,1.186),12,5),((0.139,1.276),(0.190,1.203),13,-6),((0.162,1.276),(0.219,1.216),9,-7),((0.171,1.093),(0.167,1.169),14,-6),((0.189,1.081),(0.205,1.177),15,5),((0.208,1.079),(0.229,1.160),12,6),((0.227,1.087),(0.244,1.143),8,4)):soft(blade(pt(*p0),pt(*p1),w,b),SH2,3,.55)
    for p0,p1,w in(((0.179,1.087),(0.184,1.135),5),((0.199,1.079),(0.219,1.126),5),((0.219,1.083),(0.236,1.122),4)):path(blade(pt(*p0),pt(*p1),w),SH2,op=.75)
    soft(cr([pt(0.160,1.246),pt(0.203,1.220),pt(0.229,1.169),pt(0.216,1.177),pt(0.190,1.212)],True),'#fff',6,.95);soft(cr([pt(0.246,1.195),pt(0.259,1.143),pt(0.239,1.091),pt(0.229,1.100)],True),PK,6,.9);end()
    path(cr([pt(0.162,1.095),pt(0.200,1.078),pt(0.243,1.098)]),st=MAIN,w=13);path(cr([pt(0.162,1.100),pt(0.200,1.082),pt(0.243,1.103)]),st=GO,w=1.8);path(cr([pt(0.162,1.090),pt(0.200,1.073),pt(0.243,1.094)]),st=GO,w=1.8);bow(*pt(0.208,1.085),.42,tail=.6)
    # wrist ribbon with a frill
    ruffle([pt(.281,.868),pt(.302,.862),pt(.322,.874)],[pt(.276,.838),pt(.304,.826),pt(.334,.846)],5,IV,PK,amp=3,seed=5);path(cr([pt(.280,.872),pt(.301,.864),pt(.321,.876)]),st=MAIN,w=7)
def tiers(back=False):
    # lowest frill, then the upper one
    ruffle([pt(-.235,.60),pt(-.12,.575),pt(0,.565),pt(.12,.575),pt(.235,.60)],[pt(-.318,.512),pt(-.17,.470),pt(0,.455),pt(.17,.470),pt(.318,.512)],19,IV,'#fde3ee',amp=11,edge=(SH2,7,1.1),seed=11)
    ruffle([pt(-.085,1.0),pt(-.045,.985),pt(0,.978),pt(.045,.985),pt(.085,1.0)],[pt(-.302,.592),pt(-.16,.552),pt(0,.536),pt(.16,.552),pt(.302,.592)],15,'#fbfaff','#cfe2fb',sh='#ccd0f2',sh2='#a3a6de',amp=12,edge=(GO,9,1.5),seed=8)
    for i,x in enumerate(np.linspace(-.26,.26,14)):
        z=.600+.62*x*x;(star(X(x),Y(z),6.5,st='none') if i%2 else star(X(x),Y(z+.022),4,st='none'))
def border(C,n,inner):       # C: sampled edge curve, band of phases following it
    N=len(C);T=np.gradient(C,axis=0);T/=np.hypot(*T.T)[:,None];nn=np.stack([T[:,1],-T[:,0]],1)*inner
    off=lambda o:'M'+'L'.join('%.1f %.1f'%tuple(p) for p in C+nn*o)
    path(off(13)+'L'+'L'.join('%.1f %.1f'%tuple(p) for p in (C)[::-1])+'Z','#fffaf3');path(off(0),st=GO,w=3);path(off(26),st=GO,w=1.8);path(off(13),st='#fffaf3',w=24);path(off(25.5),st=GO,w=1.8);path(off(1),st=GO,w=2.6);path(off(30),st=MAIN_D,w=1,op=.5)
    ph=[.18,.35,.5,.75,1,-.75,-.5,-.35,-.18];L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(C,axis=0).T))]);
    for i in range(n):
        s=(i+.5)/n*L[-1];j=int(np.searchsorted(L,s));p=C[j]+nn[j]*13;a=math.atan2(T[j][1],T[j][0])
        k=i%10
        if k==9:star(p[0],p[1],8.5,rot=a,st='none')
        else:moon(p[0],p[1],7.6,ph[k],a)
def overskirt():
    edge=sample([pt(.004,1.000),pt(.040,.930),pt(.098,.820),pt(.158,.715),pt(.208,.650),pt(.262,.622),pt(.306,.640)],400)
    d='M%.1f %.1f'%pt(.0,1.03)+'L'+'L'.join('%.1f %.1f'%tuple(p) for p in edge)+'L'+cr([pt(.306,.640),pt(.268,.76),pt(.190,.90),pt(.118,.995),pt(.094,1.045)],False)[1:]+'Z'
    soft('M'+'L'.join('%.1f %.1f'%(p[0]-6,p[1]+16) for p in edge)+'L%.1f %.1fL%.1f %.1fZ'%(*pt(.306,.66),*pt(.10,.95)),'#8d7fc9',6,.55)
    path(d,grad(MAIN_L,MAIN,0,0,.6,1,(.5,'#b9b6f4')),'#6d63ad',1);clip(d)
    for p0,p1,w,b in(((.030,1.03),(.085,.86),16,-4),((.055,1.04),(.170,.72),26,-10),((.075,1.04),(.222,.66),22,-14),((.090,1.04),(.282,.66),24,-22)):soft(blade(pt(*p0),pt(*p1),w,b),MAIN_D,6,.75);path(blade(pt(*p0),pt(p0[0]*.55+p1[0]*.45,p0[1]*.55+p1[1]*.45),w*.3,b*.4),MAIN_D,op=.55)
    for p0,p1,w,b in(((.045,1.02),(.130,.79),16,-7),((.068,1.02),(.20,.72),15,-12),((.085,1.02),(.255,.70),14,-17)):soft(blade(pt(*p0),pt(*p1),w,b),'#f1efff',6,.8)
    soft('M%f %fh140v22h-140z'%pt(-.01,1.045),MAIN_D,6,.7);border(edge[14:],17,1);end();path('M'+'L'.join('%.1f %.1f'%tuple(p) for p in edge),st=GO,w=2.2)
def bodice():
    O.append('')
    d=cr([pt(0,1.155),pt(.030,1.172),pt(.064,1.180),pt(.094,1.170),pt(.104,1.150),pt(.100,1.11),pt(.090,1.065),pt(.088,1.035),pt(.060,1.022),pt(.030,1.004),pt(0,.984)],False,.8);return d
def bod_half():
    d=bodice()+f'L{X(0)} {Y(1.155)}Z';path(d,grad(MAIN_L,MAIN,0,0,1,.3),'#6d63ad',1);clip(d);soft(blade(pt(.105,1.17),pt(.088,1.0),34),MAIN_D,6,.75);soft(cr([pt(.03,1.15),pt(.06,1.155),pt(.07,1.12),pt(.05,1.06),pt(.035,1.09)],True),'#f3f1ff',6,.75);soft(blade(pt(.09,1.14),pt(.050,1.128),12,3),MAIN_D,3,.45);end()
    path(cr([pt(.052,1.178),pt(.058,1.12),pt(.046,1.06),pt(.040,1.012)]),st=MAIN_D,w=1.2,op=.8);path(cr([pt(0,1.155),pt(.030,1.172),pt(.064,1.180),pt(.094,1.170),pt(.104,1.150)],False,.8),st=GO,w=3);path(cr([pt(0,1.146),pt(.030,1.163),pt(.064,1.171),pt(.094,1.161)],False,.8),st='#fff',w=1.1,op=.8)
    path(cr([pt(.090,1.040),pt(.060,1.027),pt(.030,1.009),pt(0,.989)],False,.8),st=GO,w=3.2)
def torso(back=False):
    d=cr([pt(-.030,1.315),pt(-.060,1.285),pt(-.120,1.268),pt(-.140,1.22),pt(-.112,1.15),pt(0,1.10),pt(.112,1.15),pt(.140,1.22),pt(.120,1.268),pt(.060,1.285),pt(.030,1.315)],True,.8)
    path(d,grad('#ffffff','#efe6fa'),LINE,1);clip(d)
    for s in(-1,1):soft(blade(pt(s*.13,1.27),pt(s*.085,1.15),26),SH,6,.9);soft(blade(pt(s*.055,1.16),pt(s*.085,1.24),14),SH,3,.7)
    end()
def collar(back=False):
    path(cr([pt(-.036,1.345),pt(-.040,1.305),pt(0,1.290),pt(.040,1.305),pt(.036,1.345),pt(0,1.335)],True,.8),grad('#fff','#e9def7',0,0,1,0),LINE,1);ruffle([pt(-.037,1.335),pt(0,1.327),pt(.037,1.335)],[pt(-.046,1.356),pt(0,1.350),pt(.046,1.356)],9,IV,IV,amp=3,seed=4,line=1);path(cr([pt(-.040,1.318),pt(0,1.306),pt(.040,1.318)]),st=MAIN,w=8);path(cr([pt(-.040,1.3225),pt(0,1.3105),pt(.040,1.3225)]),st=GO,w=1.4)
def yoke(back=False):
    lo=[pt(-.142,1.235),pt(-.100,1.205),pt(-.050,1.175),pt(0,1.160 if not back else 1.185),pt(.050,1.175),pt(.100,1.205),pt(.142,1.235)];hi=[pt(-.105,1.272),pt(-.07,1.245),pt(-.035,1.225),pt(0,1.215),pt(.035,1.225),pt(.07,1.245),pt(.105,1.272)]
    ruffle(hi,lo,15,IV,'#fbf0fb',amp=7,edge=(SH2,5,1.0),seed=21)
    hi=[pt(-.050,1.300),pt(-.030,1.288),pt(0,1.282),pt(.030,1.288),pt(.050,1.300)];lo=[pt(-.122,1.262),pt(-.085,1.232),pt(-.040,1.208),pt(0,1.200),pt(.040,1.208),pt(.085,1.232),pt(.122,1.262)]
    ruffle(hi,lo,13,IV,'#eeeaff',amp=7,edge=(GO,6,1.2),seed=23)
def brooch(x,y,s=1):
    O.append(f'<g transform="translate({x} {y}) scale({s})">');star(0,0,19,GO,.62);star(0,0,15,GL,.62,st='#e9b44c');O.append('<circle r="10" fill="#c98f2d"/><circle r="8.6" fill="url(#sap)"/><path d="M-5 -3Q-3 -7 2 -7Q-1 -4 -3 0Z" fill="#fff" opacity=".95"/><circle cx="3" cy="4" r="1.4" fill="#bfe3ff"/>');O.append('</g>')
def head(back=False):
    # only a placeholder for proportion and mood
    hb=cr([pt(0,1.655),pt(-.10,1.628),pt(-.142,1.54),pt(-.150,1.42),pt(-.165,1.28),pt(-.178,1.16),pt(-.150,1.02),pt(-.120,.96),pt(-.108,1.08),pt(-.07,1.20),pt(.07,1.20),pt(.108,1.08),pt(.120,.96),pt(.150,1.02),pt(.178,1.16),pt(.165,1.28),pt(.150,1.42),pt(.142,1.54),pt(.10,1.628)],True,.9)
    return hb
def hairback():
    d=head();path(d,grad('#f4d59c','#f3b3bd'),'#b98a6a',1);clip(d)
    for x in np.linspace(-.15,.15,15):soft(blade(pt(x*.6,1.6),pt(x*1.1,.98),14,x*60),'#dd9e74',3,.25)
    end()
def face():
    f=cr([pt(-.090,1.50),pt(-.088,1.445),pt(-.062,1.395),pt(-.022,1.368),pt(0,1.364),pt(.022,1.368),pt(.062,1.395),pt(.088,1.445),pt(.090,1.50),pt(.07,1.58),pt(-.07,1.58)],True);path(f,SKIN,'#c98b80',1);soft(cr([pt(-.09,1.56),pt(.09,1.56),pt(.085,1.505),pt(0,1.515),pt(-.085,1.505)],True),SKS,6,.5)
    def e():
        path(cr([pt(.022,1.470),pt(.036,1.452),pt(.055,1.452),pt(.068,1.474)],False,.9),st='#7c4a52',w=4);O.append('<ellipse cx="%.1f" cy="%.1f" rx="15" ry="8" fill="#ff9fb0" opacity=".5" filter="url(#b6)"/>'%pt(.060,1.428))
    mirror(e);path('M%.1f %.1fq8 7 16 0'%pt(-.008,1.402),st='#c2605f',w=2)
    h=cr([pt(0,1.650),pt(-.09,1.625),pt(-.128,1.55),pt(-.118,1.44),pt(-.112,1.36),pt(-.092,1.44),pt(-.085,1.50),pt(-.062,1.487),pt(-.040,1.502),pt(-.015,1.486),pt(.010,1.502),pt(.040,1.488),pt(.065,1.502),pt(.085,1.50),pt(.092,1.44),pt(.112,1.36),pt(.118,1.44),pt(.128,1.55),pt(.09,1.625)],True,.8)
    path(h,grad('#f8dfa8','#f3c69a'),'#b98a6a',1);clip(h)
    for x in np.linspace(-.1,.1,13):soft(blade(pt(x*.15,1.65),pt(x*1.02,1.48),9,x*-40),'#dca068',3,.35)
    soft(cr([pt(-.1,1.575),pt(0,1.592),pt(.1,1.575),pt(.1,1.560),pt(0,1.575),pt(-.1,1.560)],True),'#fffbe8',3,.8);end()
def front():
    hairback();mirror(leg);mirror(shoe);mirror(arm);tiers();mirror(overskirt);torso();mirror(bod_half);mirror(sleeve);yoke()
    path(cr([pt(-.027,1.38),pt(-.030,1.30),pt(0,1.285),pt(.030,1.30),pt(.027,1.38)],True),'#fbd3c5')
    collar()
    path(f'M{X(0)} {Y(1.155)}V{Y(.985)}',st=MAIN_D,w=1,op=.6)
    for z in(1.125,1.085,1.045):star(X(0),Y(z),9.5);star(X(0),Y(z)-.5,5,GL,.5,st='none')
    bow(X(0),Y(1.262),.86,tail=.9,sp=.9,knot=False);brooch(X(0),Y(1.262),.95);star(X(0),Y(.980),8);O.append(f'<path d="M{X(0)} {Y(.972)}v10" stroke="{GO}" stroke-width="1.4"/>');moon(X(0),Y(.950),8,.3,math.pi/2);face()
def back():
    mirror(leg);mirror(shoe);mirror(arm);tiers(True)
    def sk():
        e=sample([pt(0,.545),pt(.07,.552),pt(.150,.578),pt(.230,.618),pt(.306,.655)],400);d='M%.1f %.1fL'%pt(0,1.03)+'L'.join('%.1f %.1f'%tuple(p) for p in e)+'L'+cr([pt(.306,.655),pt(.268,.76),pt(.190,.90),pt(.118,.995),pt(.094,1.045)],False)[1:]+'Z'
        path(d,grad(MAIN_L,MAIN,0,0,.3,1),'#6d63ad',1);clip(d)
        for p0,p1,w,b in(((.012,1.03),(.030,.56),30,0),((.035,1.03),(.110,.57),30,-8),((.06,1.04),(.190,.60),28,-14),((.085,1.04),(.275,.64),26,-22)):soft(blade(pt(*p0),pt(*p1),w,b),MAIN_D,6,.75);path(blade(pt(*p0),pt(p0[0]*.55+p1[0]*.45,p0[1]*.55+p1[1]*.45),w*.3,b*.4),MAIN_D,op=.5)
        for p0,p1,w,b in(((.022,1.0),(.07,.57),16,-4),((.048,1.0),(.15,.60),16,-10)):soft(blade(pt(*p0),pt(*p1),w,b),'#f1efff',6,.8)
        border(e,13,1);end();path('M'+'L'.join('%.1f %.1f'%tuple(p) for p in e),st=GO,w=2.2)
    mirror(sk);torso();mirror(bod_half);mirror(sleeve);yoke(True);collar()
    for i in range(6):z0,z1=1.150-i*.022,1.128-i*.022;path('M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f'%(*pt(-.016,z0),*pt(.016,z1),*pt(.016,z0),*pt(-.016,z1)),st=IV,w=3);path('M%.1f %.1fL%.1f %.1f'%(*pt(-.016,z0),*pt(.016,z1)),st=SH2,w=.8)
    bow(X(0),Y(1.005),2.1,tail=1.75,sp=1.15);star(X(0),Y(1.005),12)
defs='<defs>'+''.join(f'<filter id="b{b}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in(2,3,6,10))+'<radialGradient id="sap" cx=".4" cy=".35"><stop offset="0" stop-color="#8fd0ff"/><stop offset=".5" stop-color="#3f78e0"/><stop offset="1" stop-color="#243a9c"/></radialGradient></defs>'
if __name__=='__main__':
    front();F=O[:];O.clear();back();path(head(),grad('#f4d59c','#f3b3bd'),'#b98a6a',1,op=.0);B=O[:]
    open('design/illustration.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="100 20 1700 1700">{defs}<rect x="0" y="0" width="2000" height="1800" fill="#e6e4f3"/><g>{"".join(F)}</g><g transform="translate(850 0)">{"".join(B)}</g></svg>')
