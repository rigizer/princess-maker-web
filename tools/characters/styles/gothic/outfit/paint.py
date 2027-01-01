"""Pictures of the outfit. Fold shading comes from the same fields as the mesh; cords, motifs, seams and the stamped seal are vector
drawings laid on top. Writes tex/gown_main.png and tex/gown_trim.png"""
import os
H=os.path.dirname(os.path.abspath(__file__));exec(compile(open(H+'/paintkit.py').read(),'paintkit.py','exec'))
GO,GL,GD='#dcae58','#ffe7a8','#a8752e'
PL=dict(top='#3b2838',mid='#574058',hem='#4c364c',sh='#3a2739',dp='#261826',hi='#7b6079')                 # plum-black cloth: the lit tone is well above the crease
CRM=dict(top='#f3e2d6',mid='#fff6e8',hem='#fdeedd',sh='#e6cfd0',dp='#c6a3b0',hi='#fffdf6')                 # letter paper
IV=dict(top='#dad9e3',mid='#fafaf7',hem='#eeedf2',sh='#bfbed4',dp='#8d89aa',hi='#ffffff')                  # starched white linen of the cape: cooler and whiter than any skin
MN=dict(top='#cfc4cb',mid='#f4eef1',hem='#e6dce1',sh='#b9a6b0',dp='#85707e',hi='#ffffff')                  # multiplied by the dress colour
fld=lambda k:(lambda u,v:P.G[k](P.ufi(u,P.KU.get(k,0.)),v))
def rosette(x,y,r,c,w,op=1,kx=1.,leaves=True):
    """rose drawn as a wound line with two leaves"""
    t=np.linspace(0,1,40);a=t*2.35*2*PI+.6;q=r*(.10+.90*t**.9);pts=[(x+kx*q_*math.cos(a_),y+q_*math.sin(a_)*(1-.06*math.sin(3*a_))) for a_,q_ in zip(a,q)];path('M'+'L'.join('%.1f %.1f'%p for p in pts),st=c,w=w,op=op)
    if leaves:
        for s in(-1,1):path(f'M{x+s*kx*r*1.05:.1f} {y+r*.25:.1f}Q{x+s*kx*r*1.6:.1f} {y-r*.55:.1f} {x+s*kx*r*2.15:.1f} {y+r*.10:.1f}Q{x+s*kx*r*1.6:.1f} {y+r*.75:.1f} {x+s*kx*r*1.05:.1f} {y+r*.25:.1f}Z',c,op=op)
def envelope(x,y,w,h,c,lw,fill='none',op=1,rot=0):
    O.append(f'<g transform="rotate({rot} {x:.1f} {y:.1f})" opacity="{op}">');path(f'M{x-w/2:.1f} {y-h/2:.1f}h{w}v{h}h{-w}Z',fill,c,lw);path(f'M{x-w/2:.1f} {y-h/2:.1f}L{x:.1f} {y+h*.10:.1f}L{x+w/2:.1f} {y-h/2:.1f}',st=c,w=lw);O.append('</g>')
def lace(r,n,thin=False):
    """cream lace: net of eyelets between two cords, one scallop a gather"""
    x0,y0,x1,y1=r;h=y1-y0;s=(x1-x0)/n;begin(r)
    path(f'M{x0-9} {y0+h*.10:.1f}H{x1+9}',st='#d9bdbd',w=h*.05);path(f'M{x0-9} {y0+h*.40:.1f}H{x1+9}',st='#e0c6c4',w=h*.035)
    for i in range(n):
        x=x0+(i+.5)*s;O.append(f'<ellipse cx="{x:.1f}" cy="{y0+h*.25:.1f}" rx="{s*.13:.1f}" ry="{h*.075:.1f}" fill="#9b7886"/>')
        for dx,dy,q in((0,.60,.17),(-.30,.58,.10),(.30,.58,.10)):O.append(f'<ellipse cx="{x+dx*s:.1f}" cy="{y0+h*dy:.1f}" rx="{s*q:.1f}" ry="{h*q*.75:.1f}" fill="#a98795" opacity=".85"/>')
        path(f'M{x-s*.5:.1f} {y0+h*.74:.1f}Q{x:.1f} {y0+h*1.04:.1f} {x+s*.5:.1f} {y0+h*.74:.1f}',st='#fffdf6',w=h*.07)
    end()
def trim():
    R=P.R;CAN.clear();F=lambda k,key,c,**q:field('gown_trim',R[k],fld(key),c,**q)
    F('tier2','tier2',PL,ticks=60,tl=.2,delta=.003,blur=2.2);F('lace','lace',CRM,delta=.003,blur=1.2);F('laces','laces',CRM,delta=.003,blur=1.)
    F('neckfrill','neckfrill',CRM,delta=.004,blur=1.);F('cape','cape',IV,delta=.004,blur=5.,core=.5)
    # tier 2: tone-on-tone roses in the cloth, a gold cord and a row of small gold letters and roses above the hem
    r=R['tier2'];x0,y0,x1,y1=r;begin(r);rng=np.random.default_rng(3)
    for i in range(26):
        for j in range(3):
            x=x0+(i+.5*(j%2)+rng.uniform(-.1,.1))*(x1-x0)/26;y=y0+150+j*82+rng.uniform(-8,8);rosette(x,y,17,'#8d7189',3.0,.75)
    path(f'M{x0-9} {y1-13}H{x1+9}',st=GO,w=8);path(f'M{x0-9} {y1-15}H{x1+9}',st=GL,w=2.2);path(f'M{x0-9} {y1-33}H{x1+9}',st=GO,w=2.6)
    n=32
    for i in range(n):
        x=x0+(i+.5)*(x1-x0)/n
        if i%2:envelope(x,y1-64,34,23,GO,2.8)
        else:rosette(x,y1-64,12,GO,2.8)
    end()
    for k,n in(('lace',39),('laces',17)):lace(R[k],n)
    r=R['neckfrill'];begin(r);path(f'M{r[0]-9} {r[3]-7}H{r[2]+9}',st='#fffdf6',w=7);path(f'M{r[0]-9} {r[3]-20}H{r[2]+9}',st='#c9a8b0',w=2.5);end()
    r=R['border'];x0,y0,x1,y1=r;h=y1-y0;begin(r,grad('#4d3857','#372641'));path(f'M{x0-9} {y0+8}H{x1+9}',st=GO,w=9);path(f'M{x0-9} {y0+6}H{x1+9}',st=GL,w=2.5);path(f'M{x0-9} {y1-12}H{x1+9}',st=GO,w=15);path(f'M{x0-9} {y1-15}H{x1+9}',st=GL,w=4)
    for i in range(20):                                                    # tips of the points fall on 0, .4, .8 of the picture
        x=x0+i*(x1-x0)/20;cy=y0+h*.47
        for X in((x,x+2048) if i==0 else (x,)):
            if i%2==0:rosette(X,cy,17,'#f0c977',4.2,kx=1.25)
            else:O.append(f'<ellipse cx="{X:.1f}" cy="{cy:.1f}" rx="8" ry="6.5" fill="#f0c977"/>')
    end()
    # cape: an envelope of white linen: a sewn flap whose point lies above the seal, a plum ribbon run through the edge, lace at the neck
    r=R['cape'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda p,v:(x0+float(P.uf(p,P.KU['cape']))*w,y0+v*h);begin(r);L=lambda A:'M'+'L'.join('%.1f %.1f'%q for q in A)
    for s in(-1,1):                                                            # soft folds from the shoulder toward the point
        for a,b,q,o_ in((.80,.30,15,.75),(.52,.16,11,.6),(1.25,1.12,13,.6),(1.75,1.72,15,.6),(2.30,2.45,13,.6)):soft(blade(U(s*a,.10),U(s*b,.80),q),'#a29fbe',7,o_);soft(blade(U(s*(a+.10),.12),U(s*(b+.07),.78),q*.7),'#ffffff',5,.9)
    for c,sp in((0.,1.02),(PI,.95)):                                           # front and back flap
        for s in(-1,1):
            t=np.linspace(0,1,14);e=[U(c*(1 if s<0 else -1)+s*sp*k if c else s*sp*k,.60-.47*k**.92) for k in t];n_=[(x,y+26) for x,y in e];soft(L(e)+'L'+L(n_[::-1])[1:]+'Z','#8f8bae',6,.75);path(L(e),st='#77719a',w=5);path(L([(x,y-4) for x,y in e]),st='#ffffff',w=3);path(L([(x,y-13) for x,y in e]),st='#9a5570',w=3,ex='stroke-dasharray="9 7"')
    O.append(f'<rect x="{x0-9}" y="{y0-9}" width="{w+18}" height="{h*.07+9:.1f}" fill="#8984a6"/>');path(f'M{x0-9} {y0+h*.07:.1f}H{x1+9}',st='#5b5375',w=4)
    nl=46
    for i in range(nl):x=x0+(i+.5)*w/nl;O.append(f'<ellipse cx="{x:.1f}" cy="{y0+h*.075:.1f}" rx="{w/nl*.52:.1f}" ry="{h*.065:.1f}" fill="#ffffff" stroke="#8a84a8" stroke-width="2.6"/><ellipse cx="{x:.1f}" cy="{y0+h*.085:.1f}" rx="{w/nl*.17:.1f}" ry="{h*.022:.1f}" fill="#6d6488"/>')
    O.append(f'<rect x="{x0-9}" y="{y0+h*.775:.1f}" width="{w+18}" height="{h*.115:.1f}" fill="#553f58"/>');path(f'M{x0-9} {y0+h*.775:.1f}H{x1+9}M{x0-9} {y0+h*.89:.1f}H{x1+9}',st=GO,w=5)
    path(f'M{x0-9} {y0+h*.755:.1f}H{x1+9}M{x0-9} {y0+h*.912:.1f}H{x1+9}',st='#8d87a8',w=2.4,ex='stroke-dasharray="8 6"')
    for i in range(36):rosette(x0+(i+.5)*w/36,y0+h*.8325,9,'#e9c98a',2.6)
    rng=np.random.default_rng(12)
    for row,(v,ps) in enumerate(((.50,((-1.75,-.95),(.95,1.75),(2.3,3.1),(-3.1,-2.3))),(.62,((-1.85,-1.05),(1.05,1.85),(2.4,3.05),(-3.05,-2.4))),(.74,((-1.7,-1.1),(1.1,1.7),(2.5,3.0),(-3.0,-2.5))))):
        for a,b in ps:
            X=np.arange(U(a,v)[0],U(b,v)[0],5.5);y=y0+v*h;q='M'+'L'.join('%.1f %.1f'%(x,y+rng.uniform(-6,6)*(1 if i%7 else .2)) for i,x in enumerate(X));path(q,st='#a5a0c0',w=1.7,op=.7)
    end()
    r=R['corset'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;X=lambda u:x0+u*w;Y=lambda v:y0+v*h;begin(r,grad('#5d445c','#3e2a3d',mid=(.45,'#503950')));soft(f'M{X(.30)} {y0-9}H{X(.62)}V{y1+9}H{X(.34)}Z','#3a2843',30,.8);soft(f'M{X(.10)} {y0-9}H{X(.20)}V{y1+9}H{X(.13)}Z','#8b6f88',20,.75);soft(f'M{X(.80)} {y0-9}H{X(.90)}V{y1+9}H{X(.80)}Z','#806680',20,.5)
    for u in(.115,.245,.40,.56,.72,.86):path(f'M{X(u)} {y0}Q{X(u-.012)} {Y(.55)} {X(u)} {y1}',st='#2c1d35',w=5);path(f'M{X(u)+6} {y0}Q{X(u-.012)+6} {Y(.55)} {X(u)+6} {y1}',st='#8f7a9b',w=2.4,op=.8)
    for v in np.linspace(.14,.86,6):path(f'M{X(0)} {Y(v+.06)}L{X(.05)} {Y(v-.05)}M{X(0)} {Y(v-.05)}L{X(.05)} {Y(v+.06)}',st=GO,w=6);O.append(f'<circle cx="{X(.052):.1f}" cy="{Y(v):.1f}" r="0" fill="{GL}"/>')
    for u,v,q in((.18,.45,26),(.325,.50,24),(.64,.5,24),(.79,.5,24)):rosette(X(u),Y(v),q,'#9a84a6',3.4,.7)
    end()
    r=R['collar'];x0,y0,x1,y1=r;begin(r,grad('#5a4259','#3a2739'))
    for i in range(22):x=x0+(i+.5)*(x1-x0)/22;path(f'M{x} {y0}V{y1}',st='#35253e',w=3,op=.8);path(f'M{x+4} {y0}V{y1}',st='#8b7697',w=2.2,op=.7)
    end()
    r=R['goldband'];begin(r,'#e3b45e');x0,y0,x1,y1=r;path(f'M{x0} {y0+7}H{x1}',st='#fff0bf',w=6);path(f'M{x0} {y1-2}H{x1}',st='#a87031',w=6);end()
    begin(R['gold'],GO);end();r=R['sgold'];begin(r,grad('#ffe9b0','#b8803a'));end();begin(R['tights'],'#3a2433');end();begin(R['welt'],'#4b2a3a');end();begin(R['sole'],'#33233c');end()
    for k in('ribbon','sleeveband','hatband'):
        r=R[k];x0,y0,x1,y1=r;h=y1-y0;begin(r,grad(*(('#5a4259','#3d2a3d') if k!='hatband' else ('#c0506a','#8e2f49'))))
        for i in range(26):soft(blade((x0+(i+.5)*(x1-x0)/26+(i*7)%9,y0-3),(x0+(i+.3)*(x1-x0)/26,y1+3),7),'#32223b' if k!='hatband' else '#6f2038',2,.5)
        if k=='sleeveband':path(f'M{x0} {y0+7}H{x1}M{x0} {y1-7}H{x1}',st=GO,w=7);path(f'M{x0} {y0+5}H{x1}M{x0} {y1-9}H{x1}',st=GL,w=2)
        end()
    rs={k:R[k] for k in('loop','tail','knot')};bowset(rs,'#86697f','#3f2a3d','#2f1f2f','#211421',('#5d455a','#48324a'),'#d8ab58')
    # wax: a pressed rose in a ring, lit from the upper left
    r=R['seal'];x0,y0,x1,y1=r;cx,cy=(x0+x1)/2,(y0+y1)/2;q=(x1-x0)*.47;begin(r,'#b02a3c')
    O.append(f'<circle cx="{cx}" cy="{cy}" r="{q*1.15}" fill="#a32336"/><circle cx="{cx-q*.05}" cy="{cy-q*.05}" r="{q*.93}" fill="#cf3f50"/>');path(f'M{cx-q*.80} {cy+q*.05}A{q*.82} {q*.82} 0 0 1 {cx+q*.20} {cy-q*.80}',st='#ffb9b4',w=q*.10,ex='filter="url(#b2)"');O.append(f'<circle cx="{cx}" cy="{cy}" r="{q*.69}" fill="#8e1c2e"/><circle cx="{cx+q*.02}" cy="{cy+q*.03}" r="{q*.655}" fill="#bf3546"/>')
    rosette(cx+q*.02,cy+q*.0,q*.27,'#7c1526',q*.085,kx=1.,leaves=True);rosette(cx-q*.01,cy-q*.03,q*.27,'#ec7a80',q*.045,leaves=True);end()
    # boot: soft leather, gloss on the toe, crossed gold lacing down the front (u 0 front .. 1 back)
    r=R['boot'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;ym=y0+250;U=lambda u,v:(x0+u*w,ym+v*(y1-ym));begin(r,grad('#4f394d','#2f1f2e'));soft(D.cr([U(-.1,.18),U(.12,.20),U(.36,.34),U(.62,.36),U(1.05,.28),U(1.05,.46),U(.6,.56),U(.30,.56),U(.10,.52),U(-.1,.48)],True),'#7b6076',16,.9);soft(D.cr([U(-.06,.42),U(.05,.42),U(.10,.50),U(.05,.58),U(-.06,.58)],True),'#efe4f4',3,.95)
    soft(f'M{x0-50} {y1-60}H{x1+50}V{y1+50}H{x0-50}Z','#2a1b32',14,.7);path(f'M{x0} {ym+30}Q{x0+w*.3} {ym+44} {x0+w*.42} {ym+120}T{x1} {ym+130}',st='#2a1b32',w=4);path(f'M{x0} {ym+36}Q{x0+w*.3} {ym+50} {x0+w*.42} {ym+126}T{x1} {ym+136}',st='#7b6076',w=2.2,ex='stroke-dasharray="8 6"')
    soft(f'M{x0+w*.22} {y0-9}H{x0+w*.34}V{ym}H{x0+w*.22}Z','#7b6076',16,.8);soft(f'M{x0+w*.55} {y0-9}H{x0+w*.8}V{ym}H{x0+w*.55}Z','#2f2038',20,.6);path(f'M{x0+w*.075} {y0}V{ym+10}',st='#2a1b32',w=4)
    for k in range(6):v=y0+22+k*40;path(f'M{x0} {v+18}L{x0+w*.055} {v}M{x0} {v}L{x0+w*.055} {v+18}',st=GO,w=6);O.append(f'<circle cx="{x0+w*.06:.1f}" cy="{v:.1f}" r="6" fill="{GL}"/>')
    end()
    r=R['hat'];begin(r,grad('#5f475d','#3d2a3d'));x0,y0,x1,y1=r
    for a,o_ in((.16,.35),(.60,.3)):soft(f'M{x0+(x1-x0)*a} {y0-9}h46v200h-46Z','#86697f',16,o_)
    end();r=R['brim'];begin(r,grad('#4c364b','#5d465c'));path(f'M{r[0]} {r[3]-6}H{r[2]}',st=GO,w=9);end()
    # feather: shaft in the middle, barbs in soft groups, dipped in wine at the tip
    r=R['feather'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;cy=(y0+y1)/2;begin(r,grad('#fff8ea','#fbe3dc',0,0,1,0));soft(f'M{x0+w*.80} {y0-20}H{x1+30}V{y1+20}H{x0+w*.86}Z','#b04a66',20,.95);rng=np.random.default_rng(2)
    for i in range(46):
        x=x0+w*(.02+i/46);c='#d9b9b8' if i<36 else '#8e3450'
        for s in(-1,1):path(f'M{x:.1f} {cy}Q{x+16:.1f} {cy+s*h*.22:.1f} {x+40+rng.uniform(-8,8):.1f} {cy+s*h*.52:.1f}',st=c,w=rng.uniform(1.4,4.2),op=.75)
    path(f'M{x0} {cy}H{x1}',st='#b98a72',w=6);path(f'M{x0} {cy-2}H{x1}',st='#fff6dc',w=2);end()
    # rose petals: three columns, inner to outer; dark throat, light rolled edge
    r=R['rose'];x0,y0,x1,y1=r
    for k,(a,b,c) in enumerate((('#8f1830','#b52743','#d8485c'),('#971a34','#c23350','#e66a78'),('#a11f3a','#cf4059','#f48a92'))):
        q=(x0+k*94,y0,x0+k*94+92,y1);begin(q,grad(c,a,mid=(.45,b)));path(f'M{q[0]-5} {y0+5}H{q[2]+5}',st='#ffc4c2',w=9);soft(blade((q[0]+46,y1),(q[0]+46,y0+40),26),'#7c1128',6,.45);end()
    r=R['leaf'];x0,y0,x1,y1=r;begin(r,grad('#7fa082','#3f6650'));path(f'M{(x0+x1)/2} {y0}V{y1}',st='#b9d0a8',w=5)
    for i in range(6):
        for s in(-1,1):path(f'M{(x0+x1)/2} {y0+50+i*32}l{s*60} -34',st='#a8c49c',w=2.5,op=.8)
    end();begin(R['stem'],grad('#6f9468','#3f6a4c'));end()
    r=R['letter'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;begin(r,grad('#fffaf0','#f6e4d8'));soft(f'M{x0} {y0}L{x0+w/2} {y0+h*.60}L{x1} {y0}V{y0+h*.16}L{x0+w/2} {y0+h*.76}L{x0} {y0+h*.16}Z','#d7b8b4',6,.7)
    path(f'M{x0-4} {y0-4}L{x0+w/2} {y0+h*.58}L{x1+4} {y0-4}Z','#fffdf7','#c39c9c',4);path(f'M{x0} {y1}L{x0+w*.40} {y0+h*.48}M{x1} {y1}L{x0+w*.60} {y0+h*.48}',st='#cfadab',w=3.5);path(f'M{x0+4} {y0+4}H{x1-4}V{y1-4}H{x0+4}Z',st=GO,w=6);end()
def main_():
    M=P.M;CAN.clear();field('gown_main',M['tier1'],fld('tier1'),MN,ticks=52,tl=.26,delta=.004,blur=3.,seed=13);field('gown_main',M['tier3'],fld('tier3'),MN,delta=.003,blur=2.2)
    r=M['tier1'];x0,y0,x1,y1=r;begin(r);soft(f'M{x0-90} {y1-140}H{x1+90}V{y1+60}H{x0-90}Z','#a898a6',20,.45);rng=np.random.default_rng(6)
    for i in range(34):
        for j in range(4):x=x0+(i+.5*(j%2)+rng.uniform(-.12,.12))*(x1-x0)/34;y=y0+330+j*88+rng.uniform(-10,10);rosette(x+1.5,y+2,18,'#8f7285',4.2,.75,kx=.9);rosette(x,y,18,'#ffffff',1.8,.6,kx=.9)
    end()
    r=M['tier3'];x0,y0,x1,y1=r;begin(r);soft(f'M{x0-90} {y0-60}H{x1+90}V{y0+70}H{x0-90}Z','#8a7685',20,.8);path(f'M{x0-9} {y1-16}H{x1+9}',st='#7d6674',w=9);path(f'M{x0-9} {y1-40}H{x1+9}',st='#8d7785',w=3.5);path(f'M{x0-9} {y1-20}H{x1+9}',st='#ffffff',w=2.5,op=.7);end()
    r=M['bodice'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;Y=lambda z:y0+(P.ZBT-z)/(P.ZBT-P.ZBB)*h;X=lambda p:x0+p/PI*w;begin(r,grad('#f4eef2','#e2d6de'));soft(D.cr([(X(.10),Y(1.165)),(X(.55),Y(1.175)),(X(.80),Y(1.125)),(X(.55),Y(1.085)),(X(.20),Y(1.10))],True),'#ffffff',20,1);soft(f'M{X(1.02)} {Y(1.22)}H{X(1.9)}L{X(1.7)} {Y(.92)}H{X(1.12)}Z','#a593a2',30,.8)
    for p,q in((.50,.34),(1.14,.98),(2.0,2.1),(2.5,2.64)):
        c=D.cr([(X(p),Y(1.20)),(X(p+.02),Y(1.11)),(X(q+.02),Y(1.03)),(X(q-.03),Y(.93))]);path(c,st='#8b7886',w=30,op=.45,ex='transform="translate(8 0)" filter="url(#b10)"');path(c,st='#6f5b6a',w=3.4,op=.9);path(c,st='#ffffff',w=8,op=.7,ex='transform="translate(-9 0)" filter="url(#b3)"')
    path(f'M{X(0)} {y0}V{y1}',st='#6f5b6a',w=6);end()
    # sleeve: u 0 and 1 outer side of the arm, .25 front; v shoulder to wrist, elbow at .56
    r=M['sleeve'];x0,y0,x1,y1=r;w,h=x1-x0,y1-y0;U=lambda u,v:(x0+u*w,y0+v*h);begin(r,grad('#f6f0f3','#e9dfe5'));soft(D.cr([U(.38,-.05),U(.36,.3),U(.38,.7),U(.36,1.05),U(.68,1.05),U(.64,.7),U(.66,.3),U(.64,-.05)],True),'#a08c9c',30,.9)
    for m in(.06,1.06):soft(blade(U(m,.10),U(m+.02,1.0),60),'#ffffff',20,1)
    for k in range(10):soft(blade(U(k/10+.03,-.02),U(k/10+.05,.13+.05*(k%3)),26),'#9a8796',4,.75)                              # gathers at the shoulder
    for u,v,l,t,o_ in((.13,.50,.25,.030,.8),(.16,.545,.27,-.004,.9),(.13,.590,.26,-.030,.8),(.62,.52,.26,-.02,.7),(.64,.575,.24,.02,.7),(.90,.53,.20,.02,.55),(.15,.445,.18,.04,.5),(.17,.64,.18,-.04,.5),(.2,.86,.3,.02,.5),(.6,.90,.3,-.02,.5),(.1,.94,.3,-.01,.5)):soft(blade(U(u,v+t),U(u+l,v),20,8),'#8a7685',5,o_);soft(blade(U(u,v+t-.018),U(u+l,v-.016),12,6),'#ffffff',4,.8)
    path(f'M{U(.935,.66)[0]} {U(0,.66)[1]}V{y1}',st='#7a6674',w=4);end()
    bowset(M,'#ffffff','#cbbcc6','#a08c9a','#7d6776',('#f6f0f3','#d6c8d0'),'#ffffff')
    r=M['ribbon'];begin(r,grad('#ffffff','#bba9b5'));end()
def render(f,name,bg):
    O.clear();f();s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048">{DEF}{"".join(O)}</svg>';os.makedirs(H+'/work',exist_ok=True);os.makedirs(H+'/tex',exist_ok=True);p=f'{H}/work/{name}.svg';open(p,'w').write(s);q=f'{H}/work/{name}_ink.png';subprocess.check_call(['node',H+'/svg2png.mjs',p,q,'2048','2048'])
    im=np.ones((2048,2048,3))*hx(bg)
    for (x,y),a in CAN[name]:X0,Y0=max(x,0),max(y,0);b=a[Y0-y:,X0-x:];b=b[:2048-Y0,:2048-X0];im[Y0:Y0+b.shape[0],X0:X0+b.shape[1]]=b
    k=np.asarray(Image.open(q).convert('RGBA'),float)/255;im=im*(1-k[...,3:])+k[...,:3]*k[...,3:];Image.fromarray((im*255+.5).clip(0,255).astype('u1')).save(f'{H}/tex/{name}.png',optimize=True)
if __name__=='__main__':render(trim,'gown_trim','#5a4463');render(main_,'gown_main','#e6dce1')
