# ---------------------------------------------------------------- ankle boot: the shared shoe up to its throat, then a laced shaft (run once per foot by build.py)
_b=R_['boot'];_mid=_b[1]+250;P.M['shoe']=(_b[0],_mid,_b[2],_b[3]);P.M['sole']=(_b[0],_b[3]-60,_b[2],_b[3]);n0_=len(F);_t=open(H+'/shoe.py').read();_i=_t.index('# instep strap');_j=_t.index('fbox=lambda')
_keep=add
def add(name,*a,**k):
    if name!='shoetrim':_keep(name,*a,**k)
exec(compile(_t[:_i],'shoe.py','exec'));add=_keep;recolour(n0_,TRIM)
exec(compile(_t[_j:],'shoe.py','exec'));FEET=[*FEET,dict(min=[-.2,-.2,-.01],max=[.2,.2,.170])]
def legrow(z,g):
    c0=JT[nm+'LowerLeg']*((z-.09)/(.4374-.09))+JT[nm+'Foot']*(1-(z-.09)/(.4374-.09));o=[]
    for a_ in aa:
        d=Vector((math.sin(a_),-math.cos(a_),0));h=LB.ray_cast(Vector((c0[0],c0[1],z))+d*.12,-d,.12);o.append(np.array([c0[0],c0[1],z])+np.array(d)*((.12-h[3] if h[0] else .03)+g))
    o=np.array(o);return (o+np.roll(o,1,0)+np.roll(o,-1,0))/3
LB=BVHTree.FromPolygons(vec,[f for f in BF if min(sum(x for n,x in BW[i].items() if n in(nm+'Foot',nm+'LowerLeg',nm+'Toes')) for i in f)>.5 and BV[list(f)][:,2].max()<.32])
T0=np.array([outfoot(p,.0030) for p in T_]);r1=legrow(.100,.0062);G_=np.array([T0,np.array([outfoot(p,.0040) for p in T0*.5+r1*.5]),r1,legrow(.122,.0060),legrow(.150,.0062),legrow(.178,.0068),legrow(.198,.0078)]);nn=gnorm(G_,True);ce_=G_.mean(1,keepdims=True);nn=nn if (nn*(G_-ce_)).sum()>0 else -nn
bwf=lambda v,i=0,j=0:(lambda t:norm({nm+'Foot':1-t,nm+'LowerLeg':t}))(float(ss(.070,.125,v[2])))
add('boot',G_,np.stack([reg((_b[0],_b[1],_b[2],_mid),au,1-v) for v in(0,.16,.32,.46,.64,.84,1.)]),TRIM,unit(nn*.7+unit((G_-ce_)*[1,1,0])*.3),bwf,True)
tr_=G_[-1];n_=unit((tr_-tr_.mean(0))*[1,1,0]);band('boottrim',tr_-[0,0,.002],n_,np.tile([0,0,1.],(NA,1)),.0075,.0024,'goldband',wf={nm+'LowerLeg':1.})
frillat('bootlace','laces',R_['laces'],lambda p:np.stack([np.interp(np.mod(p,2*PI),np.append(aa,2*PI),np.append(tr_[:,i],tr_[0,i])) for i in range(3)],-1),np.array([0,0,-1.]),lambda p:np.stack([np.sin(p),-np.cos(p),0*p],-1),.016,.0080,.0022,3,(0,1.),lambda v,i=0,j=0:{nm+'LowerLeg':1.})
