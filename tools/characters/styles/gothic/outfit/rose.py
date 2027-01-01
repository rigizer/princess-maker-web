# ------------------------------------------------------------------ prop: a long-stemmed rose with a small sealed letter tied to it (bone prop_right)
MP=np.array(hand_frame('right'));pw={'prop_right':1.};tr=lambda x,y,z:(MP@np.array([x,y,z,1.]))[:3];PX,PY,PZ=[unit(MP[:3,i]) for i in range(3)]
RS_=dict(json.load(open(H+'/rose.json')));o=np.array(RS_['at']);UPP=unit(PX*RS_['up'][0]+PY*RS_['up'][1]+PZ*RS_['up'][2]);OUT_=unit(PX*RS_['face'][0]+PY*RS_['face'][1]+PZ*RS_['face'][2]);OUT_=unit(OUT_-UPP*(OUT_@UPP));SD=np.cross(UPP,OUT_);c0=tr(*o);b_=lambda h,x=0.,y=0.:c0+UPP*h+SD*x+OUT_*y
hs=np.linspace(-RS_['below'],RS_['above'],8);ctr=np.array([b_(h,.004*math.sin(h*16)) for h in hs]);a5=np.arange(6)/6*2*PI;n5=np.cos(a5)[:,None]*SD+np.sin(a5)[:,None]*OUT_;G_=np.array([c+n5*.0027 for c in ctr]);add('stem',G_,np.stack([reg(R_['stem'],np.linspace(0,1,7),v) for v in np.linspace(1,0,8)]),TRIM,np.stack([n5]*8),pw,True,line=.6)
top=ctr[-1];rose('rose',top-UPP*.003,unit(UPP+OUT_*RS_['nod']),RS_['r'],pw,petals=((3,.28,.02,0),(4,.55,.22,.15),(5,.88,.52,.50)),seed=9,res=(5,5),X0=SD)
rose('rosecup',top-UPP*.006,UPP,RS_['r']*.5,pw,petals=(),seed=2)
for h,sd,l in((.86,1,.034),(.66,-1,.038),(-.75,1,.030)):
    q=b_(RS_['above']*h if h>0 else RS_['below']*h);leaf('leaf',q,unit(SD*sd*.9+UPP*.55+OUT_*.25),unit(UPP*.6+OUT_),l,.0115,pw)
for k in range(5):a=k/5*2*PI;d=SD*math.cos(a)+OUT_*math.sin(a);leaf('leaf',top-UPP*.004+d*.004,unit(d+UPP*.15),unit(UPP-d*.3),.018,.0045,pw)
kb=b_(-RS_['knot']);rbow('propbow',kb+OUT_*.005,SD,UPP,OUT_,.036,pw,nu=6,nv=4,spread=.22,tl=.9,nt=4)
def letter(c,X,Y,Zo,w,h):
    """small folded letter, both faces, sealed in front"""
    for fc,zz in((1,.0011),(-1,-.0011)):
        G_=np.array([[c+X*u*w/2+Y*v*h/2+Zo*(zz+.0016*(1-u*u)*fc) for u in(-1,0,1)] for v in(1,0,-1)]);add('letter',G_,np.stack([reg(R_['letter'],np.array([0,.5,1.]),v) for v in(0,.5,1)]),TRIM,np.tile(Zo*fc,(3,3,1)),pw)
    disc('letterseal',c+Zo*.0030-Y*h*.02,X,Y,Zo,.0094,.0036,pw,seed=5,ng=12)
PD=json.load(open(P.BODY+'/poses_delta.json'))['idle'];from mathutils import Quaternion as _Q
qt=_Q()
for b in('hips','spine','chest','upperChest','rightShoulder','rightUpperArm','rightLowerArm','rightHand'):
    if b in PD:x_,y_,z_,w_=PD[b];qt=qt@_Q((w_,x_,-z_,y_))
inv=np.array(qt.inverted().to_matrix());LR=math.radians(RS_['letter_turn']);LX,LY=inv@np.array([math.cos(LR),0,math.sin(LR)]),inv@np.array([-math.sin(LR),0,math.cos(LR)]);LZ=inv@np.array([0,-1.,0]);LS=RS_['letter_size'];LC=ctr[0]+inv@np.array(RS_['letter_at'])
letter(LC,LX,LY,LZ,*LS);tp=LC+LY*LS[1]*.46;cord=np.array([ctr[0]+UPP*.006,(ctr[0]+tp)/2+LZ*.002,tp]);G_=np.array([c+n5*.0014 for c in cord]);add('stem',G_,np.tile(np.array(reg(R_['goldband'],np.array([.5]),.5))[None],(3,7,1)),TRIM,np.stack([n5]*3),pw,True,line=.3)
