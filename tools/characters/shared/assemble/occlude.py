"""Occlusion for the shader (G of the vertex colour), computed from the assembled character in the rest pose.
G multiplies into what the part already has. Only parts that move together hide each other: arm pieces against arm pieces, trunk pieces against trunk pieces.
  skin      sleeves and cuffs on the arms; collar on the neck. Near the neck ring the head's own value is kept, so both sides of the seam agree.
  cloth     near: creases and layers within 7 cm; cast: a cone towards the light from above, tested 38 degrees up within 12 cm and 22 degrees up within 45 cm
  tights    only a short shadow under the real hem: full at the hem, open 5 cm below"""
import math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ARM=('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little')
def ss(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def arm_weight(o):
    gn={g.index:g.name.replace('left','').replace('right','') for g in o.vertex_groups};return np.array([sum(g.weight for g in v.groups if gn[g.group].startswith(ARM)) for v in o.data.vertices])
def free_weight(o):
    """hats, props: they shade nothing and belong to no hem"""
    gn={g.index:g.name for g in o.vertex_groups};return np.array([sum(g.weight for g in v.groups if gn[g.group]=='head' or gn[g.group].startswith(('prop_','hair_'))) for v in o.data.vertices])
def co(o):q=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',q);return q.reshape(-1,3)
def cone(n,spread):
    i=np.arange(n);u=(i+.5)/n;r=np.sqrt(u)*spread;p=i*2.399963;return np.column_stack([r*np.cos(p),r*np.sin(p),np.sqrt(np.maximum(0,1-r*r))])
HEMI,CONE=cone(40,1),cone(16,math.sin(math.radians(22)))
def frame(n):
    a=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]);t=np.cross(a,n);t/=np.linalg.norm(t);return np.array([t,np.cross(n,t),n])
def tree(obs,want,free=False):
    V,F,k=[],[],0
    for o in obs:
        w=arm_weight(o)>.5;fr=free_weight(o)>.5;q=co(o);V+=q.tolist();F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons if all(w[i]==want and not(free and fr[i]) for i in p.vertices)];k+=len(q)
    return BVHTree.FromPolygons(V,F) if F else None
def shade(P,N,T,sky=True,near=.07,lift=.002):
    """0 open .. 1 hidden, for points P with normals N against tree T"""
    out=np.zeros(len(P));memo={}
    for i,(p,n) in enumerate(zip(P,N)):
        key=tuple(np.round(p*5000).astype(int))+tuple(np.round(n*6).astype(int))
        if key in memo:out[i]=memo[key];continue
        o=Vector(p+n*lift);h=0
        for d in HEMI@frame(n):
            r=T.ray_cast(o,Vector(d),near);h+=0 if r[0] is None else 1-r[3]/near
        v=float(ss(.3,1,h/len(HEMI)*1.6))
        if sky:
            fl=math.hypot(n[0],n[1]);c=0
            for el,far in((38,.12),(22,.45)):
                e=math.radians(el);S=np.array([0,0,1.]) if fl<.2 else np.array([n[0]/fl*math.cos(e),n[1]/fl*math.cos(e),math.sin(e)]);D=CONE@frame(S);D=D[D@n>.05]
                if len(D):c=max(c,sum(0 if r[0] is None else 1-(r[3]/far)**4 for r in(T.ray_cast(o,Vector(d),far) for d in D))/len(D)*min(1,len(D)/5))
            v=max(v,float(ss(.3,.7,c)))
        out[i]=memo[key]=v
    return out
def soften(o,v,times=1):
    q=np.round(co(o)*20000).astype(np.int64);_,rep=np.unique(q,axis=0,return_inverse=True);rep=rep.ravel();n=rep.max()+1;c=np.bincount(rep,minlength=n);x=np.bincount(rep,v,minlength=n)/c
    E=np.array([e.vertices[:] for e in o.data.edges]);a,b=rep[E[:,0]],rep[E[:,1]]
    for _ in range(times):s=np.bincount(a,x[b],minlength=n)+np.bincount(b,x[a],minlength=n);k=np.bincount(a,minlength=n)+np.bincount(b,minlength=n);x=np.where(k>0,.5*x+.5*s/np.maximum(k,1),x)
    return x[rep]
def colours(o):
    c=o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');a=np.empty(len(c.data)*4);c.data.foreach_get('color',a);return c,a.reshape(-1,4)
def hem_height(gown,wide=False):
    """mean height of the lowest skirt edge, looked for in 24 directions around the legs"""
    lo={}
    for o in gown:
        q=co(o);w=arm_weight(o)+(free_weight(o) if wide else 0);r=np.hypot(q[:,0],q[:,1]-.008)
        for p in q[(w<.1)&(r>.13)&(q[:,2]>(.11 if wide else .25))&(q[:,2]<.8)]:k=int((math.atan2(p[0],p[1])/math.tau+.5)*23.999);lo[k]=min(lo.get(k,9),p[2])
    return float(np.mean(list(lo.values()))) if len(lo)>12 else None
def run(body,tights,under,gown,head,bake_gown=None,hem=None,tights_a=0,wide=False):
    if bake_gown is None:bake_gown=all(colours(o)[1][:,1].min()>.97 for o in gown)            # only when the outfit brings no occlusion of its own
    T={w:tree(gown,w,True) for w in(True,False)};rep={};face=[o for o in head if o.data.materials and o.data.materials[0].name.startswith('skin_face')];HT=tree(face,False) if face else None
    for o in face:                                                        # underside of the jaw and the head's piece of the neck; nothing above the jaw line
        P=co(o);N=np.array([v.normal[:] for v in o.data.vertices]);k=P[:,2]<1.40;v=np.zeros(len(P));v[k]=shade(P[k],N[k],HT,sky=True);v=soften(o,v,2)*(1-ss(1.372,1.395,P[:,2]));c,a=colours(o);a[:,1]=np.minimum(a[:,1],1-.75*v);c.data.foreach_set('color',a.ravel());rep[o.name]=(round(float(a[:,1].min()),3),int((a[:,1]<.6).sum()))
    for o in [body]+(gown if bake_gown else []):
        P=co(o);N=np.array([v.normal[:] for v in o.data.vertices]);w=arm_weight(o)>.5;v=np.zeros(len(P))
        for k in(True,False):
            if T[k] is not None and(w==k).any():v[w==k]=shade(P[w==k],N[w==k],T[k],sky=o==body,lift=.002 if o==body else .009)   # the gown's own trims lie a few mm above it: they are not shadow casters
        if o==body and HT:n=(P[:,2]>1.28)&(np.abs(P[:,0])<.07);v[n]=np.maximum(v[n],shade(P[n],N[n],HT,sky=True))
        v=soften(o,v,2)
        c,a=colours(o);g0=a[:,1].copy();a[:,1]=np.minimum(a[:,1],1-.9*v);c.data.foreach_set('color',a.ravel());rep[o.name]=(round(float(g0.mean()),3),round(float(a[:,1].mean()),3),int((a[:,1]<.5).sum()),len(a))
    hem=hem or hem_height(gown,wide)
    if hem:
        for o,fixed in((tights,None),(under,.1)):
            if not len(o.data.vertices):continue
            c,a=colours(o);z=co(o)[:,2];a[:,1]=1-.9*ss(hem-.05,hem,z) if fixed is None else fixed;a[:,3]=tights_a;c.data.foreach_set('color',a.ravel())
    return hem,rep
