"""Poses as rest-space rotation deltas per bone: world_rot(b) = world_rot(parent, posed) * D_b * rest_rot(b).
Two-bone arm IK reaches a wrist target; fingers (and the joined-hands placement) come from hands/poses.json, minus the curl that the rest pose already has.
Targets are placed on the figure as it stands at age 18 (shorter trunk, see figure.py), in units where the root scale is 1.
export(arm) writes poses_delta.json (glTF axes); apply(arm, name) poses the Blender armature."""
import math,json,os
from mathutils import Vector,Quaternion,Matrix
H=os.path.dirname(os.path.abspath(__file__));HP=H+'/hands/poses.json'
import sys;sys.path[:0]=[H,os.path.dirname(H)];import stylecfg as SC
from design import WS,finger_rest
from figure import figure_data
V=lambda *a:Vector(a)
def frame_quat(fingers,back):
    """hand bone orientation: +Y = where the fingers point, +Z = where the back of the hand faces"""
    y=Vector(fingers).normalized();z=Vector(back);z=(z-y*z.dot(y)).normalized();return Matrix((y.cross(z),y,z)).transposed().to_quaternion()
AGE=SC.num('DEFAULTS','age',18)                            # the age at which the hands are placed
def rest_scales(age=AGE):
    """scale of each bone against the root at the default height, as recipe.mjs computes it"""
    f=figure_data(json.load(open(H+'/measures.json')));r=f['table'][str(age)];full=r['defaultHeight']*f['figurePerCm'];hw=full/r['heads']/f['headHeight'];sp,nk=r['spine'],r['neck']
    root=(full-hw*f['headHeight'])/(f['spineY']+(f['neckY']-f['spineY']+(f['headJointY']-f['neckY'])*nk)*sp);return dict(spine=sp,neck=nk,head=hw/(root*sp*nk),arm=r['arm']/(sp*r['shoulder']),shoulder=r['shoulder'],hand=root**(1-f['handHeadShare'])*hw**f['handHeadShare']/(r['arm']*root))
# finger sets for holding things and for the hip: degrees of curl per joint from the flat hand; fourth value of a finger: spread towards the thumb; thumb: (curl, spread, twist) per joint
def curls(index,middle,ring,little,thumb):
    o={}
    for f,c in zip(('Index','Middle','Ring','Little'),(index,middle,ring,little)):
        for j,k in zip(('Proximal','Intermediate','Distal'),c):o[f+j]=(k,c[3] if j=='Proximal' and len(c)>3 else 0,0)
    for j,k in zip(('Metacarpal','Proximal','Distal'),thumb):o['Thumb'+j]=(tuple(k) if isinstance(k,(tuple,list)) else (k,))+(0,0)
    return o
SETS=dict(
 flat=dict(index=(3,3,2,-1),middle=(4,4,2,0),ring=(5,5,3,1),little=(6,5,3,3),thumb=((4,-8,0),(2,),(4,))),
 fist=dict(index=(78,92,55),middle=(80,95,55),ring=(82,95,55),little=(84,92,55),thumb=((38,14,30),(22,),(34,))),
 on_hip=dict(index=(8,12,6,-4),middle=(12,16,8,-1),ring=(18,20,10,2),little=(22,22,12,6),thumb=((0,-30,0),(6,),(10,))),
 hold_stem=dict(index=(50,52,22,-2),middle=(58,58,26,0),ring=(64,62,30,1),little=(66,60,30,2),thumb=((44,18,34),(6,),(12,))),
 cradle=dict(index=(22,26,14,-5),middle=(26,28,15,-1),ring=(28,28,15,3),little=(26,26,14,8),thumb=((20,-16,8),(10,),(14,))),
 grip=dict(index=(46,48,24,-2),middle=(50,52,26,0),ring=(54,54,28,1),little=(56,52,28,3),thumb=((40,8,26),(14,),(20,))))
def finger_spec(sel,hp,side):
    """-> {bone: (x,y,z,w)} of one hand from a set name, a dict of curls, or {left:..., right:...}"""
    if isinstance(sel,dict) and side in sel:sel=sel[side]
    if isinstance(sel,str):
        if sel in hp:return {b:q for b,q in hp[sel].get('bones',{}).items() if b.startswith(side)}
        assert sel in SETS or sel=='_none',f'unknown finger set {sel}';sel=SETS.get(sel,{})
    if 'bones' in sel:return {b:q for b,q in sel['bones'].items() if b.startswith(side)}
    m=1 if side=='left' else -1;R_=math.radians;o={}
    c=curls(**sel) if 'index' in sel else {b.replace(side,''):tuple(v)+(0,0) for b,v in sel.items()}
    for b,a in c.items():q=Quaternion((0,0,1),R_(-a[1]*m))@Quaternion((1,0,0),R_(-a[0]))@Quaternion((0,1,0),R_(a[2]*m));o[side+b]=(q.x,q.y,q.z,q.w)
    return o
HANG={}                                                     # bone prefix -> 0..1: how far this chain keeps hanging straight down whatever its parent does
def build(arm,spec,age=AGE):
    B=arm.data.bones;R={b.name:b.head_local.copy() for b in B};RQ={b.name:b.matrix_local.to_quaternion() for b in B};D={b.name:Quaternion() for b in B};par={b.name:b.parent.name if b.parent else None for b in B};rs=rest_scales(age)
    def SC(b):
        k=1
        while b:k*=rs['shoulder'] if b.endswith('Shoulder') else rs['arm'] if b.endswith('UpperArm') else rs['hand'] if b in('leftHand','rightHand') else rs.get(b,1);b=par[b]
        return k
    for b,vs in spec.get('rot',{}).items():
        for ax,deg in vs:D[b]=D[b]@Quaternion(V(*ax),math.radians(deg))
    def G(b):
        q=Quaternion()
        while b:q=D[b]@q;b=par[b]
        return q
    def pos(b):
        p=par[b];return R[b].copy() if p is None else pos(p)+G(p)@(R[b]-R[p])*SC(p)
    hp=json.load(open(HP))['poses'] if os.path.exists(HP) else {};fs=spec['fingers'];fp=hp.get(fs,{}) if isinstance(fs,str) else fs if isinstance(fs,dict) and 'bones' in fs else {}
    for s,sg in(('left',1),('right',-1)):
        a=spec[s];U,Lw,Hn=s+'UpperArm',s+'LowerArm',s+'Hand'
        if 'hands' in fp and 'wrist' not in a:
            C=V(0,-.17,1.04);tq=Quaternion(V(*spec.get('turn',(1,0,0))[:3]),math.radians(spec.get('turn',(1,0,0,0))[3]));T=tq@((Vector(fp['hands'][s][0])-C)*WS)+V(*spec.get('shift',(0,0,0)))+V(*a.get('nudge',(0,0,0)));x,y,z,w=fp['hands'][s][1];hq=tq@Quaternion((w,x,y,z))
        else:T=V(a['wrist'][0]*sg,*a['wrist'][1:]);hq=frame_quat((a['fingers'][0]*sg,*a['fingers'][1:]),(a['back'][0]*sg,*a['back'][1:]))
        S0=pos(U);hint=V(a['elbow'][0]*sg,*a['elbow'][1:]);l1=(R[Lw]-R[U]).length*SC(U);l2=(R[Hn]-R[Lw]).length*SC(Lw);d=T-S0
        if d.length>(l1+l2)*.998:print('reach',s,round(d.length,3),'>',round(l1+l2,3))
        Ln=min(d.length,(l1+l2)*.998);d.normalize();x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln);h=math.sqrt(max(0,l1*l1-x*x));e=(hint-d*hint.dot(d)).normalized();E=S0+d*x+e*h;T=S0+d*Ln;build.elbow[s]=([round(v,3) for v in E],round(math.degrees((S0-E).angle(T-E))))
        g=(R[Lw]-R[U]).rotation_difference(E-S0)
        # let the upper arm roll so that the elbow's hinge follows the bend
        D[U]=G(par[U]).inverted()@g;g=(G(U)@(R[Hn]-R[Lw])).rotation_difference(T-E)@G(U)
        gh=hq@RQ[Hn].inverted();ax=(T-E).normalized();rel=gh@g.inverted();tw=2*math.atan2(Vector((rel.x,rel.y,rel.z)).dot(ax),rel.w);tw=(tw+math.pi)%(2*math.pi)-math.pi
        g=Quaternion(ax,tw*.55)@g;D[Lw]=G(U).inverted()@g;D[Hn]=G(Lw).inverted()@gh
    for s,sg in(('left',1),('right',-1)):                     # planted feet: two-bone leg IK to the rest foot plus a small offset and turn-out
        U,Lw,Ft=s+'UpperLeg',s+'LowerLeg',s+'Foot';ox,oy,yaw=spec.get('feet',{}).get(s,(0,0,0));S0=pos(U);T=R[Ft]+V(ox*sg,oy,0);l1=(R[Lw]-R[U]).length;l2=(R[Ft]-R[Lw]).length;d=T-S0;Ln=min(d.length,(l1+l2)*.99995);build.lift[s]=round((d.length-Ln)*1000,2);d.normalize()
        fq=Quaternion(V(0,0,1),math.radians(yaw*sg));x=(l1*l1-l2*l2+Ln*Ln)/(2*Ln);h=math.sqrt(max(0,l1*l1-x*x));hint=Quaternion(V(0,0,1),math.radians(yaw*sg*.6))@V(0,-1,0);e=(hint-d*hint.dot(d)).normalized();E=S0+d*x+e*h
        tq=Quaternion(V(0,0,1),math.radians(yaw*sg*.35));g=(tq@(R[Lw]-R[U])).rotation_difference(E-S0)@tq;D[U]=G(par[U]).inverted()@g;tq=Quaternion(V(0,0,1),math.radians(yaw*sg*.7));g=(tq@(R[Ft]-R[Lw])).rotation_difference(S0+d*Ln-E)@tq;D[Lw]=G(U).inverted()@g;D[Ft]=G(Lw).inverted()@fq
    fr={};[fr.update({b:c,b.replace('left','right'):(c[0],-c[1])}) for b,c in finger_rest().items()];fb=fp['bones'] if 'bones' in fp else finger_spec(fs,hp,'left')|finger_spec(fs,hp,'right')
    for b,(c,sp) in fr.items():                               # library quaternion (from the flat hand) minus the curl in the rest pose
        x,y,z,w=fb.get(b,(0,0,0,1));k=spec.get('curl',{}).get('left' if 'left' in b else 'right',1);q0=Quaternion((0,0,1),math.radians(-sp))@Quaternion((1,0,0),math.radians(-c));q1=Quaternion((w,x,y,z));q1=q0.slerp(q1,k) if k<=1 else q1
        if b in D:D[b]=RQ[b]@q0.inverted()@q1@RQ[b].inverted()
    for p_,k in HANG.items():
        for b in R:
            if b.startswith(p_) and not (par[b] or '').startswith(p_):D[b]=Quaternion().slerp(G(par[b]).inverted(),k)
    if 'after' in spec:spec['after'](arm,D,G)
    return D
build.lift={};build.elbow={}
FX,FY,FZ=(1,0,0),(0,1,0),(0,0,1)
# stance: weight on the left leg. The whole figure leans over that foot (root), the pelvis tips up on that side, the shoulders answer the other way and the
# head tips about 4 degrees. The right foot rests a little in front, turned out, with a soft knee. Legs are solved to the floor.
def stance(lean=.95,tilt=1.2,turn=-4,head=(-3.0,3.5,.8),drop=-.5):
    return {'root':[(FY,lean)],'hips':[(FZ,turn),(FY,-lean-tilt)],'spine':[(FY,tilt+.6),(FX,-1.5)],'chest':[(FY,1.2),(FX,.5),(FZ,1)],'upperChest':[(FZ,1.5),(FX,1.5)],'neck':[(FY,-2.2),(FX,1.5)],'head':[(FZ,head[1]),(FY,head[0]),(FX,head[2])],'leftShoulder':[(FY,drop)],'rightShoulder':[(FY,-drop+1)]}
feet=dict(left=(.022,-.014,7),right=(.002,-.046,21))
# skirt outer radius from the axis (0, .008), as given by the outfit: height -> radius at 40 / 60 / 80 / 95 degrees from the front
SKIRT_Z=(.60,.65,.70,.75,.80,.85);SKIRT=((.305,.311,.310,.305),(.290,.295,.295,.290),(.273,.278,.278,.274),(.258,.264,.264,.260),(.242,.248,.248,.246),(.222,.229,.229,.227));SKIRT_A=(40,60,80,95)
def skirt_r(z,a):
    import numpy as np;return float(np.interp(z,SKIRT_Z+(.95,),[np.interp(a,SKIRT_A,r) for r in SKIRT]+[np.interp(a,SKIRT_A,SKIRT[-1])-.05]))
CL=.070                                                   # wrist centre to skirt: half a hand plus curled fingers plus clearance
def skirt_rest(a,z,gap,elbow=(.12,1,0)):
    """wrist at angle a (from the front) and height z, hand lying along the slope of the skirt, palm towards it"""
    t=math.radians(a);o=(math.sin(t),-math.cos(t));r=skirt_r(z,a)+gap;s=(skirt_r(z-.14,a)-skirt_r(z,a))/.14
    return dict(wrist=(o[0]*r,.008+o[1]*r,z),elbow=elbow,fingers=(o[0]*s,o[1]*s-.10,-1),back=(o[0],o[1],s))
side=lambda a,z,gap,elbow:{s:dict(**skirt_rest(a,z,gap,elbow)) for s in('left','right')}
_I=tuple(float(x) for x in os.environ.get('IDLE','.004,-.244,.875,1,.02,-.6').split(','))
POSES={
 'idle':dict(rot=stance(),feet=feet,fingers='waist_rest',shift=_I[:3],                                          # hands together in front, one resting on the other
   **{s:dict(elbow=_I[3:]) for s in('left','right')}),
 'chest':dict(rot=stance(head=(-3.2,-1,1.5)),feet=feet,fingers='relaxed',                                                    # right hand on the heart, left arm by the skirt
   left=dict(**skirt_rest(70,.815,CL+.036,(.25,1,-.05))),right=dict(wrist=(.068,-.186,1.096),elbow=(1,.25,-.42),fingers=(-.80,.02,.60),back=(.12,-1,.05))),
 'open':dict(rot=stance(),feet=feet,fingers='relaxed',**side(46,.868,CL+.030,(.62,1,-.1))),                                 # hands lightly forward over the skirt
 'default':dict(rot=stance(lean=.5,tilt=.6,turn=-2,head=(-2,2,1)),feet=dict(left=(.009,-.008,5),right=(0,-.020,11)),fingers='relaxed',**side(70,.815,CL+.034,(.25,1,-.05))),   # arms beside the skirt
}
if SC.POSE:
    _base=POSES;POSES={};exec(compile(open(SC.POSE).read(),SC.POSE,'exec'))
    if globals().get('KEEP',True):
        _own=dict(POSES);POSES.clear();POSES.update({k:_own.get(k,v) for k,v in dict(_base,**({} if 'SKIRT' not in globals() else dict(open=dict(_base['open'],**side(46,.868,CL+.030,(.62,1,-.1))),default=dict(_base['default'],**side(70,.815,CL+.034,(.25,1,-.05)))))).items()}|_own)
POSES['joined']=POSES['idle']
def apply(arm,name):
    D=build(arm,POSES[name]) if name else {};arm.data.pose_position='POSE'
    for pb in arm.pose.bones:
        r=pb.bone.matrix_local.to_quaternion();pb.rotation_mode='QUATERNION';pb.rotation_quaternion=r.inverted()@D.get(pb.name,Quaternion())@r
def export(arm):
    for n,sp in POSES.items():build(arm,sp);print('pose',n,'sole above the floor (mm)',build.lift,'elbows, inner angle',build.elbow)
    out={n:{b:[round(x,6) for x in(q.x,q.z,-q.y,q.w)] for b,q in build(arm,sp).items() if q.angle>1e-4} for n,sp in POSES.items()}
    json.dump(out,open(H+'/poses_delta.json','w'));return out
