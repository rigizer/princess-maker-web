"""Textures of the outfit. Cloth shading is computed from the same fold fields that shape the mesh (numpy); borders, stars,
seams and bows are vector drawings rasterised by the browser and laid on top. Writes tex/*.png"""

import os
H=os.path.dirname(os.path.abspath(__file__));exec(compile(open(H+'/paintkit.py').read(),'paintkit.py','exec'))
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
    blouse_art(R['blouse'])
    collar_art(R['collar'])
    gem_art(R['gem'])
    begin(R['gold'],GO);end();begin(R['ivory'],'#fff8ec');end()
    r=R['goldband'];begin(r,'#efc067');x0,y0,x1,y1=r;path(f'M{x0} {y0+7}H{x1}',st='#fff3c8',w=6);path(f'M{x0} {y1-2}H{x1}',st='#cf9140',w=5);end()
    bowset(R,'#fffdf7','#f0dfe6','#dcc2d4','#bf9fbe',('#fffaf2','#f6e8e8'),GO,True)
    rs={k[1:]:v for k,v in R.items() if k in('rloop','rtail','rknot')};bowset(rs,'#ffe3e4','#ee9db2','#d9768f','#b85277',('#f8bcc8','#f09db1'),'#ffe9e4',True)
    rribbon_art(R['rribbon'])
    tights_art(R['tights'])
    border(R['border'])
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
    ribbon_art(M['ribbon'])
    # shoe: u toe 0 .. heel 1, v throat 0 .. sole 1; soft leather with one gloss spot on the toe
    shoe_art(M['shoe'])
    sole_art(M['sole'])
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
if __name__=='__main__':
    render(trim,'gown_trim','#f8efee');render(main_,'gown_main','#e9e7f6')
