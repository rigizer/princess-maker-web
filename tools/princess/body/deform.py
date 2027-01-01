"""Body-morph field: a pure function of the REST position (plus arm/head weights), so cloth gets the displacement of the skin under it.
    import sys;sys.path.insert(0,'<source>/body');from deform import add_body_morphs;add_body_morphs(obj)
Adds build/bust/waist/hips _min/_max and age_young/age_mature shape keys. Blender axes, Z up, facing -Y, rest pose. Points outside the body move by a constant offset, so layers keep their distance."""
import numpy as np
from design import *
NAMES=[a+b for a in('build','bust','waist','hips') for b in('_min','_max')]+['age_young','age_mature']
def bumps(z,pts):return cubic(z,[p[0] for p in pts],[p[1] for p in pts])
def displacement(name,P,arm=None,head=None):
    P=np.asarray(P,float);n=len(P);arm=np.zeros(n) if arm is None else arm;head=np.zeros(n) if head is None else head;kind,end=name.rsplit('_',1);lo=end=='min';x,y,z=P.T
    head=np.maximum(head,ss(1.295,1.335,z)*ss(.085,.055,np.abs(x)));zt=np.clip(z,.745,1.29);_,cy=torso_R(np.ones(n),np.zeros(n),zt);r=np.hypot(x,y-cy)+1e-9;ux,uy=x/r,(y-cy)/r;R,_=torso_R(ux,uy,zt);k=np.minimum(1,r/R)
    if kind=='age':
        yg=end=='young';T=YOUNG if yg else MATURE;R2,cy2=torso_R(ux,uy,zt,T);d=(R2-R)*k;out=np.column_stack([ux*d,uy*d+(cy2-cy)*k,np.zeros(n)])
        sx=np.where(x<0,-1.,1.);lr,lx,ly=leg_at(np.clip(z,.1,.82));dx,dy=np.abs(x)-lx,y-ly;q=np.hypot(dx,dy)+1e-9;dl=lr*np.minimum(1,q/lr)*((-.045-.035*np.exp(-((z-.30)/.07)**2)) if yg else -.03)
        m=ss(Z_CROTCH+.05,Z_CROTCH-.06,z)*ss(.045,.014,q-lr);out=out*(1-m)[:,None]+np.column_stack([sx*dx/q*dl,dy/q*dl,np.zeros(n)])*m[:,None];out*=(ss(.06,.15,z)*(1-arm)*(1-head))[:,None]
        Q=P*np.column_stack([sx,np.ones(n),np.ones(n)]);s,_,_,q=arm_coords(Q);ln=np.linalg.norm(q,axis=1)+1e-9;o=q*(np.minimum(1,.032/ln)*(-.06 if yg else .01)*ss(A_-.002,A_-.06,s)*arm)[:,None];o[:,0]*=sx;return out+o
    g={'waist':lambda:bumps(z,[(Z_HIPS-.02,0),(Z_WAIST+.01,1),(Z_BUST-.01,0)])*(-.13 if lo else .17),
       'hips':lambda:bumps(z,[(.0,.15),(.30,.35),(.60,.75),(Z_HIPS,1),(Z_WAIST+.005,0)])*(-.09 if lo else .075),
       'build':lambda:bumps(z,[(.0,.15),(.10,.45),(.60,.95),(Z_HIPS,1),(Z_WAIST,1.1),(Z_BUST,.85),(1.24,.5),(1.30,.15)])*(-.06 if lo else .09),
       'bust':lambda:bumps(z,[(Z_BUST-.10,0),(Z_BUST,1),(1.235,0)])*(-.03 if lo else .02)}[kind]()
    d=g*R*k;out=np.column_stack([ux*d,uy*d,np.zeros(n)])
    if kind in('hips','build'):                                # around each leg when close to it; skirts keep the torso axis
        sx=np.where(x<0,-1.,1.);lr,lx,ly=leg_at(np.clip(z,.1,.82));dx,dy=np.abs(x)-lx,y-ly;q=np.hypot(dx,dy)+1e-9;dl=g*lr*np.minimum(1,q/lr)
        m=ss(Z_CROTCH+.05,Z_CROTCH-.06,z)*ss(.045,.014,q-lr)*ss(.02,.12,z);out=out*(1-m)[:,None]+np.column_stack([sx*(dx/q*dl+g*(.012 if kind=='build' else .05)),dy/q*dl,np.zeros(n)])*m[:,None]
        out*=ss(-.01,.13,z)[:,None]
    if kind=='bust':
        a=-.020 if lo else .014;f=ss(.05,.8,-uy)*k*np.exp(-((z-Z_BUST+.004)/.046)**2);out[:,1]-=a*f;out[:,2]-=.2*a*f*np.exp(-((z-Z_BUST-.025)/.04)**2)
    out*=((1-arm)*(1-head))[:,None]
    if kind=='build':
        Q=P*np.column_stack([np.where(x<0,-1,1),np.ones(n),np.ones(n)]);s,_,_,q=arm_coords(Q);ln=np.linalg.norm(q,axis=1)+1e-9;a=(-.07 if lo else .11)*ss(A_-.002,A_-.06,s)*arm;o=q*(np.minimum(1,.034/ln)*a)[:,None];o[:,0]*=np.where(x<0,-1,1);out+=o
    return out
ARM=('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little')
def add_body_morphs(obj,names=NAMES,mask=None):
    me=obj.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);M=np.array(obj.matrix_world);P=co@M[:3,:3].T+M[:3,3];vg={g.index:g.name for g in obj.vertex_groups};arm,head,tot=np.zeros((3,n))
    for v in me.vertices:
        for g in v.groups:
            nm=vg.get(g.group,'');tot[v.index]+=g.weight
            if nm.replace('left','',1).replace('right','',1).startswith(ARM):arm[v.index]+=g.weight
            elif nm=='head' or nm.startswith('hair_'):head[v.index]+=g.weight
    tot=np.maximum(tot,1e-6);arm/=tot;head/=tot
    if not me.shape_keys:obj.shape_key_add(name='Basis')
    Mi=np.linalg.inv(M[:3,:3])
    for nm in names:
        d=displacement(nm,P,arm,head);d=d if mask is None else d*np.asarray(mask)[:,None];kb=me.shape_keys.key_blocks.get(nm) or obj.shape_key_add(name=nm,from_mix=False);kb.data.foreach_set('co',(co+d@Mi.T).ravel());kb.value=0
    me.update()
