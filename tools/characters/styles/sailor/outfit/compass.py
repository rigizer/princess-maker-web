# Pocket compass in her left hand (run by build.py): brass case, painted dial, raised lid, ring. Bone prop_left.
MH=np.array(hand_frame('left'));PW={'prop_left':1.};hp=lambda v:np.asarray(v,float)@MH[:3,:3].T+MH[:3,3];hv=lambda v:np.asarray(v,float)@MH[:3,:3].T
# palm frame: +Y to the fingers, -Z out of the palm. The case lies on the palm, its dial looks away from the palm
CP=np.array([.002,.018,-.0150]);XC,YC,ZC=np.array([1.,0,0]),np.array([0,1.,0]),np.array([0,0,-1.]);CR=.0290;nq=26;aq=np.arange(nq)/nq*2*PI;cq=np.outer(np.cos(aq),YC)+np.outer(np.sin(aq),XC)
def lathe(name,c,X,Y,Zo,prs,sw,n=nq,mat=None):
    a=np.arange(n)/n*2*PI;d=np.outer(np.cos(a),Y)+np.outer(np.sin(a),X);G=np.stack([c+d*r+Zo*h for r,h,*_ in prs]);o=np.stack([d*q[2]+Zo*q[3] for q in prs]);u=(sw*32+16)/256*P.TX;sh_=.5-.38*np.cos(np.append(a,0)-.9);uv=np.stack([np.stack([np.full(n+1,u),(.12+.62*sh_*abs(q[2])+.25*(1-abs(q[2]))*.5)*P.TX],-1) for q in prs]);put(name,hp(G),uv,METAL,PW,hv(o),True,line=0.)
lathe('compass',CP,XC,YC,ZC,[(.002,-.0060,0,-1),(CR*.80,-.0060,.3,-1),(CR,-.0025,1,-.3),(CR*1.03,.0015,1,.2),(CR,.0050,.8,.6),(CR*.86,.0052,0,1),(CR*.84,.0030,-.8,.5)],0)
dr_=RR['dial'];kx,ky=(dr_[0]+dr_[2])/2,(dr_[1]+dr_[3])/2;G=np.stack([CP+cq*CR*.85*q+ZC*.0031 for q in(1.,.5,.02)]);aa_=np.append(aq,0);put('dial',hp(G),np.stack([np.stack([kx+np.sin(aa_)*q*122,ky-np.cos(aa_)*q*122],-1) for q in(1.,.5,.02)]),TRIM,PW,hv(np.broadcast_to(ZC,G.shape)),True,line=0.)
# needle
for sg,sw in((1,3),(-1,2)):
    d=unit(YC*math.cos(.6)+XC*math.sin(.6))*sg;e=np.cross(ZC,d);b=CP+ZC*.0046;vs=[hp(b+d*.0195),hp(b+e*.0032),hp(b-e*.0032),hp(b+ZC*.0014)];
    for t in((0,1,3),(0,3,2)):
        q=[vs[i] for i in t];n_=np.cross(q[1]-q[0],q[2]-q[0]);q=q if n_@hv(ZC)>0 else [q[0],q[2],q[1]];rawadd('compass',q,[(0,1,2)],[[((sw*32+16)/256*P.TX,(.25 if t[1]==1 else .6)*P.TX)]*3],METAL,PW,line=0.)
# lid, open on a hinge at the far side (towards the fingertips), leaning back
hinge=CP+LIDDIR*(CR*1.02)+ZC*.0045;la=math.radians(112);LY=unit(-LIDDIR*math.cos(la)+ZC*math.sin(la));LZ=unit(LIDDIR*-math.sin(la)-ZC*math.cos(la));LZ=LZ if LZ@(CP-hinge)>0 else -LZ;LX_=np.cross(LY,LZ);LC=hinge+LY*CR*1.02
lathe('compass',LC,LX_,LY,LZ,[(.002,-.0052,0,-1),(CR*.55,-.0050,.2,-1),(CR*.90,-.0030,.7,-.8),(CR*1.02,.0010,1,0),(CR*.97,.0030,.3,1),(CR*.90,.0020,-.5,.8),(CR*.86,-.0010,-.3,1),(.002,-.0014,0,1)],1)
compass_star_=lambda c,X,Y,Z,r,d:compass_star(hp(c),hv(X),hv(Y),hv(Z),r,d,PW,'compass')
compass_star_(LC-LZ*.0050,-LX_,LY,-LZ,.0190,.0030);compass_star_(LC-LZ*.0012,LX_,LY,LZ,.0170,.0022)
e=LIDDIR;rc_=CP-e*(CR+.0085);a=np.arange(14)/14*2*PI;tube('compass',hp(rc_+np.outer(np.cos(a),e)*.0075+np.outer(np.sin(a),unit(np.cross(ZC,e)))*.0075),.0014,PW,5,0,True);lathe('compass',CP-e*(CR+.001),np.cross(e,ZC),ZC,-e,[(.0036,-.002,1,0),(.0042,.0020,1,.3),(.0005,.0032,0,1)],1,8)
