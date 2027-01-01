# Navigator's cap (run by build.py): band that follows the hair, soft crown, short visor, cord, compass badge, ribbon tails. All on the head bone.
import importlib.util as _iu
_sp=_iu.spec_from_file_location('caprim',H+'/../hair/caprim.py');K=_iu.module_from_spec(_sp);_sp.loader.exec_module(K)
HEADW={'head':1.};na=36;ca=np.arange(na)/na*2*PI;cd=lambda a:np.cos(a)[...,None]*K.FX+np.sin(a)[...,None]*K.LX
rb0=K.rim(ca);rb0=.5*rb0+.5*rb0.mean();rb0=np.maximum(rb0,K.rim(ca)+.0015);cp=lambda r,h:K.CC_+K.AX*h+cd(ca)*np.broadcast_to(r,(na,))[:,None]
CD=cd(ca)
BH=.0250;h0=K.H0-.0015
rows=[(rb0+.0005,h0-.0005),(rb0+.0035,h0),(rb0+.0040,h0+.002),(rb0+.0040,h0+BH*.5),(rb0+.0045,h0+BH)]
put('capband',np.stack([cp(r,h) for r,h in rows]),rect(MM_['capband'],np.arange(na+1)/na,(.99,.97,.93,.5,.02)),MAIN,HEADW,np.stack([CD*.3-K.AX,CD-K.AX*.3,CD,CD,CD]),True,line=.8)
for h,t in((h0+.0035,.0022),(h0+BH-.002,.0024)):
    C_=cp(rb0+.0042,h);strap('capband',C_,CD,np.tile(K.AX,(na,1)),.0042,t,RR['goldband'],TRIM,1,HEADW,line=.3)
# crown: springs out over the band, a soft rolled edge, slightly sunken top that is higher in front
fr_=.5+.5*np.cos(ca);so=.0016*np.cos(ca*5+.6)+.0010*np.cos(ca*9)
R1=rb0.mean()
prof_=[(rb0+.0035,BH-.001),(rb0+.0095,BH+.0015+.002*fr_),(R1+.0185+so,BH+.0075+.008*fr_),(R1+.0225+so,BH+.0145+.011*fr_),(R1+.0200+so,BH+.0250+.013*fr_),(R1*.86,BH+.0330+.014*fr_),(R1*.48,BH+.0385+.011*fr_),(R1*.02,BH+.0400+.006)]
Gc=np.stack([cp(r,0)+K.AX*(h0+np.broadcast_to(h,(na,)))[:,None] for r,h in prof_])
OC=np.stack([CD-K.AX*.6,CD-K.AX*.8,CD-K.AX*.25,CD+K.AX*.15,CD*.5+K.AX,CD*.1+K.AX,CD*.05+K.AX,CD*0+K.AX])
put('capside',Gc[:4],rect(RR['capside'],np.arange(na+1)/na,(1,.72,.25,0)),TRIM,HEADW,OC[:4],True,line=.9)
cr=RR['crown'];cx_,cy_=(cr[0]+cr[2])/2,(cr[1]+cr[3])/2;rr_=(1.,.90,.72,.40,.02);ac=np.append(ca,0);put('crown',Gc[3:],np.stack([np.stack([cx_+np.sin(ac)*q*158,cy_-np.cos(ac)*q*158],-1) for q in rr_]),TRIM,HEADW,OC[3:],True,line=np.array([.9,.6,.3,.2,0])[:,None]*np.ones(na))
a=ca;tube('capcord',K.CC_+K.AX*0+cd(ca)*(R1+.0227+so)[:,None]+K.AX*(h0+BH+.0145+.011*fr_)[:,None],.0013,HEADW,5,1,True)
# visor: a short curved leaf, upper and lower face
va=np.linspace(-1.02,1.02,19);rv=np.interp(np.mod(va,2*PI),np.append(ca,2*PI),np.append(rb0,rb0[0]));G=[]
for t in np.linspace(0,1,5):
    ex=.0385*np.sqrt(np.maximum(0,1-(np.abs(va)/1.02)**2.6));dr=ex*t;G.append(K.CC_+cd(va)*(rv+.0030+dr)[:,None]+K.AX*(h0+.0035-.52*dr-3.2*dr*dr)[:,None])
G=np.array(G);ov=K.AX+cd(va)*.5;put('visor',G,rect(MM_['visor'],np.linspace(0,1,19),np.linspace(0,1,5)),MAIN,HEADW,np.stack([ov]*5),line=np.array([.2,.3,.4,.6,1])[:,None]*np.ones(19));put('visor',G-K.AX*.0030,rect(MM_['visor'],np.linspace(0,1,19),np.linspace(.9,1,5)),MAIN,HEADW,-np.stack([ov]*5),line=0.,lit=.5)
put('visor',np.stack([G[-1]+K.AX*.0008,G[-1]+cd(va)*.0016-K.AX*.0012,G[-1]-K.AX*.0036]),rect(RR['goldband'],np.linspace(0,1,19),(0,.5,1)),TRIM,HEADW,np.stack([K.AX*.8+cd(va)*.6,cd(va),cd(va)-K.AX]),line=.6)
# chin cord above the visor, side buttons
vc=np.linspace(-1.18,1.18,23);rc=np.interp(np.mod(vc,2*PI),np.append(ca,2*PI),np.append(rb0,rb0[0]));C_=K.CC_+cd(vc)*(rc+.0062)[:,None]+K.AX*(h0+.0085-.002*np.cos(vc))[:,None];tube('capcord',C_,.0021*(1+.16*np.cos(np.arange(23)*PI)),HEADW,6,1)
for k in(0,-1):button(C_[k],cd(vc)[k],.0062,HEADW,K.AX)
# badge: a compass star with a coral centre
bc=K.CC_+K.FX*(np.interp(0,ca,rb0)+.0062)+K.AX*(h0+.0195);zb_=unit(K.FX+K.AX*.05);xb=unit(np.cross(K.AX,zb_));xb=xb if xb[0]>0 else -xb;yb=unit(np.cross(zb_,xb));yb=yb if yb@K.AX>0 else -yb
def compass_star(c,X,Y,Zo,r,d,w,name):
    """eight points, long and short, faceted"""
    vs=[]
    for i in range(16):
        q=(r if i%4==0 else r*.60 if i%4==2 else r*.26);a_=i*PI/8;vs.append(c+(X*math.sin(a_)+Y*math.cos(a_))*q)
    top=c+Zo*d
    for i in range(16):
        t=[top,vs[i],vs[(i+1)%16]];n_=np.cross(t[1]-t[0],t[2]-t[0]);t=t if n_@Zo>0 else [t[0],t[2],t[1]];k=(.16 if (i%2==0) else .62);rawadd(name,t,[(0,1,2)],[[((16+32*(1 if i%2==0 else 5))/256*P.TX,(k-.06)*P.TX)]*3],METAL,w,line=0.)
compass_star(bc,xb,yb,zb_,.0190,.0058,HEADW,'badge')
tube('badge',bc+zb_*.0006+np.outer(np.sin(np.arange(16)/16*2*PI),xb)*.0112+np.outer(np.cos(np.arange(16)/16*2*PI),yb)*.0112,.0011,HEADW,5,1,True)
# two short coral ribbon tails at the back
th_=PI-.10
for sg,ln in((1,.088),(-1,.070)):
    a0=PI-sg*.13;r0=float(np.interp(a0,ca,rb0));p0=K.CC_+cd(np.array([a0]))[0]*(r0+.0045)+K.AX*(h0+.006);G=[]
    for t in np.linspace(0,1,8):
        out_=.026*math.sin(PI*.8*t)+.006*t;c=p0+np.array([sg*(.004+.020*t),out_*1.0+.020*t,-ln*t*1.02]);wd=.0065+.0045*t;tw=.35*math.sin(t*4+sg)
        G.append([c+np.array([u*wd*math.cos(tw),u*wd*math.sin(tw)*.6,(.010*(1-abs(u)) if t==1 else 0)]) for u in(-1,0,1)])
    put('captail',np.array(G),rect(RR['coral'],(.05,.5,.95),np.linspace(.03,.97,8)),TRIM,HEADW,np.array([0,1.,.1]),line=.6,both=True)
